#!/usr/bin/env python3
"""S122-D independent real GUV projected motion; no raw source redistribution."""
import argparse,collections,csv,hashlib,io,json,math,zipfile
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.special import ndtr
HERE=Path(__file__).resolve().parent; P=json.loads((HERE/'protocol.json').read_text()); R=(.22,.44,.88); LAGS=(.1,.2,.4)
CHECK=collections.Counter()
def ck(k,b): CHECK[k]+=1;assert b,k
def parse(raw):
 blob=raw.read_bytes();ck('source_sha',hashlib.sha256(blob).hexdigest()==P['source_sha256']);ck('source_bytes',len(blob)==P['source_bytes'])
 data=[]; meta=[]
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  ck('CRC',z.testzip() is None);ck('five_strata',len(z.namelist())==5)
  for name in sorted(z.namelist()):
   phase='PhaseSep' in name; cond='phase' if phase else name.rsplit('_',1)[-1].split('.')[0]
   text=z.read(name).decode(); rows=list(csv.reader(text.splitlines())); start=16 if phase else 17;blocks=[]; current=[]
   for row in rows[start:]+[[]]:
    # permit trailing commas only, refuse internal empty columns on coordinate rows
    trim=list(row)
    while trim and not trim[-1].strip():trim.pop()
    if trim:current.append(trim)
    elif current:blocks.append(current);current=[]
   ids=set()
   for i,b in enumerate(blocks,1):
    ck('block_layout',len(b)==12)
    id_idx=0 if phase else 1; scale_idx=id_idx+1; hz_idx=id_idx+2
    tag=b[id_idx][0]; scale=float(b[scale_idx][0]); fps=float(b[hz_idx][0])
    ck('id_nonduplicate',tag not in ids);ids.add(tag)
    ck('explicit_scale',scale==.11)
    # No numeric use of rows for paper's derived diffusion/viscosity/length.
    x=np.asarray(b[-3],float);y=np.asarray(b[-2],float)
    ck('xy_length',len(x)==len(y));ck('finite_xy',np.isfinite(x).all() and np.isfinite(y).all())
    coords=np.column_stack((x,y))*scale
    row={'condition':cond,'block':i,'id':tag,'split':'DEV' if i%2 else 'HELD','fps':fps,'um_per_px':scale,'n_frames':len(x),'sha256_xy_px':hashlib.sha256(np.column_stack((x,y)).astype('<f8').tobytes()).hexdigest()}
    data.append((row,coords));meta.append(row)
 ck('fifty_blocks',len(data)==50)
 counts=collections.Counter(r['split'] for r,_ in data);ck('frozen_split',counts=={'DEV':27,'HELD':23})
 digests=collections.Counter(r['sha256_xy_px'] for r,_ in data)
 for r,_ in data:
  r['duplicate_xy_trace']=digests[r['sha256_xy_px']]>1
 return data
def mp(d):
 mean=d.mean(axis=0); cen=d-mean; cov=cen.T@cen/len(d); sq=np.sum(d*d,axis=1); msd=float(sq.mean()); cmsd=float(np.trace(cov));ck('variance_decomposition',abs(msd-cmsd-np.dot(mean,mean))<max(1e-12,msd*1e-12))
 ev=np.linalg.eigvalsh(cov);return {'n_pairs':len(d),'mean_um':mean.tolist(),'covariance_um2':cov.tolist(),'MSD_um2':msd,'centered_MSD_um2':cmsd,'anisotropy_ratio':float(ev[1]/ev[0]) if ev[0]>32*np.spacing(max(1.,ev[1])) else None}
def evs(d):
 sq=np.sum(d*d,axis=1);o={}
 for r in R:
  o[str(r)]={'radial':float(np.mean(sq<=r*r)),'x+':float(np.mean(d[:,0]>r)),'x-':float(np.mean(d[:,0]<-r)),'y+':float(np.mean(d[:,1]>r)),'y-':float(np.mean(d[:,1]<-r))}
 return o
