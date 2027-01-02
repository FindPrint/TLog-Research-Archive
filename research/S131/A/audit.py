"""Independent integration, bounds, source/score and anti-leak checks."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,math,itertools,json,hashlib,collections,copy
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from scipy.integrate import quad
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
C=collections.Counter()
def ck(x,k):assert x,k;C[k]+=1
def eq(x,y,k):ck(x==y,k)
def close(x,y,k,atol=1e-10):ck(np.allclose(x,y,rtol=1e-10,atol=atol),k)
def interval(m,sl):
 x,y=np.array(m['x'])[sl],np.array(m['y'])[sl];d=m['epsilon']
 A=np.column_stack([x,np.ones(len(x))]);A=np.vstack([A,-A]);b=np.r_[y+d,-y+d]
 lo=linprog([1,0],A_ub=A,b_ub=b,bounds=[(None,None)]*2,method='highs')
 hi=linprog([-1,0],A_ub=A,b_ub=b,bounds=[(None,None)]*2,method='highs')
 if not lo.success or not hi.success:return None
 return [lo.x[0],hi.x[0]]
def direct_integral(t,T):
 # Independent order of integration: integrate time in closed form, then adaptively integrate log radius.
 D,a,b,c=t['D'],t['a'],t['beta'],t['c'];km=t['kmin'];br=t['broken'];Y=-math.log(km) if km else 100.;delta=T-16.
 def f(y):
  k=math.exp(-y);aa=a;bb=b;cc=c;w=1.
  if br and k>.25:aa=t['a_hi'];bb=t['beta_hi'];cc=c*.25**(a-aa);w=.25**(b-bb)
  rate=cc*k**aa;x=rate*delta
  if x<.005:
   g1=math.fsum((-x)**j/(math.factorial(j)*(j+1)) for j in range(10))
   g2=math.fsum((-x)**j/(math.factorial(j)*(j+2)) for j in range(10))
  else:g1=-math.expm1(-x)/x;g2=(-math.expm1(-x)-x*math.exp(-x))/(x*x)
  tt=math.exp(-16*rate)*(16*delta*g1+delta*delta*g2)
  return w*math.exp(-(D+bb)*y)*tt
 lim=min(Y,math.log(4.))
 val=quad(f,0,lim,epsabs=1e-10,epsrel=1e-11,limit=250)[0]
 if Y>lim:val+=quad(f,lim,Y,epsabs=1e-10,epsrel=1e-11,limit=250)[0]
 return math.log(val)
def main():
 p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--results',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 J=json.loads(Path(a.evidence).read_text());R=json.loads(Path(a.results).read_text());eq(R['source_sha'],sha(a.evidence),'source')
 groups=J['groups'];r={x['id']:x for x in R['rows']};eq(len(groups),432,'groups');eq(len(r),432,'unique')
 sp=('DEV','HELD_PURE','HELD_FINITE','HELD_BROKEN','HIDDEN_CUTOFF','HIDDEN_BREAK','HIDDEN_RESPONSE_GAIN','MISSING_SUPPORT')
 eq(collections.Counter(g['split'] for g in groups),{k:54 for k in sp},'splits');eq(J['readings'],432*52,'budget')
 ts=[32,64,128,256,512,1024,2048,4096];xx=np.log(np.array([1/32,1/16,1/8,1/4,1/2,1.]))
 maxerr=0.;spot=0;lp=0
 # The analysis entrypoint is only imported for an adversarial late-Q poison test, not independent numerical derivations.
 import analyze as original
 for g in groups:
  s,ia,ib,io,rep=g['id'].split('|');ia,ib,io,rep=map(int,(ia,ib,io,rep));t=g['truth'];d=r[g['id']];fit=d['fit'];m=fit['metrology']
  rng=np.random.default_rng(np.random.SeedSequence([1318309,sp.index(s),ia,ib,io,rep]));c=float(rng.uniform(.8,1.2));ag=float(rng.uniform(-1,1));aw=float(rng.uniform(-1,1));aq=float(rng.uniform(-1,1))
  eq(c,t['c'],'seed');eq(aq,t['amplitude_log'],'seed')
  D,A,B=t['D'],t['a'],t['beta'];br=t['broken'];breakx=np.maximum(0,xx-math.log(.25))
  for k,z in [('G',ag+D*xx),('K',math.log(c)+A*xx+breakx*(.6 if br else 0)),('W',aw+B*xx-breakx*(.35 if br else 0)),('Q',aq+np.array(t['log_M'])+np.array(t['bias']))]:
   e=rng.uniform(-.015,.015,2*len(z));close(g[k]['y'],np.repeat(z,2)+e,'readings');ck(max(abs(e))<=.015,'noise_box')
  if rep==0:
   actual=[direct_integral(t,T) for T in ts];er=max(abs(np.array(actual)-t['log_M']));maxerr=max(maxerr,er);ck(er<1e-8,'direct_integral')
   spot+=len(ts)
   if m['status'] in ('PASS_DECLARED','FINITE_CUTOFF'):
    sl=slice(0,6) if g['declared']['transport']=='BROKEN' else slice(None)
    tests=[('G','G',slice(None)),('K','K',sl),('W','W',sl)]+([('K_hi','K',slice(6,None)),('W_hi','W',slice(6,None))] if 'K_hi' in m else [])
    for key,k,si in tests:close(interval(g[k],si),m[key]['interval'],'LP',1e-8);lp+=1
   # Adversarial reserve-poison: all late Q changed to huge values; fit identical.
   poison=copy.deepcopy(g);poison['Q']['y'][8:]=[1e9]*8
   eq(original.fit(poison),fit,'late_Q_poison')
  if m['status'] in ('PASS_DECLARED','FINITE_CUTOFF'):
   d0,a0,b0=[m[k]['interval'] for k in ('G','K','W')];corner=[2-(x+y)/z for x,y,z in itertools.product(d0,b0,a0)]
   close(m['s_interval'],[min(corner),max(corner)],'s_bounds')
   ref=[2*x-y for x,y in itertools.product(a0,b0)];close(m['R_interval'],[min(ref),max(ref)],'R_bounds')
   for k,v in [('D',D),('a',A),('beta',B),('s',t['s'])]:
    it={'D':d0,'a':a0,'beta':b0,'s':m['s_interval']}[k]
    eq(it[0]<=v<=it[1],d['coverage'][k],'coverage')
  if g['declared']['support'] in ('FINITE','UNKNOWN'):eq(m['sign'],None,'refuse_support')
  y=np.array(g['Q']['y']).reshape(8,2).mean(1);tr=np.array(t['log_M'])+t['amplitude_log']
  for k,v in fit['predicted_log_M'].items():
   v=np.array(v);l=d['loss'][k]
   close(np.mean(np.abs(v[:4]-y[:4])),l['MAE_early'],'early_score')
   close(np.mean(np.abs(v[4:]-y[4:])),l['MAE_late'],'late_score')
   close(np.mean(np.abs(v[4:]-tr[4:])),l['MAE_late_latent'],'latent_score')
 for s,v in R['summary'].items():
  rr=[x for x in r.values() if x['split']==s];eq(len(rr),v['n'],'summary')
  for k,l in v['model'].items():
   ar=[x['loss'][k] for x in rr if k in x['loss']]
   for key in ('MAE_early','MAE_late','MAE_late_latent'):close(np.mean([x[key] for x in ar]),l[key],'summary_score')
  eq(sum(x['fit']['metrology']['sign'] is not None and x['fit']['metrology']['sign']!=x['physical_asymptotic_s_sign'] for x in rr),v['sign_errors'],'sign_error')
 rr=[x for x in r.values() if x['split']=='HELD_PURE'];rng=np.random.default_rng(1318310);ix=rng.integers(54,size=(5000,54))
 for k,v in R['contrasts'].items():
  diff=np.array([x['loss'][k]['MAE_late']-x['loss']['CONDITIONAL']['MAE_late'] for x in rr]);close(np.mean(diff),v['delta'],'contrast')
  ci=np.quantile(diff[ix].mean(1),[.05/6,1-.05/6]);close(ci,v['CI'],'bootstrap');eq(bool(ci[0]>0),v['positive'],'gate')
 out={'checks':dict(C),'total':sum(C.values()),'direct_integral_points':spot,'max_direct_error_log':maxerr,'LP_calls':lp,'source_sha':sha(a.evidence),'results_sha':sha(a.results)}
 Path(a.output).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(out)
if __name__=='__main__':main()
