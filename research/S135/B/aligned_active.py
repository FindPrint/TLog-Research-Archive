"""Additional direct support-aligned witness (no primary gate changes).
Both primitives receive exactly the same active-column standardized matrix,
same points/k/ambient support/Theiler0, F3 restandardization remains internal.
"""
import argparse,hashlib,json,importlib.util,sys,collections,math
from pathlib import Path
import numpy as np
from scipy.spatial.distance import cdist
from oracle import std,native_oracle,f3_oracle,nz
from measure import clean,dump
def main():
 p=argparse.ArgumentParser();p.add_argument('core',type=Path);p.add_argument('raw',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
 spec=importlib.util.spec_from_file_location('s135_aligned',str(a.core));c=importlib.util.module_from_spec(spec);sys.modules[spec.name]=c;spec.loader.exec_module(c)
 raw=np.load(a.raw,allow_pickle=False);rows=[];checks=0;summary=collections.defaultdict(list);max_metric=0
 def ck(v):
  nonlocal checks
  assert v;checks+=1
 for i in range(len(raw['group'])):
  for kind in ('clean','gain','noise','filtered_noise'):
   x=raw['noise' if kind=='filtered_noise' else kind][i]
   if kind=='filtered_noise':x=x[:,np.ptp(x,axis=0)>2*raw['delta'][i]]
   # This exact standardized matrix is handed to BOTH engine primitives.
   z=std(x);m=z.shape[1];n=len(z);r=c.f3_pairwise_distances_with_theiler(z,0,max_points=n);dist=cdist(z,z);np.fill_diagonal(dist,np.inf)
   ok=np.isfinite(dist);err=float(np.max(abs(r[ok]-dist[ok])));max_metric=max(max_metric,err);ck(err<1e-12)
   native={'TwoNN':c.two_nn_points_detail(z)['value'],'LevinaBickel':c.levina_bickel_cloud_detail(z,k=10)['value']}
   f3={'TwoNN':clean(c.f3_twonn_dimension(z,0,max_points=n)),'LevinaBickel':c.s47_f3_levina_bickel_detail(z,10,0,max_points=n)['value']}
   ao=native_oracle(z);bo=f3_oracle(z)
   for meth,vals,expected in [('native',native,ao),('F3',f3,bo)]:
    for f,v in vals.items():
     ev=expected[f];ck((v is None and ev is None) or (v is not None and ev is not None and abs(v-ev)<1e-8*max(1,abs(ev))))
   for f in native:
    if native[f] is not None and f3[f] is not None:summary[str(raw['split'][i]),kind,f].append(abs(native[f]-f3[f]))
   rows.append({'group':i,'split':str(raw['split'][i]),'D':int(raw['D'][i]),'kind':kind,'points':n,'active_m':m,'k_LB':10,'theiler':0,'max_distance_difference':err,'native':native,'F3':f3})
 out={'assertions':checks,'max_distance_difference':max_metric,'rows':rows,'mean_absolute_functional_difference':{'|'.join(k):float(np.mean(v)) for k,v in summary.items()},'scope':'identical input matrix, F3 internal restandardization numerically coincident, distinct historical functionals'}
 dump(a.output,out)
if __name__=='__main__':main()
