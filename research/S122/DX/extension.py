"""S122-DX: exploratory decomposition of S122-D (no new reserve)."""
import argparse,sys,math,json,collections
from pathlib import Path
import numpy as np
from scipy.special import ndtr
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent.parent/'D/public'))
import study as D
MODELS=('empirical','iso_raw','iso_centered','drift_only','anisotropy_only','full','shrink_DEV')
KEYS=('radial','x+','x-','y+','y-')
def gaussian(mu,cov):
 out={}
 for r in D.R:
  p,err=D.gaussian_disk(mu,cov,r);assert p is not None
  z={'radial':p}
  for i,k in enumerate(('x','y')):
   sd=np.sqrt(cov[i,i]);z[k+'+']=float(ndtr((mu[i]-r)/sd));z[k+'-']=float(ndtr((-r-mu[i])/sd))
  out[str(r)]=z
 return out
def ess(a):
 z=a.astype(float)-np.mean(a);n=len(z);den=np.dot(z,z)
 if not den:return None
 ac=np.correlate(z,z,'full')[n-1:]/den
 # successive pairs of lags 1+2, 3+4 ... until nonpositive
 tau=1.
 for i in range(1,len(ac)-1,2):
  s=ac[i]+ac[i+1]
  if s<=0:break
  tau+=2*s
 return float(n/max(tau,1))
def diagnostics(u,v,k,dt):
 def one(x):
  m=x.mean(0);c=(x-m).T@(x-m)/len(x);ev=np.linalg.eigvalsh(c); return m,c,float(np.dot(m,m)/(np.trace(c)+np.dot(m,m))),float(ev[1]/ev[0])
 m,c,f,ar=one(u);n,e,g,br=one(v)
 return {'drift_fraction_prefix':f,'drift_fraction_suffix':g,'anisotropy_prefix':ar,'anisotropy_suffix':br,'mean_cosine':float(np.dot(m,n)/(np.linalg.norm(m)*np.linalg.norm(n))) if np.linalg.norm(m)*np.linalg.norm(n)>0 else None,'prefix_drift_speed':float(np.linalg.norm(m)/dt),'suffix_drift_speed':float(np.linalg.norm(n)/dt),'centered_MSD_prefix':float(np.trace(c)),'centered_MSD_suffix':float(np.trace(e))}
