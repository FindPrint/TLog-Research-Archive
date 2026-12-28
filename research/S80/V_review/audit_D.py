"""S80-D independent explicit beta integration, fluctuation and score audit."""
from pathlib import Path
from collections import defaultdict
import argparse,json,math
import numpy as np
from scipy.integrate import solve_ivp,quad
from scipy.optimize import minimize_scalar
from scipy.special import ndtri
from common_audit import sha,load,close,holm,wilson_upper
xx,ww=np.polynomial.hermite.hermgauss(80);xx=xx*np.sqrt(2)
def var(g,p):
 g=np.asarray(g).reshape(-1);ret=np.empty(len(g));m=g<=4
 weights=ww[None,:]*np.exp(-g[m,None]*xx**p/p);ret[m]=np.dot(weights,xx**2)/weights.sum(axis=1)
 for i in np.where(~m)[0]:
  a=g[i]**(-1/p);f=lambda t:np.exp(-.5*(a*t)**2-t**p/p)
  ret[i]=a*a*quad(lambda t:t*t*f(t),0,np.inf,epsabs=1e-12,epsrel=1e-12)[0]/quad(f,0,np.inf,epsabs=1e-12,epsrel=1e-12)[0]
 return ret
def qmap(b,k):return {'log':np.log(b),'linear':b-1,'sqrt':2*(np.sqrt(b)-1)}[k]
def logistic(y,D,b,r,a,k):
 x=qmap(b,k);l=r-D
 integ=x.copy() if isinstance(x,np.ndarray) else np.asarray(x)
 integ=np.divide(np.expm1(l*x),l,out=np.array(integ,dtype=float,copy=True),where=l!=0)
 return -l*x+np.log1p(a*np.exp(y)*integ)
