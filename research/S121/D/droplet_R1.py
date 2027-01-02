#!/usr/bin/env python3
"""Real 33% 3D droplets: relative transport and return endpoint diagnostic."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,gzip,hashlib,json,math
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.distance import pdist
from scipy.stats import chi2
HERE=Path(__file__).resolve().parent
P=json.loads((HERE/'droplet_R1_protocol.json').read_text())
RAD=[.2,.4,.8]; LAGS=[10,20,30]
CHECK={}
def ck(k,b):
 CHECK[k]=CHECK.get(k,0)+1; assert b,k
def sqpair(x,t,ids,L,part,mid):
 vec=[]
 for id in np.unique(ids):
  ix=np.flatnonzero(ids==id); order=np.argsort(t[ix],kind='stable'); ix=ix[order]; ti=t[ix]; keep=(ti<=mid if part=='first' else ti>mid)
  ti=ti[keep]; xx=x[ix][keep]
  if len(ti)<2:continue
  j=np.searchsorted(ti,ti+L,'left'); ok=j<len(ti); i=np.flatnonzero(ok); i=i[ti[j[i]]==ti[i]+L]
  if len(i):vec.append(xx[j[i]]-xx[i])
 return np.vstack(vec) if vec else np.empty((0,3))
def measure(delta,tau):
 sq=np.sum(delta**2,axis=1); mean=delta.mean(axis=0); msd=float(sq.mean()); centered=float(np.mean(np.sum((delta-mean)**2,axis=1)))
 ck('variance_decomposition',abs(msd-centered-np.dot(mean,mean))<max(1e-12,msd*1e-12)); ck('positive_msd',msd>0)
 return {'pairs':len(sq),'MSD_um2':msd,'centered_MSD_um2':centered,'mean_displacement_um':mean.tolist(),'component_MSD_um2':np.mean(delta**2,axis=0).tolist(),'D_eff_um2_s':msd/(6*tau),'return_endpoint_rate':{str(r):float(np.mean(sq<=r*r)) for r in RAD}}
def read(file,dt,split):
 blob=file.read_bytes(); v=np.loadtxt(gzip.decompress(blob).splitlines()); n=file.name
 d=3; R=int(n.rsplit('-',1)[-1].split('.')[0])/100
 row={'file':n,'split':split,'sha256':hashlib.sha256(blob).hexdigest(),'bytes':len(blob),'R_um':R,'dt_s':dt,'viscosity_mPa_s':15.2 if 'highvisc' in n else 5.7,'observed_spatial_dimension':d}
 if v.ndim!=2 or v.shape[1]!=5 or not np.isfinite(v).all():
  return row|{'status':'REFUSE_FORMAT'}
 x=v[:,:3];t=v[:,3]; ids=v[:,4]; k=np.column_stack((ids,t))
 if not (np.all(t==np.rint(t)) and np.all(ids==np.rint(ids)) and len(v)==len(np.unique(k,axis=0))):
  return row|{'status':'REFUSE_FRAME_OR_ID'}
 diameter=float(pdist(x[ConvexHull(x).vertices]).max()); row.update(diameter_um=diameter,diameter_limit_um=2*R+2.16,rows=len(v),tracks=len(np.unique(ids)),first_frame=int(t.min()),last_frame=int(t.max()))
 if diameter>2*R+2.16:return row|{'status':'REFUSE_GEOMETRY'}
 mid=int((t.min()+t.max())//2); pairs={}
 # Qualify all supports before computing any target score.
 for seconds in LAGS:
  L=int(np.floor(seconds/dt+.5)); tau=L*dt; first=sqpair(x,t,ids,L,'first',mid);second=sqpair(x,t,ids,L,'second',mid)
  if min(len(first),len(second))<100:return row|{'status':'REFUSE_PAIR_SUPPORT','failing_lag_s':seconds,'counts':[len(first),len(second)]}
  pairs[seconds]=(tau,first,second)
 row['status']='QUALIFIED_DECLARED_RELATIVE_COORDINATES_ONLY'
 row['cutoff_frame']=mid; values={}
 for seconds,(tau,first,second) in pairs.items():
  a,b=measure(first,tau),measure(second,tau)
  gauss={str(r):float(chi2.cdf(3*r*r/a['MSD_um2'],df=3)) for r in RAD}
  empirical=a['return_endpoint_rate']
  err={m:{str(r):abs(v[str(r)]-b['return_endpoint_rate'][str(r)]) for r in RAD} for m,v in [('Gaussian',gauss),('empirical_prefix',empirical)]}
  values[str(seconds)]={'actual_lag_s':tau,'first':a,'second':b,'predicted_return':{'Gaussian':gauss,'empirical_prefix':empirical},'absolute_error':err}
 row['lags']=values
 ts=np.array([q['actual_lag_s'] for q in values.values()]); row['msd_log_slope']={m:float(np.polyfit(np.log(ts),np.log([q[m]['MSD_um2'] for q in values.values()]),1)[0]) for m in ('first','second')}
 return row
def main():
 p=argparse.ArgumentParser();p.add_argument('--dev',type=Path,default=HERE.parent/'private/droplet_dev');p.add_argument('--held',type=Path,default=HERE.parent/'private/droplet_held');p.add_argument('--out',type=Path,default=HERE/'droplet_R1_results.json');a=p.parse_args()
 rows=[]
 for split,path in [('dev',a.dev),('held',a.held)]:
  for name,dt in sorted(P[split].items()):
   rows.append(read(path/name,dt,split.upper()))
 held=[r for r in rows if r['split']=='HELD' and r['status'].startswith('QUALIFIED')]
 dev=[r for r in rows if r['split']=='DEV' and r['status'].startswith('QUALIFIED')]
 ck('split_disjoint',not set(r['file'] for r in held)&set(r['file'] for r in dev))
 summary={'DEV_qualified':len(dev),'HELD_qualified':len(held),'HELD_refused':4-len(held),'comparison_scope':'Per droplet macro descriptive; four held units, no hypothesis test, no physical recurrence law.'}
 if held:
  per={}
  for r in held:
   per[r['file']]={m:float(np.mean([e['absolute_error'][m][str(rad)] for e in r['lags'].values() for rad in RAD])) for m in ('Gaussian','empirical_prefix')}
  summary['macro_MAE']={m:float(np.mean([r[m] for r in per.values()])) for m in ('Gaussian','empirical_prefix')}
  summary['per_held_droplet_MAE']=per
  paired=[]
  for band in ('small','large'):
   h=sorted([r for r in held if r['viscosity_mPa_s']==15.2],key=lambda r:r['R_um']); l=sorted([r for r in held if r['viscosity_mPa_s']==5.7],key=lambda r:r['R_um'])
   if len(h)!=2 or len(l)!=2:break
   H=h[0 if band=='small' else 1]; L=l[0 if band=='small' else 1]
   paired.append({'radius_band':band,'high':H['file'],'low':L['file'],'R_high_um':H['R_um'],'R_low_um':L['R_um'],'high_MSD_suffix_30':H['lags']['30']['second']['MSD_um2'],'low_MSD_suffix_30':L['lags']['30']['second']['MSD_um2'],'high_return_suffix_lag30':H['lags']['30']['second']['return_endpoint_rate'],'low_return_suffix_lag30':L['lags']['30']['second']['return_endpoint_rate']})
  summary['matched_radius_descriptives']=paired
 a.out.write_text(json.dumps({'scope':P['scope'],'checks':CHECK,'rows':rows,'summary':summary},sort_keys=True,indent=2)+'\n')
 print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
