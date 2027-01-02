"""Direct metrology on an unchanged V366; no scientific inference."""
import argparse, hashlib, importlib.util, sys, json, math
from pathlib import Path
import numpy as np
from scipy.spatial.distance import cdist
from collections import Counter
SHA='6f022d1f9b4152a7476b99f6595702e4814e49656b646dfe536c37bd0e2827ca'
def load(path):
 assert hashlib.sha256(path.read_bytes()).hexdigest()==SHA
 s=importlib.util.spec_from_file_location('tlog_s134f',str(path));m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m);return m
def fin(a):
 return float(a) if a is not None and np.isfinite(a) else None
def pair_oracle(a,k=10):
 D=cdist(a,a);np.fill_diagonal(D,np.inf)
 z=np.sort(D,axis=1)[:,:k]
 logs=np.log(z[:,-1,None])-np.log(z[:,:-1])
 return (float(np.median(1/logs.mean(axis=1))),float((k-1)/logs.sum(axis=1).mean()))
def measure(m,x,w=0):
 a=m.two_nn_points_detail(x);b=m.levina_bickel_cloud_detail(x,10);c=m.s46_pca95_cloud_detail(x)
 f=m.s47_f3_levina_bickel_detail(x,k=10,theiler=w);g=m.s62_f3_d2_detail(x,theiler=w)
 p=m.f3_pca_intrinsic_dimension(x)[0]
 return dict(native_two=fin(a['value']),native_lb=fin(b['value']),native_pca=fin(c['value']),f3_two=fin(m.f3_twonn_dimension(x,w)),f3_lb=fin(f['value']),f3_pca=fin(p),f3_d2=fin(g['value']),
             native_two_status=a['status'],native_lb_status=b['status'],f3_lb_status=f['status'],f3_d2_status=g['status'],d2_stride=g['subsample_stride'],d2_n=g['subsample_vectors'],d2_pairs=g['pairs_eligible_undirected'],lb_n=f['points_after_subsampling'])