def run(source,original):
 old=json.loads(original.read_text()); lookup={(r['condition'],r['block']):r for r in old['rows']}
 data=D.parse(source);rows=[]; checks=collections.Counter()
 for meta,x in data:
  archived=lookup[meta['condition'],meta['block']]
  if not archived['status'].startswith('QUALIFIED'):continue
  q={'condition':meta['condition'],'block':meta['block'],'split':meta['split'],'lags':{}};n=len(x);a,b=x[:n//2],x[n//2:]
  for lag,orig in archived['lags'].items():
   k=orig['lag_frames'];u=a[k:]-a[:-k];v=b[k:]-b[:-k];mu=u.mean(0);cov=(u-mu).T@(u-mu)/len(u);cen=np.trace(cov)/2;raw=np.mean(np.sum(u*u,axis=1))/2
   preds={'empirical':D.evs(u),'iso_raw':D.predict(u,D.mp(u))[0]['Gaussian_iso'],'iso_centered':gaussian(np.zeros(2),np.eye(2)*cen),'drift_only':gaussian(mu,np.eye(2)*cen),'anisotropy_only':gaussian(np.zeros(2),cov),'full':gaussian(mu,cov)}
   y=D.evs(v)
   for r in D.R:
    for key in KEYS:
     for mod,legacy in [('empirical','empirical'),('iso_raw','Gaussian_iso'),('full','Gaussian_full')]:
      assert abs(preds[mod][str(r)][key]-orig['prediction'][legacy][str(r)][key])<1e-9,(meta['condition'],meta['block'],lag,r,key,mod,preds[mod][str(r)][key],orig['prediction'][legacy][str(r)][key]);checks['legacy_pred']+=1
     assert y[str(r)][key]==orig['suffix_events'][str(r)][key];checks['legacy_target']+=1
   es=[]
   for d in (u,v):
    for r in D.R:
     inds=[np.sum(d*d,axis=1)<=r*r,d[:,0]>r,d[:,0]<-r,d[:,1]>r,d[:,1]<-r]
     es.extend([{'n':len(ii),'ess':ess(ii)} for ii in inds])
   q['lags'][lag]={'preds':preds,'events':y,'diagnostics':diagnostics(u,v,k,orig['actual_lag_s']),'ess':es,'actual_lag_s':orig['actual_lag_s']}
  rows.append(q)
 def group_loss(q,m,w=None,lag=None,rad=None,kind=None):
  vals=[]
  for l,a in q['lags'].items():
   if lag is not None and l!=lag:continue
   for r,e in a['events'].items():
    if rad is not None and r!=rad:continue
    for key,v in e.items():
     if kind=='radial' and key!='radial' or kind=='signed' and key=='radial':continue
     p=(w*a['preds']['empirical'][r][key]+(1-w)*a['preds']['full'][r][key]) if m=='shrink_DEV' else a['preds'][m][r][key]
     vals.append(abs(v-p))
  return float(np.mean(vals))
 dev=[r for r in rows if r['split']=='DEV'];held=[r for r in rows if r['split']=='HELD']
 devgrid={w:float(np.mean([(group_loss(q,'shrink_DEV',w,kind='radial')+group_loss(q,'shrink_DEV',w,kind='signed'))/2 for q in dev])) for w in (0,.25,.5,.75,1.)}
 w=min(devgrid,key=devgrid.get);summary={};rng=np.random.default_rng(122997); strata=np.array([q['condition'] for q in held]);rep=np.zeros((20000,len(held)),int)
 for s in np.unique(strata):
  ix=np.where(strata==s)[0]; draws=rng.choice(ix,size=(len(rep),len(ix)))
  for j in ix:rep[:,j]=(draws==j).sum(axis=1)
 for kind in ('radial','signed'):
  x={m:np.array([group_loss(q,m,w,kind=kind) for q in held]) for m in MODELS}
  summary[kind]={'MAE':{m:float(z.mean()) for m,z in x.items()},'gain_full':{},'lag':{},'radius':{},'condition':{}}
  for m,z in x.items():
   if m=='full':continue
   delta=z-x['full'];bb=rep@delta/len(delta);summary[kind]['gain_full'][m]={'mean':float(delta.mean()),'ci_bonferroni_nominal':np.quantile(bb,[.05/24,1-.05/24]).tolist(),'full_better':int(np.count_nonzero(delta>0))}
  for dim,vals in [('lag',('0.1','0.2','0.4')),('radius',tuple(map(str,D.R))),('condition',tuple(np.unique(strata)))]:
   for val in vals:
    s=[q for q in held if dim!='condition' or q['condition']==val];summary[kind][dim][val]={m:float(np.mean([group_loss(q,m,w,lag=val if dim=='lag' else None,rad=val if dim=='radius' else None,kind=kind) for q in s])) for m in MODELS}
 di={}
 for lag in ('0.1','0.2','0.4'):
  z=[q['lags'][lag] for q in held];diag={k:float(np.median([x['diagnostics'][k] for x in z if x['diagnostics'][k] is not None])) for k in z[0]['diagnostics']};es=[v for x in z for v in x['ess'] if v['ess'] is not None];diag['indicator_ESS_fraction_median']=float(np.median([v['ess']/v['n'] for v in es]));diag['indicator_ESS_fraction_range']=[min(v['ess']/v['n'] for v in es),max(v['ess']/v['n'] for v in es)];diag['constant_indicators']=sum(v['ess'] is None for x in z for v in x['ess']);di[lag]=diag
 slopes={}
 for part in ('prefix','suffix'):
  z=[]
  for q in held:
   a=list(q['lags'].values());t=np.array([x['actual_lag_s'] for x in a]);diag=[x['diagnostics'] for x in a];mean=np.array([d[part+'_drift_speed']*tt for d,tt in zip(diag,t)]);var=np.array([d['centered_MSD_'+part] for d in diag]);z.append([float(np.polyfit(np.log(t),np.log(mean),1)[0]),float(np.polyfit(np.log(t),np.log(var),1)[0])])
  slopes[part]={'mean_displacement_magnitude_log_slope_median':float(np.median(np.array(z)[:,0])),'centered_MSD_log_slope_median':float(np.median(np.array(z)[:,1])),'range':{'mean':list(map(float,[np.min(np.array(z)[:,0]),np.max(np.array(z)[:,0])])),'centered_MSD':list(map(float,[np.min(np.array(z)[:,1]),np.max(np.array(z)[:,1])]))}}
 imbalance={}
 for lag in ('0.1','0.2','0.4'):
  imbalance[lag]={}
  for r in map(str,D.R):
   pre=np.array([[q['lags'][lag]['preds']['empirical'][r][k+'+']-q['lags'][lag]['preds']['empirical'][r][k+'-'] for k in ('x','y')] for q in held])
   suf=np.array([[q['lags'][lag]['events'][r][k+'+']-q['lags'][lag]['events'][r][k+'-'] for k in ('x','y')] for q in held])
   mask=np.linalg.norm(pre,axis=1)*np.linalg.norm(suf,axis=1)>0
   imbalance[lag][r]={'median_norm_prefix':float(np.median(np.linalg.norm(pre,axis=1))),'median_norm_suffix':float(np.median(np.linalg.norm(suf,axis=1))),'cosine_median_nonzero':float(np.median(np.sum(pre[mask]*suf[mask],axis=1)/(np.linalg.norm(pre[mask],axis=1)*np.linalg.norm(suf[mask],axis=1)))) if np.any(mask) else None,'n_nonzero_pairs':int(mask.sum())}
 sym1=gaussian(np.array([.25,-.13]),np.array([[.1,.03],[.03,.06]]));sym2=gaussian(np.array([-.25,.13]),np.array([[.1,.03],[.03,.06]]))
 for r in map(str,D.R):
  assert abs(sym1[r]['radial']-sym2[r]['radial'])<1e-9
  assert sym1[r]['x+']==sym2[r]['x-'];assert sym1[r]['y+']==sym2[r]['y-'];checks['gaussian_symmetry']+=3
 return {'qualification':{'DEV':len(dev),'HELD':len(held),'refused_retained':50-len(rows)},'dev_shrinkage_grid':devgrid,'selected_empirical_weight':w,'summary':summary,'held_diagnostics':di,'held_log_slopes':slopes,'held_signed_imbalance':imbalance,'checks':dict(checks),'symmetry_example':{'mu_and_minus_mu':sym1,'minus_mu':sym2}}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--original',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.write_text(json.dumps(run(a.source,a.original),sort_keys=True,indent=2,allow_nan=False)+'\n')
