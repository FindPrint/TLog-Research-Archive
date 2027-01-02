"""Frozen early-only model fit and conditional bounds."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,math,itertools,json
from pathlib import Path
import numpy as np
from scipy.optimize import minimize_scalar
from run import dump,sha,T,KC,response,GROUPS
def slope(m,sl=slice(None)):
 x,y=np.asarray(m['x'])[sl],np.asarray(m['y'])[sl];e=m['epsilon'];lo=-math.inf;hi=math.inf
 for i,j in itertools.combinations(range(len(x)),2):
  dx=x[j]-x[i];dy=y[j]-y[i]
  if dx==0:
   if abs(dy)>2*e:return None
  else:lo=max(lo,(dy-2*e)/dx);hi=min(hi,(dy+2*e)/dx)
 if lo>hi:return None
 p=np.linalg.lstsq(np.column_stack([x,np.ones(len(x))]),y,rcond=None)[0]
 # Point fit projected into feasible slope interval; intercept chosen feasible if necessary.
 z=float(np.clip(p[0],lo,hi));r=y-z*x;ci=(float(max(r-e)),float(min(r+e)))
 if ci[0]>ci[1]+1e-12:return None
 return {'interval':[float(lo),float(hi)],'point':z,'intercept':float(np.clip(p[1],ci[0],ci[1]))}
def affine_bounds_at(m,fit,where,sl):
 x=np.asarray(m['x'])[sl];y=np.asarray(m['y'])[sl];e=m['epsilon'];lo,hi=fit['interval']
 # conservative envelope from each observation with uncertain slope
 lowers=[];uppers=[]
 for u,v in zip(x,y):
  w=[(where-u)*lo,(where-u)*hi];lowers.append(v-e+min(w));uppers.append(v+e+max(w))
 return [max(lowers),min(uppers)]
def qualification(g):
 decl=g['declared'];G=slope(g['G'])
 if decl['support']=='UNKNOWN':return {'status':'UNKNOWN_SUPPORT','sign':None}
 br=decl['transport']=='BROKEN';sl=slice(0,6) if br else slice(None)
 K=slope(g['K'],sl);W=slope(g['W'],sl)
 if not (G and K and W):return {'status':'INCONSISTENT_GEOMETRY_OR_BAND','sign':None}
 if min(G['interval'][0],K['interval'][0],G['interval'][0]+W['interval'][0])<=0:return {'status':'NONPOSITIVE_SUPPORT','sign':None}
 out={'G':G,'K':K,'W':W,'status':'PASS_DECLARED','broken':br}
 if br:
  H=slope(g['K'],slice(6,None));B=slope(g['W'],slice(6,None))
  if H is None or B is None or min(H['interval'][0],G['interval'][0]+B['interval'][0])<=0:return {'status':'INCONSISTENT_HIGH_BAND','sign':None}
  for m,l,h in ((g['K'],K,H),(g['W'],W,B)):
   z=math.log(decl['kc']);L=affine_bounds_at(m,l,z,slice(0,6));R=affine_bounds_at(m,h,z,slice(6,None))
   if max(L[0],R[0])>min(L[1],R[1]):return {'status':'DISCONTINUITY','sign':None}
  out.update(K_hi=H,W_hi=B)
 D,a,b=G['interval'],K['interval'],W['interval']
 S=[2-(D[1]+b[1])/a[0],2-(D[0]+b[0])/a[1]]
 out.update(s_interval=S,R_interval=[2*a[0]-b[1],2*a[1]-b[0]],sign=None if S[0]<=0<=S[1] else 1 if S[0]>0 else -1)
 if decl['support']=='FINITE':out.update(status='FINITE_CUTOFF',sign=None)
 return out
def logs(s):
 z=np.log(T/16)
 if abs(s)<1e-8:return np.log(z)+.5*s*z
 return np.log(np.expm1(s*z)/s)
def amplitude(v,y):return float(np.mean(y-v[:4]))
def shape_fit(fun,y,bounds):
 def obj(p):
  z=fun(p);r=y-(z[:4]+amplitude(z,y));return float(r@r)
 r=minimize_scalar(obj,bounds=bounds,method='bounded',options={'xatol':1e-10})
 # Include endpoints and zero if allowed; deterministic tie.
 choices=[float(r.x),*bounds]+([0.] if bounds[0]<=0<=bounds[1] else [])
 return min(choices,key=lambda p:(obj(p),p))
def fit(g):
 q=qualification(g);y=np.asarray(g['Q']['y']).reshape(-1,2).mean(1)[:4]
 shapes={'LOG':logs(0.)};par={'LOG':0.}
 for name,bd in [('FREE',(-2.5,2.5)),('POWER',(.02,2.5)),('SAT_POWER',(-2.5,-.02))]:
  s=shape_fit(logs,y,bd);shapes[name]=logs(s);par[name]=s
 expfun=lambda z:np.log(-np.expm1(-np.exp(z)*(T-16)))
 zz=shape_fit(expfun,y,(math.log(1e-5),0.));shapes['SAT_EXP']=expfun(zz);par['SAT_EXP']=math.exp(zz)
 if q['status'] in ('PASS_DECLARED','FINITE_CUTOFF'):
  D,a,b=[q[k]['point'] for k in ('G','K','W')];c=math.exp(q['K']['intercept'])
  for name,s in [('REF4',(4-D)/a),('CONDITIONAL',2-(D+b)/a)]:shapes[name]=logs(s);par[name]=s
  try:
   shapes['FORWARD']=response(D,a,b,c,g['declared']['kmin'],q['broken'],q.get('K_hi',{}).get('point'),q.get('W_hi',{}).get('point'))
  except (AssertionError,ValueError,FloatingPointError):q['forward_refusal']='INVALID_NUMERIC_CONTRACT'
 predictions={k:(v+amplitude(v,y)).tolist() for k,v in shapes.items()}
 return {'metrology':q,'parameters':par,'predicted_log_M':predictions}
def analyze(e):
 rows=[]
 for g in e['groups']:
  a=fit(g);q=a['metrology'];tr=g['truth'];y=np.asarray(g['Q']['y']).reshape(-1,2).mean(1);latent=np.array(tr['log_M'])+tr['amplitude_log']
  loss={k:{'MAE_early':float(np.mean(np.abs(np.array(v[:4])-y[:4]))),'MAE_late':float(np.mean(np.abs(np.array(v[4:])-y[4:]))),'MAE_late_latent':float(np.mean(np.abs(np.array(v[4:])-latent[4:])))} for k,v in a['predicted_log_M'].items()}
  cover={}
  for name,k in [('D','G'),('a','K'),('beta','W')]:
   ii=q.get(k,{}).get('interval');cover[name]=ii is not None and ii[0]<=tr[name]<=ii[1]
  ii=q.get('s_interval');cover['s']=ii is not None and ii[0]<=tr['s']<=ii[1]
  rows.append({'id':g['id'],'split':g['split'],'fit':a,'loss':loss,'coverage':cover,'true_s':tr['s'],'physical_asymptotic_s_sign':-1 if tr['kmin']>0 else int(np.sign(tr['s'])) if abs(tr['s'])>1e-12 else 0})
 summaries={}
 for sp in GROUPS:
  rr=[r for r in rows if r['split']==sp];v={'n':len(rr),'status':{},'coverage':{},'model':{}}
  for k in sorted({r['fit']['metrology']['status'] for r in rr}):v['status'][k]=sum(r['fit']['metrology']['status']==k for r in rr)
  for k in rr[0]['coverage']:v['coverage'][k]=sum(r['coverage'][k] for r in rr)
  ss=[r for r in rr if r['fit']['metrology']['sign'] is not None];v['certified']=len(ss);v['sign_errors']=sum(r['fit']['metrology']['sign']!=r['physical_asymptotic_s_sign'] for r in ss)
  for k in sorted({k for r in rr for k in r['loss']}):
   a=[r['loss'][k] for r in rr if k in r['loss']];v['model'][k]={'n':len(a),**{l:float(np.mean([r[l] for r in a])) for l in a[0]}}
  summaries[sp]=v
 rr=[r for r in rows if r['split']=='HELD_PURE'];rng=np.random.default_rng(1318310);idx=rng.integers(len(rr),size=(5000,len(rr)));contrasts={}
 for k in ('LOG','REF4','FREE'):
  d=np.array([r['loss'][k]['MAE_late']-r['loss']['CONDITIONAL']['MAE_late'] for r in rr])
  ci=np.quantile(d[idx].mean(1),[.05/6,1-.05/6]);contrasts[k]={'delta':float(np.mean(d)),'CI':ci.tolist(),'positive':bool(ci[0]>0)}
 g1=all(all(summaries[sp]['coverage'][k]==54 for k in ('D','a','beta','s')) and summaries[sp]['sign_errors']==0 for sp in ('HELD_PURE','HELD_BROKEN')) and all(summaries[sp]['certified']==0 for sp in ('HELD_FINITE','MISSING_SUPPORT'))
 g2=all(contrasts[k]['positive'] for k in ('LOG','REF4'))
 g3=all(summaries[sp]['model']['FORWARD']['MAE_late']<summaries[sp]['model']['FREE']['MAE_late'] for sp in ('HELD_FINITE','HELD_BROKEN'))
 return {'rows':rows,'summary':summaries,'contrasts':contrasts,'gates':{'G1':g1,'G2':g2,'G3':g3,'G4':'DESCRIPTIVE'}}
def main():
 p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--output',required=True);args=p.parse_args()
 j=json.loads(Path(args.evidence).read_text());a=analyze(j);a['source_sha']=sha(args.evidence);Path(args.output).write_text(json.dumps(a,sort_keys=True,separators=(',',':'),allow_nan=False,default=lambda o:o.item() if isinstance(o,np.generic) else (_ for _ in ()).throw(TypeError(type(o))))+'\n');print(a['gates'])
if __name__=='__main__':main()
