"""Post-hoc diagnostic only: native TwoNN disagreements on quantized points."""
import sys,json,math
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.distance import cdist
src=np.load(sys.argv[1],allow_pickle=False);r=json.loads(Path(sys.argv[2]).read_text());out=Path(sys.argv[3]);records=[];checks=0
def ck(v):
 global checks
 assert v;checks+=1
def fn(r,rad):
 ok=np.isfinite(r).all(1)&(r[:,0]>rad)&(r[:,1]>r[:,0])
 x=np.sort(np.log(r[ok,1]/r[ok,0]));n=len(x);k=max(10,int(round(.9*n)));x=x[:k];q=-np.log1p(-np.arange(1,k+1)/(n+1))
 return float(x@q/(x@x)),ok
for z in r['mismatches']:
 i,n,kind,path=z['context'];x=src[kind][i,:n]
 if path=='native_inverse':x=x/src['gains'][i]
 d=cdist(x,x);np.fill_diagonal(d,np.inf);a=np.sort(d,axis=1)[:,:2]
 b=cKDTree(x).query(x,k=3)[0][:,1:]
 rad=64*np.finfo(float).eps*np.max(np.ptp(x,axis=0))
 va,aa=fn(a,rad);vb,bb=fn(b,rad)
 ck(abs(va-z['oracle'])<1e-12);ck(abs(vb-z['actual'])<1e-12)
 # cdist vs cKDTree may round equal mathematical distances differently.
 # This audit checks equality classification on represented binary64 radii.
 disagree=aa^bb
 ck(np.any(disagree))
 records.append({'context':z['context'],'valid_cdist':int(aa.sum()),'valid_tree':int(bb.sum()),
  'eligibility_disagreement':int(disagree.sum()),'max_radius_absolute_difference':float(np.max(abs(a-b))),
  'max_relative_gap_on_disagreement':float(max(np.max(abs(a[disagree,1]-a[disagree,0])/np.maximum(a[disagree,1],1e-300)),np.max(abs(b[disagree,1]-b[disagree,0])/np.maximum(b[disagree,1],1e-300)))),
  'score_cdist':va,'score_tree':vb})
out.write_text(json.dumps({'assertions':checks,'cases':len(records),'rows':records,'scope':'post-hoc, exact cKDTree path reproduces implementation but is not independent algorithmic validation; rounded near-equal distance eligibility differs, no suggested automatic tolerance'},sort_keys=True,indent=2,allow_nan=False)+'\n')
print(checks)
