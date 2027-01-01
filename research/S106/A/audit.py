"""Independent numerical and bookkeeping audit, not an independent experiment."""
import json,hashlib,os,pathlib,sys,math
import numpy as np
from scipy.spatial.distance import cdist
import study
from pathlib import Path
R=Path(__file__).resolve().parent
check_count=0
def check(x):
 global check_count
 if not x:raise AssertionError('audit check '+str(check_count+1))
 check_count+=1
def close(a,b):
 return math.isclose(a,b,rel_tol=2e-9,abs_tol=2e-9)
def read(f):return json.loads((R/f).read_text())
for row in (R/'GEL.sha256').read_text().splitlines():
 h,p=row.split();check(study.sha(R/p)==h)
seal=read('TRAIN_seal.json')
for p in ['train','calibration']:check(seal[p+'_sha256']==study.sha(R/(p+'.json')))
tr=read('train.json');he=read('held_rows.json');sr=read('stress_rows.json');cal=read('calibration.json');res=read('results.json')
p=read('protocol.json');methods=p['estimators']
check(len(tr)==180);check(len(he)==720);check(len(sr)==350)
for rows,split in ((tr,'train'),(he,'held')):
 expected={(f,d,j,n) for f,reps in p[split].items() for d in range(1,11) for j in range(reps) for n in p['sample_counts']}
 check(len({(r['family'],r['D'],r['j'],r['n']) for r in rows})==len(rows));check({(r['family'],r['D'],r['j'],r['n']) for r in rows}==expected)
 for r in rows:
  check(r['m']==(r['D'] if r['family']=='full' else 2*r['D']+4))
  check(r['D_observed']==(r['m'] if r['family']=='noisy' else r['D']))
  check(r['f3_n']==min(420,r['n']))
  for m in methods:
   a=r['value'][m];s=r['status'][m];check((a is None)==(not s.startswith('AVAILABLE')))
   if a is not None:check(np.isfinite(a) and a>0)
# independent slope via covariance and intercept
for n in p['sample_counts']:
 for m in study.DIST:
  a=np.array([[r['value'][m],r['D']] for r in tr if r['n']==n and r['value'][m] is not None])
  x,y=a.T; b=((x-x.mean())*(y-y.mean())).sum()/((x-x.mean())**2).sum(); c=cal[f'{m}:{n}']
  check(close(c['b'],b));check(close(c['a'],y.mean()-b*x.mean()));check(c['pairs']==len(x))
def sign(x):return -1 if x<3.5 else 1 if x>4.5 else 0
for f in p['held']:
 for n in p['sample_counts']:
  rr=[r for r in he if r['family']==f and r['n']==n]
  for m in methods:
   q=res['metrics'][f'{f}:{n}:{m}'];v=[r for r in rr if r['value'][m] is not None]
   check(len(v)==q['available'] and q['total']==len(rr))
   check(sum(q['status_counts'].values())==len(rr))
   if v:
    check(close(sum(abs(r['D']-r['value'][m]) for r in v)/len(v),q['latent_D_discrepancy_MAE']))
    check(close(sum(abs(r['D_observed']-r['value'][m]) for r in v)/len(v),q['observed_support_discrepancy_MAE']))
    check(close(sum(sign(r['D'])==sign(r['value'][m]) for r in v)/len(v),q['ref4_latent_agreement']))
    if m in study.DIST:
     c=cal[f'{m}:{n}'];est=[c['a']+c['b']*r['value'][m] for r in v]
     check(close(sum(abs(r['D']-x) for r,x in zip(v,est))/len(v),q['calibrated_latent_D_discrepancy_MAE']))
     check(close(sum(sign(r['D'])==sign(x) for r,x in zip(v,est))/len(v),q['calibrated_ref4_agreement']))
# Dense Euclidean oracle: selected 36 held raw examples, no scipy tree.
num=0
for r in he:
 if r['D'] not in [1,4,10] or r['j']!=0 or r['n'] not in (96,768):continue
 X=study.world('HELD',r['family'],r['D'],r['j'])[:r['n']]
 mat=cdist(X,X);np.fill_diagonal(mat,np.inf);dists=np.sort(mat,axis=1)[:,:10]
 floor=64*np.finfo(float).eps*np.ptp(X,axis=0).max()
 good=(dists[:,0]>floor);a=np.log(dists[good,9,None]/dists[good,:9]).mean(1);lb=float(np.median(1/a))
 check(close(lb,r['value']['native_LB']))
 good=good & (dists[:,1]>dists[:,0])
 lm=np.sort(np.log(dists[good,1]/dists[good,0]));nk=max(10,round(.9*len(lm)));y=-np.log1p(-np.arange(1,nk+1)/(len(lm)+1))
 t=float(np.dot(lm[:nk],y)/np.dot(lm[:nk],lm[:nk]));check(close(t,r['value']['native_TwoNN']))
 # independent F3 selection, canonical sorted tuples; exact hash
 z=X.copy();z[z==0.]=0.
 z=np.array(sorted(tuple(x) for x in z))
 if len(z)>420:z=z[np.sort(np.random.Generator(np.random.PCG64(0)).choice(len(z),420,replace=False))]
 check(hashlib.sha256(np.ascontiguousarray(z,dtype='<f8').tobytes()).hexdigest()==r['f3_multiset'])
 # covariance eig oracle for PCA variance count where ambient >=2
 if X.shape[1]>1:
  mc=X-X.mean(0); eig=np.linalg.eigvalsh(mc.T@mc)[::-1];k=int(np.searchsorted(np.cumsum(eig)/eig.sum(),.95)+1);check(k==r['value']['native_PCA95'])
 else:check(r['value']['native_PCA95'] is None)
 num+=1
# exact statistics recomputation and statuses/values agreement normal tolerance
for operation in set(x['operation'] for x in sr):
 rr=[r for r in sr if r['operation']==operation]
 check(len(rr)==50)
 for m in methods:
  q=res['stress'][operation][m];pairs=[(x['baseline']['value'][m],x['view']['value'][m]) for x in rr];d=[abs(a-b) for a,b in pairs if a is not None and b is not None]
  check(q['count']==50 and q['paired_available']==len(d))
  check(q['status_equal']==sum(x['baseline']['status'][m]==x['view']['status'][m] for x in rr))
  check(q['agreement']==sum((a is None and b is None) or (a is not None and b is not None and close(a,b)) for a,b in pairs))
  if d:check(close(q['max_abs_change'],max(d)));check(close(q['median_abs_change'],np.median(d)))
 check(res['stress'][operation]['f3_hash_equal']==sum(x['baseline']['f3_multiset']==x['view']['f3_multiset'] for x in rr))
# exact observed alias for two latent generators: known projection discards q latent coordinates.
rng=np.random.default_rng(1060199);Z=rng.normal(size=(256,4));A=Z[:,:2].copy();B=np.concatenate([Z[:,:2],Z[:,2:]],axis=1)[:,:2].copy()
check(np.array_equal(A,B));check(hashlib.sha256(A.tobytes()).digest()==hashlib.sha256(B.tobytes()).digest())
print(json.dumps({'assertions':check_count,'dense_oracles':num,'exact_projection_alias':True,'scope':'independent arithmetic on generated groups, not another physical validation'},sort_keys=True,indent=2))
