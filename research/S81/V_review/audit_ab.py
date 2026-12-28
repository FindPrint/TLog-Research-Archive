"""Independent DEV-only and post-GO A/B metric checks. Never generate HELD implicitly."""
from pathlib import Path
import argparse, hashlib, json, math, random, zipfile
import numpy as np
from scipy.special import expit
from common_audit import close,sha,load,write,wilson_upper
ROOT=Path(__file__).resolve().parents[1]
def afile(split, number, null=False):
  assert split in {"dev","cal","held"}
  windows=[.35,.65,1.]; horizons=[.25,.5,.85]
  for i in range(number):
    rng=np.random.default_rng(dict(dev=918113,cal=918223,held=918337)[split]+10007*i+(4000007 if null else 0))
    a=rng.choice([-1.,1.])*rng.uniform(.12,.65); c=rng.uniform(-.34,.34); b=rng.uniform(1.8,5.2); l0=rng.uniform(.1,3.); z0=rng.normal()
    def rel(t):
      if null:return np.zeros_like(t)
      if split!="held":return a*t+c*t*t*(i%2)
      return a*t+[lambda t:c*np.tanh(2*(t-.9)),lambda t:c*np.sin(4*t)*np.exp(-.3*t),lambda t:c*(1-np.exp(-3*t)),lambda t:c*t**3][i%4](t)
    y=np.array([rel(np.array([1+h]))[0]>rel(np.array([1.]))[0] for h in horizons])
    for j,w in enumerate(windows):
      t=np.linspace(1-w,1,24); lx=np.log(l0)+t
      q0=z0+b*t+rel(t)+rng.normal(0,.06,24); r0=z0+b*t+rng.normal(0,.03,24); cal=rng.normal(0,.015,3)
      for sc in (range(8) if split=="held" else range(1)):
        q,r=q0.copy(),r0.copy(); x=lx.copy()
        if sc==1:x=np.log(np.arange(1,25))
        if sc==2:r+=.12*t
        if sc==3:q+=.38*t
        if sc==4:q+=.45*t
        if sc==5:r+=.45*t
        if sc in [6,7]:q+=.75*(-1 if i%2 else 1)*t
        z=q-r; local=np.diff(z)/np.diff(x)
        slope=np.dot(x-x.mean(),z-z.mean())/np.dot(x-x.mean(),x-x.mean())
        quad=np.linalg.lstsq(np.column_stack([(x-x.mean())**2,x-x.mean(),np.ones(len(x))]),z,rcond=None)[0][0]
        feat=[slope,(z[-1]-z[0])/(x[-1]-x[0]),local[:8].mean(),local[-8:].mean(),z.std(),quad]
        accepted=sc in [0,7] and np.max(np.abs(cal))<=.08
        yield j,i,sc,y,feat,accepted,abs(slope)
def verify_pref(path, names):
  with zipfile.ZipFile(path) as z:
    assert z.testzip() is None
    for name in names:assert z.read(name)==(path.parent/name).read_bytes()
    return {'sha256':sha(path.read_bytes()),'entries':z.namelist()}
def audit_a(post):
  d=ROOT/'A'; fit=load(d/'fit.json'); pref=verify_pref(d/'preheld.zip',['fit.json','PROTOCOL.md','s81a.py','PRE_DEV.sha256'])
  for line in (d/'PRE_DEV.sha256').read_text().splitlines():
    h,n=line.split();assert sha((d/n).read_bytes())==h
  dev=list(afile('dev',96)); cal=list(afile('cal',32,True)); gr=[]
  for w in range(3):
    cut=max(r[-1] for r in cal if r[0]==w); close(cut,fit['null_cutoffs'][str(w)])
    rows=[r for r in dev if r[0]==w]; X=np.asarray([r[4] for r in rows]); y=np.asarray([r[3] for r in rows])
    for k in range(3):
      m=fit['models'][f'{w}-{k}']; beta=np.asarray(m['coef']); i=m['intercept']; err=expit(X@beta+i)-y[:,k]
      grad=np.r_[X.T@err+beta,err.sum()]/len(rows);gr.append(float(np.max(abs(grad))))
      assert np.max(abs(grad))<.001
  out={'prefit':pref,'dev_groups':96,'cal_null_groups':32,'n_models':9,'max_gradient_mean_logloss':max(gr)}
  if post:
    results=load(d/'results.json'); rr=list(afile('held',128));nn=list(afile('held',64,True));rng=np.random.default_rng(919999); checked=0
    for w in range(3):
      view=[r for r in rr if r[0]==w];qualified=np.asarray([r[5] for r in view]);nq=qualified.sum(); X=np.asarray([r[4] for r in view]); y=np.asarray([r[3] for r in view]); scen=np.asarray([r[2] for r in view]);cnt=sum(r[-1]>fit['null_cutoffs'][str(w)] for r in nn if r[0]==w and r[2]==0)
      for h in range(3):
        m=fit['models'][f'{w}-{h}'];logits=X@np.asarray(m['coef'])+m['intercept'];errors=(logits>=0)!=y[:,h];conf=np.zeros(len(errors),bool);conf[np.argsort(-abs(logits),kind='stable')[:nq]]=True
        a=results['results'][f'{w}-{h}']; assert a['accepted']==nq and a['null_false_alerts']==cnt
        close(a['qualified_risk'],errors[qualified].mean());close(a['confidence_risk'],errors[conf].mean())
        close(a['all_risk'],errors.mean());close(a['clean_risk'],errors[scen==0].mean());close(a['hidden_risk'],errors[scen==7].mean());close(a['null_wilson_upper'],wilson_upper(cnt,64))
        ii=rng.integers(0,128,size=(3000,128));q=(errors*qualified).reshape(128,8);c=(errors*conf).reshape(128,8)
        delta=c[ii].sum((1,2))/conf.reshape(128,8)[ii].sum((1,2))-q[ii].sum((1,2))/qualified.reshape(128,8)[ii].sum((1,2)); close(a['ci'],np.quantile(delta,[.025,.975]))
        checked+=1
    out.update(held_groups=128,null_held_groups=64,result_cells_checked=checked,primary=results['results']['2-1'],gates=results['gates'])
  return out