def main():
 p=argparse.ArgumentParser();p.add_argument('monolith',type=Path);p.add_argument('out',type=Path);args=p.parse_args();m=load(args.monolith);args.out.mkdir(parents=True,exist_ok=True)
 rng=np.random.default_rng(1340207);rows=[];ordered=[];spectral=[];checks=Counter();diffs=Counter();maxdiff={};cross=Counter()
 keys=('native_two','native_lb','native_pca','f3_two','f3_lb','f3_pca','f3_d2')
 for d in (2,4,6):
  for n in (210,840):
   for j in range(3):
    x=rng.normal(size=(n,d))*np.geomspace(1,1/16,d)
    Q,_=np.linalg.qr(rng.normal(size=(d,d)))
    perm=rng.permutation(n)
    variants={'base':x,'global2':x*2,'relative_units':x*np.geomspace(1,64,d),'rotation':x@Q,'permute':x[perm],'duplicate_col':np.c_[x,x[:,0]]}
    base=measure(m,x)
    for name,cloud in variants.items():
     z=measure(m,cloud)
     assert np.linalg.matrix_rank(cloud)==d; checks['rank_preserved']+=1
     assert z['d2_n']<=220 and z['lb_n']<=420;checks['caps']+=2
     for k in keys:
      a,b=base[k],z[k]
      if a is None or b is None: continue
      delta=abs(a-b)
      if name!='base':
       diffs[name,k,'comparable']+=1
       diffs[name,k,'gt_005']+=delta>.05
       cross[name,k]+=np.sign(a-4)!=np.sign(b-4)
       maxdiff[name,k]=max(delta,maxdiff.get((name,k),0))
      if (name in ('global2','rotation','permute') and k.startswith('native_')) or (name in ('global2','relative_units') and k.startswith('f3_') ) or (name=='permute' and n==210 and k.startswith('f3_')):
       assert delta<1e-8,(name,k,a,b,d,n);checks['expected_invariance']+=1
     # LB: fix same selected rows, same column-standardized coordinates and W=0.
     sub,stride=m.f3_subsample_cloud(cloud,420)
     standardized=np.stack([m.f3_zscore_1d(sub[:,k]) for k in range(sub.shape[1])],axis=1)
     na,fa=pair_oracle(standardized)
     aa=m.levina_bickel_cloud(standardized,k=10)
     ff=z['f3_lb']
     if aa is not None and ff is not None:
      assert abs(aa-na)<1e-10 and abs(ff-fa)<1e-10,(name,aa,na,ff,fa)
      checks['same_metric_oracles']+=2
     rows.append(dict(d=d,n=n,group=j,variant=name,measurement=z,lb_native_aligned=fin(aa),lb_f3_oracle=fa,lb_native_oracle=na,lb_aligned_difference=abs(na-fa),stride=stride))
 # Temporal versus geometric exclusion on ordered embedding.
 for n in (210,840):
  for j in range(3):
   v=np.empty(n+6);v[0]=0
   for t in range(1,len(v)):v[t]=.96*v[t-1]+rng.normal()
   cloud=np.stack([v[k:k+n] for k in (0,2,4,6)],axis=1)
   for w in (0,2,6,20):
    for name,data in (('ordered',cloud),('permuted_rows',cloud[rng.permutation(n)])):
     g=m.s62_f3_d2_detail(data,theiler=w)
     idx=np.array(g['selected_original_slots'])
     expected=int(np.count_nonzero(np.abs(idx[:,None]-idx[None,:])>w)//2)
     assert expected==g['pairs_eligible_undirected'];checks['theiler_pairs_exact']+=1
     ordered.append(dict(n=n,j=j,w=w,view=name,d2=g['value'],count=expected,two=fin(m.f3_twonn_dimension(data,w)),lb=fin(m.f3_levina_bickel_mle(data,10,w))))
 # Same estimator name, different declared frequency-support/detrend conventions.
 for j in range(6):
  for kind in ('AR','RW'):
   innovations=rng.normal(size=256)
   if kind=='RW': v=np.cumsum(innovations)
   else:
    v=np.empty(256);v[0]=0
    for i in range(1,len(v)):v[i]=.85*v[i-1]+innovations[i]
   for drift in (0.,1.):
    y=v+drift*np.arange(len(v));a=m.spectral_beta_detail(y);b=m.f3_spectral_beta_null(m.f3_zscore_1d(y))
    spectral.append(dict(j=j,kind=kind,drift=drift,native_beta=fin(a['beta']),f3_beta=fin(b['beta']),native_r2=a['r2_loglog'],f3_r2=b['r2'],native_points=a['n_points_fit'],native_regime=a['regime_spectral'],f3_status=b['status']))
    checks['spectral_calls']+=2
 summary={'cases':len(rows),'groups':18,'ordered_cases':len(ordered),'spectral_cases':len(spectral),'counts':dict(checks),'assertions':sum(checks.values()),
          'changes':{f'{a}|{k}':{'comparable':diffs[a,k,'comparable'],'above_005':diffs[a,k,'gt_005'],'max_abs':maxdiff[a,k],'sign4_changes':cross[a,k]} for a,k in maxdiff},
          'same_metric_lb_gap_mean':float(np.mean([r['lb_aligned_difference'] for r in rows])),'same_metric_lb_gap_max':max(r['lb_aligned_difference'] for r in rows),
          'same_metric_lb_gap_gt_005':sum(r['lb_aligned_difference']>.05 for r in rows),
          'spectral_gap_mean':float(np.mean([abs(r['native_beta']-r['f3_beta']) for r in spectral])),
          'spectral_gap_gt_005':sum(abs(r['native_beta']-r['f3_beta'])>.05 for r in spectral),
          'scope':'synthetic metric/support witnesses, no universal physical reference, no method superiority'}
 for name,obj in [('rows',rows),('ordered',ordered),('spectral',spectral),('summary',summary)]:
  (args.out/(name+'.json')).write_text(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False,default=lambda z:z.item() if isinstance(z,np.generic) else (_ for _ in ()).throw(TypeError(type(z))))+'\n')
 print((args.out/'summary.json').read_text())
if __name__=='__main__':main()
