import argparse,ast,importlib.util,sys,json,hashlib,tempfile,pathlib,subprocess,os
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--old',required=True);p.add_argument('--new',required=True);p.add_argument('--out',required=True);args=p.parse_args()
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def load(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
old,new=load(args.old,'prior_s80'),load(args.new,'cand_s80')
assert sha(args.old)=='e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc'
assert sha(args.new)=='0165f55e785885c918767c5fb1de9d397d46f2832e40a0f13d13eb947437b636'
for k in ('THEORY_V24','THEORY_ORIGINAL'):assert getattr(old,k)==getattr(new,k)
def same(a,b):
 if isinstance(a,dict):return a.keys()==b.keys() and all(same(a[k],b[k]) for k in a)
 if isinstance(a,(tuple,list)):return len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
 if isinstance(a,np.ndarray):return np.array_equal(a,b,equal_nan=True)
 if isinstance(a,float) and isinstance(b,float) and np.isnan(a) and np.isnan(b):return True
 return a==b
rng=np.random.default_rng(702811); historical=0; permtests=0
for n in (419,420,421,422,768):
 for d in (2,4,8):
  x=rng.normal(size=(n,d))
  for t in (0,2,8):
   assert same(old.f3_twonn_dimension(x,t),new.f3_twonn_dimension(x,t))
   assert same(old.s47_f3_levina_bickel_detail(x,theiler=t),new.s47_f3_levina_bickel_detail(x,theiler=t))
   historical+=2
  first=new.s80_f3_cloud_detail(x,order='unordered',seed=772,max_points=420)
  for y in (x[::-1],x[rng.permutation(n)]):
   r=new.s80_f3_cloud_detail(y,order='unordered',seed=772,max_points=420)
   assert same(first,r), (n,d)
   permtests+=1
  # expected selection in canonical multiset (independently from numpy lexsort)
  canon=np.asarray(sorted(map(tuple,x)),dtype='<f8');q=np.sort(np.random.Generator(np.random.PCG64(772)).choice(n,size=min(n,420),replace=False)) if n>420 else np.arange(n)
  digest=hashlib.sha256(canon[q].tobytes()).hexdigest()
  assert digest==first['selected_multiset_sha256'],list(first)
  assert first['n_effective'] is None and first['physical_size'] is None
for x in [np.array([[2**53],[2**53+1]],np.int64),np.array([[np.longdouble(1)+np.finfo(np.longdouble).eps],[1]],np.longdouble)]:
 try:r=new.s80_f3_cloud_detail(np.repeat(x,8,axis=0),order='unordered')
 except (ValueError,TypeError):pass
 else:raise AssertionError(r)
with tempfile.TemporaryDirectory() as td:
 t=pathlib.Path(td);x=rng.normal(size=(768,3));src=t/'x.npy';np.save(src,x)
 cmd=[sys.executable,str(pathlib.Path(args.new).resolve()),'--s80-f3-cloud','--input',str(src),'--columns','x1,x2,x3','--order','unordered']
 proc=subprocess.run(cmd,capture_output=True,text=True,check=True)
 def bad(x):raise ValueError(x)
 answer=json.loads(proc.stdout,parse_constant=bad)
 assert answer['n_effective'] is None 
 before=sha(src)
 proc=subprocess.run(cmd+['--output',str(src)],capture_output=True,text=True)
 assert proc.returncode!=0 and sha(src)==before
 os.link(src,t/'alias'); proc=subprocess.run(cmd+['--output',str(t/'alias')],capture_output=True,text=True)
 assert proc.returncode!=0 and sha(src)==before
out={'historical_direct_equalities':historical,'permutation_exact':permtests,'canonical_digests_exact':15,'two_theories_exact':True,'direct_lossy_refused':2,'CLI_strict_JSON':True,'CLI_input_alias_preserved':True,'parent_sha':sha(args.old),'candidate_sha':sha(args.new),'note':'External independent software checks only; selection differs from A.'}
pathlib.Path(args.out).write_text(json.dumps(out,indent=2)+'\n');print(out)
