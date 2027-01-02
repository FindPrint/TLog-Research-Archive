"""Independent reconstruction of S135-F selection and local estimator functionals."""
import sys,json,hashlib,math,zipfile
from pathlib import Path
import numpy as np
from scipy.spatial.distance import cdist
from collections import Counter
p=Path(sys.argv[1]);src=Path(sys.argv[2]);dst=Path(sys.argv[3])
assert hashlib.sha256(src.read_bytes()).hexdigest()=='37e1e3f994c8669755e35a45e5e4403d613b62eff2f39d0cc3f791f1be388e75'
data=json.loads((p/'results.json').read_text()); C=Counter()
def ck(name,x):
 assert x,name
 C[name]+=1
def sel(x):
 # Independent Python lexicographic tuple ordering; stable distinct sampled IDs.
 ix=np.array(sorted(range(len(x)),key=lambda j:tuple(x[j])),dtype=int)
 if len(ix)>420:
  # Same declared PCG64 sampler, not an independent random sample.
  rank=np.random.Generator(np.random.PCG64(135)).choice(len(ix),420,replace=False)
  ix=ix[sorted(rank)]
 return ix
def estimates(x):
 x=x[np.array(sorted(range(len(x)),key=lambda j:tuple(x[j])))]
 z=(x-x.mean(0))/x.std(0)
 D=cdist(z,z);np.fill_diagonal(D,np.inf)
 r=np.sort(D,axis=1)
 # Independent Euclidean pair matrix and ordinary standardization. All
 # synthetic coordinates here are finite, nonconstant, non-tied.
 r1,r2=r[:,0],r[:,1]
 v=np.log(r2)-np.log(r1)
 ck('ratio_positive',np.all(v>0))
 v=np.sort(v); rank=(np.arange(len(v))+.5)/len(v);keep=(rank>=.1)&(rank<=.9)
 tv=np.dot(v[keep],-np.log1p(-rank[keep]))/np.dot(v[keep],v[keep])
 s=np.sum(np.log(r[:,9,None])-np.log(r[:,:9]),axis=1)
 ck('lb_positive',np.all(s>64*np.finfo(float).eps*10))
 lv=9/s.mean()
 return {'TwoNN':float(tv),'LevinaBickel':float(lv)},D
stats={};errs=[];jrows=[]
for i,r in enumerate(data['rows']):
 d,n,seed=r['D'],r['n'],r['seed']
 ck('grid',d==(2,4,6,8,10)[i//9] and n==(192,512,1024)[(i//3)%3] and seed==135010+i)
 rng=np.random.default_rng(seed);x=rng.normal(size=(n,d))*np.exp2(np.arange(d)/3)
 y=x[:,::-1].copy();y[:,-1]*=-1
 ix,jx=sel(x),sel(y)
 a,b=set(ix),set(jx);j=len(a&b)/len(a|b)
 ck('sample_jaccard_exact',j==r['selected_jaccard'])
 ck('budget',len(a)==len(b)==min(n,420))
 ck('canonical_points_unique',len(set(map(tuple,x)))==n and len(set(map(tuple,y)))==n)
 # Permuting rows and mapping IDs back reproduces selected identities exactly.
 perm=rng.permutation(n); shuffled=perm[sel(x[perm])]
 ck('row_permutation_ids',np.array_equal(ix,shuffled))
 # Match by original row ID, canonical reorder only for functional calc.
 va,da=estimates(x[ix]);vb,db=estimates(y[jx]);vc,dc=estimates(y[ix])
 # Fixed indexing separate cdist matrix; direct check signed axis transform.
 xz=(x[ix]-x[ix].mean(0))/x[ix].std(0); yz=(y[ix]-y[ix].mean(0))/y[ix].std(0)
 err=float(np.max(np.abs(cdist(xz,xz)-cdist(yz,yz))))
 ck('fixed_id_distance_matrix',err<1e-12)
 vals={'original':va,'transformed':vb,'matched_original':va,'matched_transformed':vc}
 for tag,val in vals.items():
  for name,v in val.items():
   e=abs(v-r[tag][name]);errs.append(e);ck('independent_estimator_approx',e<1e-9)
 for name in va:
  ck('fixed_id_estimator',abs(va[name]-vc[name])<1e-9)
  ck('matched_original_exact',r['matched_original'][name]==r['original'][name])
 jrows.append({'D':d,'n':n,'seed':seed,'jaccard':j,'id_overlap':len(a&b),'distance_max_error':err,'original':va,'transformed':vb,'fixed':vc})
for n in (192,512,1024):
 rows=[r for r in jrows if r['n']==n]
 ar=[r for r in data['rows'] if r['n']==n]
 s={'worlds':len(rows),'jaccard_min':min(r['jaccard'] for r in rows),'jaccard_mean':float(np.mean([r['jaccard'] for r in rows]))}
 for k in ('worlds','jaccard_min','jaccard_mean'):ck('summary_jaccard',s[k]==data['summary'][str(n)][k])
 for name in ('TwoNN','LevinaBickel'):
  pairs=[(r['original'][name],r['transformed'][name]) for r in ar]
  dif=[abs(a-b) for a,b in pairs];mt=[abs(r['matched_original'][name]-r['matched_transformed'][name]) for r in ar]
  s[name]={'pairs':len(pairs),'max_difference':max(dif),'gt_005':sum(v>.05 for v in dif),'crossings_R1_R10':{str(R):sum((a-R)*(b-R)<0 for a,b in pairs) for R in range(1,11)},'matched_max_difference':max(mt)}
  for k,v in s[name].items():ck('summary_estimate',v==data['summary'][str(n)][name][k])
 stats[str(n)]=s
ck('source_replay_bytes',(p/'results.json').read_bytes()==(p/'replay.json').read_bytes())
for line in (p/'SHA256SUMS.txt').read_text().splitlines():
 h,f=line.split(maxsplit=1);ck('manifest',hashlib.sha256((p/f).read_bytes()).hexdigest()==h)
out={'assertions':sum(C.values()),'counts':dict(C),'summary':stats,'max_estimator_absolute_error_vs_export':max(errs),
     'max_fixed_id_pair_distance_error':max(r['distance_max_error'] for r in jrows),'rows':jrows,
     'scope':'synthetic declared cap (no inference of physical dimension or metric verification); independent lex ordering and cdist math, same declared RNG and exact source hashes'}
dst.write_text(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n')
print(out['assertions'],out['max_estimator_absolute_error_vs_export'],out['max_fixed_id_pair_distance_error'])