def gaussian_disk(mu,cov,r):
 sx=math.sqrt(cov[0,0]); k=cov[1,0]/cov[0,0]; sy2=float(cov[1,1]-cov[1,0]**2/cov[0,0])
 if not (sx>0 and sy2>0):return None,None
 sy=math.sqrt(sy2);lo=(-r-mu[0])/sx; hi=(r-mu[0])/sx
 # Integrate z=standardized x, limiting negligible Gaussian tails to |z|<=12.
 lo=max(lo,-12.);hi=min(hi,12.)
 if hi<=lo:return 0.,2e-32
 def f(z):
  x=mu[0]+sx*z; margin=math.sqrt(max(0.,r*r-x*x)); my=mu[1]+k*(x-mu[0]);return math.exp(-z*z/2)/math.sqrt(2*math.pi)*(ndtr((margin-my)/sy)-ndtr((-margin-my)/sy))
 v,err=quad(f,lo,hi,epsabs=1e-10,epsrel=1e-8,limit=100)
 if not np.isfinite(v) or err>2e-7 or not -1e-9<=v<=1+1e-9:return None,float(err)
 return float(min(1.,max(0.,v))),float(err)
def predict(d,stats):
 msd=stats['MSD_um2']; ep=evs(d); mu=np.array(stats['mean_um']); cov=np.array(stats['covariance_um2']); eig=np.linalg.eigvalsh(cov)
 iso={};full={}; errors={}
 for r in R:
  if msd>0:
   sd=math.sqrt(msd/2);tail=float(ndtr(-r/sd))
   iso[str(r)]={'radial':float(-np.expm1(-r*r/msd)),'x+':tail,'x-':tail,'y+':tail,'y-':tail}
  else:iso[str(r)]={k:None for k in ep[str(r)]}
  if eig[0]<=32*np.spacing(max(1.,eig[1])):
   full[str(r)]={k:None for k in ep[str(r)]};errors[str(r)]=None;continue
  val,err=gaussian_disk(mu,cov,r);errors[str(r)]=err; rec={'radial':val}
  for i,key in enumerate(('x','y')):
   s=math.sqrt(cov[i,i]);rec[key+'+']=float(ndtr((mu[i]-r)/s));rec[key+'-']=float(ndtr((-r-mu[i])/s))
  full[str(r)]=rec
 return {'empirical':ep,'Gaussian_iso':iso,'Gaussian_full':full},errors
