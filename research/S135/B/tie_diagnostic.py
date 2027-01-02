"""Explain independent-distance discrepancies for quantized native TwoNN only."""
import argparse,collections,json,math
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.distance import cdist
def main():
 p=argparse.ArgumentParser();p.add_argument('raw',type=Path);p.add_argument('oracle',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
 z=np.load(a.raw,allow_pickle=False);orig=json.loads(a.oracle.read_text());rows=[]
 for item in orig['mismatches']:
  i,n,kind,path=item['context'];x=z['quant'][i,:n]
  if path=='native_inverse':x=x/z['gains'][i]
  dd=cdist(x,x);np.fill_diagonal(dd,np.inf);r=np.sort(dd,axis=1)[:,:2]
  tree=cKDTree(x);q,_=tree.query(x,k=3);q=q[:,1:]
  valid=lambda rr:(rr[:,0]>64*np.finfo(float).eps*np.max(np.ptp(x,axis=0)))&(rr[:,1]>rr[:,0])
  u,v=valid(r),valid(q)
  def fit(rr,ok):
   z=np.sort(np.log(rr[ok,1]/rr[ok,0]));N=len(z);n=max(10,int(round(.9*N)));y=-np.log(1-np.arange(1,n+1)/(N+1));return float(z[:n]@y/(z[:n]@z[:n])) if n else None
  assert abs(fit(r,u)-item['oracle'])<1e-12 and abs(fit(q,v)-item['actual'])<1e-12
  eq=None
  if path=='native_raw':
   ints=np.rint(x/.01).astype(np.int64);sq=np.sum((ints[:,None,:]-ints[None,:,:])**2,axis=2);np.fill_diagonal(sq,np.iinfo(np.int64).max);qq=np.sort(sq,axis=1)[:,:2]
   w=(qq[:,0]>0)&(qq[:,1]>qq[:,0])
   eq={'valid_exact_grid':int(w.sum()),'tie_status_difference_cdist':int(sum(u!=w)),'tie_status_difference_kdtree':int(sum(v!=w)),'exact_grid_regression':fit(np.sqrt(qq.astype(float)),w)}
  rows.append({'context':item['context'],'native_cKDTree_valid':int(v.sum()),'oracle_cdist_valid':int(u.sum()),'different_eligible_rows':int(sum(u!=v)),'max_radius_abs_difference':float(np.max(abs(r-q))),'grid':eq})
 out={'cases':rows,'sum_different_eligible_rows':sum(r['different_eligible_rows'] for r in rows),'scope':'post-result diagnostic of exact-grid ties and represented binary distances; no gate change, no alternate engine adoption'}
 a.output.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
