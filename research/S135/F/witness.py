import sys, json, hashlib, importlib.util
from pathlib import Path
import numpy as np
P=Path(sys.argv[1]); assert hashlib.sha256(P.read_bytes()).hexdigest()=='37e1e3f994c8669755e35a45e5e4403d613b62eff2f39d0cc3f791f1be388e75'
spec=importlib.util.spec_from_file_location('tlog135f',P);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
NAMES=['TwoNN','LevinaBickel']; seed=135010; rows=[]; checks=0
def call(X):return m.s80_f3_cloud_detail(X,order='unordered',max_points=420,seed=135,k=10,theiler=0)
def ids(X):
    ix=np.lexsort(X[:,::-1].T)
    if len(X)>420:ix=ix[np.sort(np.random.Generator(np.random.PCG64(135)).choice(len(X),size=420,replace=False))]
    return ix
def pred_hash(X,I):return hashlib.sha256(np.ascontiguousarray(X[I],dtype='<f8').tobytes(order='C')).hexdigest()
def val(out):return {n:out[n]['value'] for n in NAMES}
for d in (2,4,6,8,10):
 for n in (192,512,1024):
  for rep in range(3):
   rng=np.random.default_rng(seed);X=rng.normal(size=(n,d))*np.exp2(np.arange(d)/3);Y=X[:,::-1].copy();Y[:,-1]*=-1
   I,J=ids(X),ids(Y);A,B=call(X),call(Y);Sh=call(X[rng.permutation(n)]);C,D=call(X[I]),call(Y[I]);
   assert A['selected_multiset_sha256']==pred_hash(X,I);assert B['selected_multiset_sha256']==pred_hash(Y,J);checks+=2
   assert A==Sh;checks+=1
   va,vb,vc,vd=map(val,(A,B,C,D))
   for name in NAMES:
    assert (vc[name] is None)==(vd[name] is None);checks+=1
    if vc[name] is not None:
     assert abs(vc[name]-vd[name])<=1e-9,(seed,name,vc,vd);checks+=1
   rows.append({'D':d,'n':n,'seed':seed,'selected_jaccard':len(set(I)&set(J))/len(set(I)|set(J)),'original':va,'transformed':vb,'matched_original':vc,'matched_transformed':vd})
   seed+=1
stats={}
for n in (192,512,1024):
 rr=[r for r in rows if r['n']==n]; q={'worlds':len(rr),'jaccard_min':min(r['selected_jaccard'] for r in rr),'jaccard_mean':float(np.mean([r['selected_jaccard'] for r in rr]))}
 for name in NAMES:
  pairs=[(r['original'][name],r['transformed'][name]) for r in rr if r['original'][name] is not None and r['transformed'][name] is not None];ms=[abs(r['matched_original'][name]-r['matched_transformed'][name]) for r in rr if r['matched_original'][name] is not None and r['matched_transformed'][name] is not None]
  q[name]={'pairs':len(pairs),'max_difference':max([abs(a-b) for a,b in pairs],default=None),'gt_005':sum(abs(a-b)>.05 for a,b in pairs),'crossings_R1_R10':{str(R):sum((a-R)*(b-R)<0 for a,b in pairs) for R in range(1,11)},'matched_max_difference':max(ms,default=None)}
 stats[str(n)]=q
out={'checks':checks,'design':'S135-F','summary':stats,'rows':rows};Path(sys.argv[2]).write_text(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n');print(json.dumps({'checks':checks,'summary':stats},indent=2))