def run(bank):
 proto=load(bank/'PROTOCOL_D.json');dev=load(bank/'dev/groups.json');held=load(bank/'held/groups.json');fit=load(bank/'dev/fit.json');pred=load(bank/'held/predictions.json');s=load(bank/'held/summary.json');controls=load(bank/'held/controls.json');ident=load(bank/'held/identities.json')
 assert fit['groups_sha256']==sha((bank/'dev/groups.json').read_bytes()) and fit['protocol_sha256']==sha((bank/'PROTOCOL_D.json').read_bytes()) and fit['code_sha256']==sha((bank/'run_s80d.py').read_bytes())
 count=3;trueerr=0.
 for part,gs in [('DEV',dev),('HELD',held)]:
  pp=proto['split'][part];expected=[(f,d) for f in pp['families'] for d in proto['dimensions'] for _ in range(pp['groups_per_D_family'])]
  assert [(g['family'],g['D']) for g in gs]==expected and [g['seed'] for g in gs]==list(range(pp['first_seed'],pp['first_seed']+len(gs)))
  for g in gs:
   D=g['D'];p=g['p'];l=(6-2*D if p==6 else 4-D);c=g['c'];g0=g['true_initial_g']
   t=np.array([r['t'] for r in g['scales']]);b=np.array([r['b'] for r in g['scales']]);close(t,np.log(b));assert b.tolist()==pp['ratios']
   if c==0:
    # analytic direct solution of exp(y) ODE independent of numerical integration
    y=np.log(g0)-logistic(np.log(g0),np.asarray(D),b,6-D if p==6 else 4,1.,'log')
   else:
    v=solve_ivp(lambda _,q:[q[0]*(l-q[0]-c*q[0]**2)],(0,max(t)),[g0],t_eval=t,rtol=1e-11,atol=1e-14)
    assert v.success;y=np.log(v.y[0])
   obs=np.array([r['true_log_g'] for r in g['scales']]);close(y,obs,atol=1e-8);trueerr=max(trueerr,float(np.max(abs(y-obs))))
   # independent repeated observed sample digest from the fixed third stream
   rng,assay,fluct=[np.random.default_rng(ss) for ss in np.random.SeedSequence(g['seed']).spawn(3)]
   limits=(2e-4,.001) if g['family']=='weak' else ((2e-5,1e-4) if p==6 else (.06,.3))
   close(np.exp(rng.uniform(*np.log(limits))),g0)
   if g['family']=='cubic':close(rng.uniform(.4,1.2),c)
   y0=np.log(g0)+assay.normal(0,.02);close(y0,g['initial_log_assay']);ends=obs+assay.normal(0,.02,len(b))
   for i,r in enumerate(g['scales']):
    close(ends[i],r['assay_log_g']);close(y0-ends[i],r['measured_tension']);close(np.log(g0)-obs[i],r['true_tension'])
    # Archived generation used numerical beta values; use exact archived g to validate digest deterministically, independent integration checked above.
    n=8192;got=[];tot=0;size=0
    while size<n:
     q=fluct.normal(size=2*max(n-size,256));u=fluct.uniform(size=len(q));jj=np.flatnonzero(u<np.exp(-np.exp(obs[i])*q**p/p))
     got.extend(q[jj[:n-size]].tolist());size=len(got);tot+=len(q)
    z=np.asarray(got,dtype='<f8');rr=r['fluctuation'];assert sha(z.tobytes())==rr['sample_sha256'] and tot==rr['generated_proposals'] and rr['sample_n']==n
    close(np.mean(z*z),rr['mean']);close(np.std(z*z,ddof=1)/np.sqrt(n),rr['se']);close(var(np.exp(obs[i]),p)[0],r['exact_local_variance'],atol=5e-10);count+=10
 assert not set(g['seed'] for g in dev)&set(g['seed'] for g in held)
 # independently re-fit only the actual DEV scalar model selection; verify coefficients, not touching HELD.
 ds=[(g['D'],g['initial_log_assay'],r['b'],r['measured_tension']) for g in dev if g['family']=='weak' for r in g['scales']]
 D,y0,b,z=np.array(ds).T;t=np.log(b)
 close(np.sum(t*(D*t-z))/np.sum(t*t),fit['canonical_free_r'])
 ds=[(g['D'],g['initial_log_assay'],r['b'],r['measured_tension']) for g in dev if g['family']=='finite' for r in g['scales']]
 D,y0,b,z=np.array(ds).T
 for m,v in fit['nonlinear'].items():
  r=int(m.split('_')[0][1:]);k=m.split('_')[1];p=lambda a:np.mean((logistic(y0,D,b,r,a,k)-z)**2)
  opt=minimize_scalar(p,bounds=(0,4),method='bounded',options={'xatol':1e-11});best=min((p(opt.x),opt.x),(p(0.),0.),(p(4.),4.))
  close(best[0],v['dev_mse']);close(best[1],v['a'],atol=1e-6);count+=2
 gdict={g['seed']:g for g in held};bykey={(g['seed'],r['b']):r for g in held for r in g['scales']};loss=defaultdict(list)
 # independent vectorized prediction & fluctuation verification
 tarr=[];parr=[];garr=[];models=set()
 for r in pred:
  g=gdict[r['seed']];q=bykey[g['seed'],r['b']];m=r['model'];D=g['D'];b=r['b'];y=g['initial_log_assay'];models.add(m)
  assert (r['family'],r['D'])==(g['family'],D)
  if m=='zero':T=0.
  elif m=='canonical_free_log':T=(D-fit['canonical_free_r'])*np.log(b)
  elif m.startswith('canonical_r'):
   a,k=m.removeprefix('canonical_r').split('_');T=(D-int(a))*qmap(b,k)
  elif m.startswith('sextic_ref'):
   a,k=m.removeprefix('sextic_ref').split('_');T=2*(D-int(a))*qmap(b,k)
  elif m.startswith('nonlinear_'):
   kk=m.removeprefix('nonlinear_');ref,k=kk.split('_');T=float(logistic(y,np.asarray(D),b,int(ref[1:]),fit['nonlinear'][kk]['a'],k))
  else:raise ValueError(m)
  close(T,r['pred_tension']);close(r['target_tension'],q['measured_tension']);close(r['true_tension'],q['true_tension'])
  close(r['target_fluctuation'],q['fluctuation']['mean']);close(r['true_fluctuation'],q['exact_local_variance'])
  tarr.append(np.exp(y-T));parr.append(g['p']);garr.append(r['pred_fluctuation'])
  k=(g['family'],D,g['seed'],m);loss[k].append(np.abs(np.array([T,T,r['pred_fluctuation'],r['pred_fluctuation']])-np.array([r['target_tension'],r['true_tension'],r['target_fluctuation'],r['true_fluctuation']])))
  count+=6
 tarr=np.array(tarr);parr=np.array(parr);garr=np.array(garr)
 for p in np.unique(parr):close(var(tarr[parr==p],p),garr[parr==p],atol=1e-10)
 assert len(loss)==len(held)*len(models) and all(len(v)==4 for v in loss.values())
 L={k:np.mean(v,axis=0) for k,v in loss.items()};keys=['mae_tension','mae_true_tension','mae_fluct','mae_true_fluct']
 for r in s['scores']:
  vals=[v for (f,D,seed,m),v in L.items() if f==r['family'] and (r['D']=='all' or D==r['D']) and m==r['model']]
  assert len(vals)==r['n_groups'];close(np.mean(vals,axis=0),[r[k] for k in keys]);count+=5
 stats=[]
 for i,r in enumerate(s['tests']):
  def select(m):return {seed:v[keys.index(r['metric'])] for (f,D,seed,mm),v in L.items() if f==r['family'] and mm==m and (r['D'] is None or D==r['D'])}
  a=select(r['comparator']);b=select(r['candidate']);assert a.keys()==b.keys()
  delta=np.array([a[k]-b[k] for k in sorted(a)]);rng=np.random.default_rng(8057000+i)
  boot=delta[rng.choice(len(delta),size=(10000,len(delta)),replace=True)].mean(axis=1)
  pv=(1+np.count_nonzero(np.mean(rng.choice([-1,1],size=(19999,len(delta)))*delta,axis=1)>=delta.mean()))/20000
  close(delta.mean(),r['gain']);close(np.quantile(boot,[.025,.975]),r['ci']);close(pv,r['p']);stats.append(pv);count+=4
 for r,p in zip(s['tests'],holm(stats)):
  close(p,r['holm_p']);assert r['pass']==bool(p<=.05 and r['ci'][0]>r['margin']);count+=2
 for n,r in enumerate(controls['null']):
  z=np.random.default_rng(r['seed']).normal(0,.02,size=5);close(z,r['log_assay_noise']);vv=max(abs(z[0]-z[1:]))/(.02*np.sqrt(2));close(vv,r['max_abs_z']);assert r['reject']==bool(vv>ndtri(1-.05/8));count+=3
 for r in controls['cal']:
  e=np.random.default_rng(r['seed']).normal(0,.02);close(r['clean_error'],e);close(r['alias_error'],e+np.log(1.35));assert r['clean_accept']==bool(abs(e)<=1.96*.02) and r['alias_accept']==bool(abs(e+np.log(1.35))<=1.96*.02);count+=4
 q=s['control_summary'];n=sum(r['reject'] for r in controls['null']);assert n==q['null_reject'];close(wilson_upper(n,q['null_n']),q['null_wilson'][1]);assert s['gates']['G8']==bool(n/q['null_n']<=.05 and wilson_upper(n,q['null_n'])<=.1)
 c=sum(r['clean_accept'] for r in controls['cal']);a=sum(r['alias_accept'] for r in controls['cal']);assert c==q['clean_accept'] and a==q['alias_accept'];assert s['gates']['G9']==bool(c/q['cal_n']>=.9 and a/q['cal_n']<=.05)
 for r in ident['canonical']:close(r['canonical'],(r['D']-4)*np.log(r['b']));close(r['independent_numerical'],r['canonical'],atol=1e-10);count+=2
 for r in ident['marginal']:close(np.log1p(r['g']*np.log(r['b'])),r['closed']);close(r['numerical'],r['closed'],atol=1e-10);count+=2
 assert s['gates']['G10'] and all(s['gates'][g]==all(r['pass'] for r in s['tests'] if r['gate']==g) for g in (f'G{i}' for i in range(1,8)))
 return dict(checks=count,DEV=len(dev),HELD=len(held),predictions=len(pred),independent_beta_max_log_error=trueerr,gates=s['gates'],qualification='Controlled numerical RG-inspired beta with stipulated canonical parameter and separate synthetic fluctuation readout; not lattice/field or physical laboratory evidence; G10 structural.')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--bank',type=Path,required=True);print(json.dumps(run(p.parse_args().bank),indent=2))
