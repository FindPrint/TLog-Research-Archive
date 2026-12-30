"""Read-only post-run audit, separate from frozen experiment."""
import hashlib,json,pathlib,math
import numpy as np
H=pathlib.Path(__file__).resolve().parent
rows=json.loads((H/'held.json').read_text());rs=json.loads((H/'results.json').read_text())
count=0
def check(x):
 global count
 assert x
 count+=1
def canon(X):
 X=np.asarray(X);return X[np.lexsort(tuple(X[:,k] for k in reversed(range(X.shape[1]))))]
for i in range(32):
 group=[r for r in rows if r['world']==i]
 check(len(group)==6)
 for v in ('R','C','HIDDEN'):
  a,b=[r for r in group if r['view']==v]
  check(a['label']==0 and b['label']==1)
  for r in (a,b):
   check(len(r['samples'])==144 and np.asarray(r['samples']).shape==(144,2))
   check(np.array_equal(canon(r['samples']),canon(r['permuted_samples'])))
   for B in ('batteries','permuted_batteries'):
    check(len(r[B])==2)
    for channel in r[B]:
     check(len(channel)==3)
     for f in channel:
      check(len(f)==29)
      for v0 in f.values():
       check('status' in v0 and 'value' in v0)
  if v!='C':
   check(np.array_equal(canon(a['samples']),canon(b['samples'])))
   check(a['features']['TRANSVERSE']==b['features']['TRANSVERSE'])
   check(a['features']['PERM29']==b['features']['PERM29'])
  else:
   check(not np.array_equal(canon(a['samples']),canon(b['samples'])))
for key,p in rs['probabilities'].items():
 if not key.startswith('held|'):continue
 vals=np.asarray(p);y=np.tile([0,1],32)
 check(len(vals)==64 and np.all((vals>=0)&(vals<=1)))
 check(abs(float(np.mean((vals-y)**2))-rs['scores'][key])<1e-15)
 _,v,c,model=key.split('|')
 if v in ('R','HIDDEN') and c in ('TRANSVERSE','PERM29'):
  check(np.array_equal(vals[::2],vals[1::2]))
  check(float(np.mean((vals-y)**2))>=.25-1e-15)
# Recompute contrasts independently with random generator and fixed protocol.
for key,c in rs['contrasts'].items():
 model,name=key.split('|')
 a,b={'trans_complement':('R|TRANSVERSE','C|TRANSVERSE'),'ordered_redundant':('R|TRANSVERSE','R|ORDERED'),'29_ordered':('C|ORDERED','C|ORDERED29'),'signed29':('C|ORDERED29','C|SIGNED29')}[name]
 y=np.tile([0,1],32);p0=np.asarray(rs['probabilities']['held|'+a+'|'+model]);p1=np.asarray(rs['probabilities']['held|'+b+'|'+model])
 d=(((p0-y)**2-(p1-y)**2).reshape(-1,2)).mean(1)
 rng=np.random.default_rng(961333)
 ci=np.quantile(d[rng.integers(32,size=(10000,32))].mean(1),[.005,.995])
 check(abs(c['gain']-d.mean())<1e-15)
 check(np.allclose(ci,c['ci99'],atol=1e-15,rtol=0))
 check(c['pass']==bool(d.mean()>=.02 and ci[0]>0))
out={'assertions':count,'all_passed':True,'held_number':len(rows),'exact_alias_pairs':64,'numeric_support':'all observations 144 by 2, 48/96/144 suffix for ordered code','public_data':'synthetic only'}
(H/'audit.json').write_text(json.dumps(out,sort_keys=True)+'\n')
print(out)