def analyze(row,x):
 r=dict(row); n=len(x); fps=r['fps']
 if not (20<=fps<=33.4 and n>=80 and not r['duplicate_xy_trace']):return r|{'status':'REFUSE_SUPPORT'}
 d={}
 for lag in LAGS:
  k=int(math.floor(lag*fps+.5)); first=x[:n//2];second=x[n//2:]
  u=first[k:]-first[:-k];v=second[k:]-second[:-k]
  if min(len(u),len(v))<20:return r|{'status':'REFUSE_PAIR_SUPPORT'}
  ck('pair_counts',len(u)==n//2-k and len(v)==n-n//2-k);d[str(lag)]=(k,u,v)
 r['status']='QUALIFIED_PROJECTED_COORDINATES_ONLY'; results={}
 for lag,(k,u,v) in d.items():
  a,b=mp(u),mp(v);p,err=predict(u,a);tau=k/fps
  for o in (a,b):o['D_eff_projected_um2_s']=o['MSD_um2']/(4*tau)
  sq=np.sum(v*v,axis=1);sensitivity={str(rad):{'smaller':float(np.mean(sq<=max(rad-.07,0)**2)),'larger':float(np.mean(sq<=(rad+.07)**2))} for rad in R}
  results[lag]={'lag_frames':k,'actual_lag_s':tau,'prefix':a,'suffix':b,'prediction':p,'Gaussian_full_quadrature_error':err,'suffix_events':evs(v),'suffix_radius_sensitivity':sensitivity}
 r['lags']=results
 for part in ('prefix','suffix'):
  msd=[v[part]['MSD_um2'] for v in results.values()];tt=[v['actual_lag_s'] for v in results.values()];r['MSD_log_slope_'+part]=float(np.polyfit(np.log(tt),np.log(msd),1)[0]) if min(msd)>0 else None
 return r
def scores(rows):
 dev=[r for r in rows if r['status'].startswith('QUALIFIED') and r['split']=='DEV'];held=[r for r in rows if r['status'].startswith('QUALIFIED') and r['split']=='HELD'];models=('empirical','Gaussian_iso','Gaussian_full','DEV_group_mean')
 # DEV-only baseline based on prefix rates in same stratum, not HELD data.
 avg={}
 for r in dev:
  for l,o in r['lags'].items():
   for rad,e in o['prediction']['empirical'].items():
    for k,v in e.items():avg.setdefault((r['condition'],l,rad,k),[]).append(v)
 avg={k:float(np.mean(v)) for k,v in avg.items()}
 table=[]; ncell=collections.Counter()
 for r in held:
  q={m:{'radial':[],'signed':[]} for m in models}
  for l,o in r['lags'].items():
   for rad,e in o['suffix_events'].items():
    for k,y in e.items():
     p={m:o['prediction'][m][rad][k] for m in models[:-1]};p['DEV_group_mean']=avg.get((r['condition'],l,rad,k))
     if any(v is None for v in p.values()):ncell['unresolved_'+('radial' if k=='radial' else 'signed')]+=1;continue
     kind='radial' if k=='radial' else 'signed';ncell['common_'+kind]+=1
     for m,v in p.items():q[m][kind].append(abs(y-v))
  table.append({'condition':r['condition'],'block':r['block'],'id':r['id'],'MAE':{m:{k:float(np.mean(v)) if v else None for k,v in d.items()} for m,d in q.items()},'common_counts':{k:len(q['empirical'][k]) for k in ('radial','signed')}})
 summary={}
 for kind in ('radial','signed'):
  full=[q for q in table if q['MAE']['empirical'][kind] is not None];summary[kind]={'n_groups':len(full),'MAE':{m:float(np.mean([q['MAE'][m][kind] for q in full])) for m in models},'contrasts':{}}
  for m in models[1:]:
   diff=np.array([q['MAE'][m][kind]-q['MAE']['empirical'][kind] for q in full]);g=np.array([q['condition'] for q in full]);rng=np.random.default_rng(122049);rep=np.zeros(5000)
   for s in np.unique(g):
    x=diff[g==s];rep+=x[rng.integers(len(x),size=(len(rep),len(x)))].sum(axis=1)
   rep/=len(diff);low,high=np.quantile(rep,[.005,.995])
   summary[kind]['contrasts'][m]={'gain_empirical':float(diff.mean()),'ci99_percentile_conditional_GUV':list(map(float,[low,high])),'empirical_better_groups':int(np.count_nonzero(diff>0)),'ties':int(np.count_nonzero(diff==0)),'other_better_groups':int(np.count_nonzero(diff<0))}
  summary[kind]['by_condition']={s:{m:float(np.mean([q['MAE'][m][kind] for q in full if q['condition']==s])) for m in models} for s in sorted(set(q['condition'] for q in full))}
 return {'DEV_qualified':len(dev),'HELD_qualified':len(held),'per_GUV':table,'summary':summary,'common_cell_counts':dict(ncell)}
def main():
 a=argparse.ArgumentParser();a.add_argument('--source',type=Path,default=HERE.parent/'private/membrane_supp.zip');a.add_argument('--out',type=Path,default=HERE/'results.json');a.add_argument('--smoke',action='store_true');a=a.parse_args()
 data=parse(a.source)
 if a.smoke: # smoke only structural parser and first DEV
  q=analyze(*data[0]);print(q['status'],q['n_frames']);return
 rows=[analyze(r,x) for r,x in data];result=scores(rows)
 a.out.write_text(json.dumps({'scope':P['scope'],'checks':dict(CHECK),'rows':rows,'prediction_evaluation':result},sort_keys=True,indent=2,allow_nan=False)+'\n')
 print(json.dumps(result['summary'],indent=2))
if __name__=='__main__':main()