def audit_b(post):
  d=ROOT/'B';f=load(d/'fitted_dev.json');p=load(d/'protocol.json');pref=verify_pref(d/'preheld.zip',['fitted_dev.json','dev_groups.json','protocol.json','run.py'])
  for key,name in [('protocol_sha256','protocol.json'),('run_sha256','run.py'),('dev_groups_sha256','dev_groups.json')]:assert sha((d/name).read_bytes())==f[key]
  def reconstruct(rows):
    values={}
    n=0
    for g in rows:
      c=g['metrology'];axis=np.asarray(g['axis']); omega=lambda k:(c['D']*k**4+c['T']*k**2+c['G'])/(c['mass']+c['rho']/(k*np.tanh(k*c['H'])))
      pred={k:int(k[1:])*np.log(axis) for k in ('R2','R4','R5','R8')};pred['CROSSOVER']=np.log(omega(axis)/omega(1.))
      for k,v in pred.items():close(v,g['predictions'][k]);n+=len(v)
      values.setdefault(g['regime'],[]).append({k:np.abs(v-g['response']) for k,v in pred.items()})
    return values,n
  vals,n=reconstruct(load(d/'dev_groups.json'))
  for reg,gs in vals.items():
    for k in gs[0]:
      close(np.mean([x[k].mean() for x in gs]),f['fit'][reg]['dev_mean_loss'][k]);close(sorted([max(x[k]) for x in gs])[math.ceil(.9*(len(gs)+1))-1],f['fit'][reg]['group_max_residual_q90'][k])
  out={'prefit':pref,'dev_groups':sum(map(len,vals.values())),'prediction_values_dev_checked':n}
  if post:
    vals,n=reconstruct(load(d/'held_groups.json'));summary=load(d/'held_summary.json');rng=random.Random(p['seeds']['bootstrap'])
    for reg in p['regimes']:
      gs=vals[reg];s=summary[reg];winner=s['winner_declared'];passed=[]
      for k in gs[0]:
        close(np.mean([x[k].mean() for x in gs]),s['loss'][k]);close(np.mean([max(x[k])<=f['fit'][reg]['group_max_residual_q90'][k] for x in gs]),s['coverage90_dev_fitted'][k])
      for rival in (list(k for k in ('R2','R4','R5','R8') if k!=winner) if reg.endswith('bending') else [f['fit'][reg]['best_fixed']]):
        a=s['contrasts'][rival];diff=[float(x[rival].mean()-x[winner].mean()) for x in gs];close(diff,a['group_differences']);close(np.mean(diff),a['gain'])
        dist=sorted(sum(rng.choices(diff,k=len(diff)))/len(diff) for _ in range(20000));close([dist[499],dist[19499]],a['ci95_percentile']);passed.append(np.mean(diff)>.05 and dist[499]>0)
      assert all(passed)==s['gate']
    out.update(held_groups=sum(map(len,vals.values())),prediction_values_held_checked=n,verified_gates={k:v['gate'] for k,v in summary.items()})
  return out
if __name__=='__main__':
  p=argparse.ArgumentParser();p.add_argument('--post-go',action='store_true');a=p.parse_args()
  out={'A':audit_a(a.post_go),'B':audit_b(a.post_go),'scope':'Post-GO only if explicit flag; otherwise DEV/CAL'}
  write(ROOT/'review'/('AB_FINAL.json' if a.post_go else 'AB_DEV.json'),out)
  print(json.dumps(out,indent=2))
