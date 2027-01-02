"""Independent rank and joint-vs-marginal geometry check on synthetic S134-B."""
from pathlib import Path
import sys, json,hashlib
import numpy as np
from scipy.linalg import svd
from collections import Counter,defaultdict
b=Path(sys.argv[1]);out=Path(sys.argv[2])
z=np.load(b/'private'/'raw.npz',allow_pickle=False)
m=json.loads((b/'private'/'measurements.json').read_text())
s=json.loads((b/'public'/'measurement_summary.json').read_text())
checks=Counter();stats=defaultdict(Counter)
assert hashlib.sha256((b/'private'/'raw.npz').read_bytes()).hexdigest()==s['raw_sha256']
assert hashlib.sha256((b/'private'/'measurements.json').read_bytes()).hexdigest()==s['measurement_sha256'];checks['sha']+=2
for i,row in enumerate(m):
 assert i==row['record'] and int(z['D'][i])==row['D'];checks['record']+=2
 for n in (48,80,128):
  x=z['observed'][i,:n];d=row['cloud'][str(n)]['unordered']
  # Independent LAPACK driver, no canonical sorting required for singular values.
  # Guard matches declared numerical policy, not an absolute physical error bound.
  sv=svd(x-x.mean(0),compute_uv=False,lapack_driver='gesvd')
  assert np.allclose(sv,d['singular_values'],rtol=1e-12,atol=1e-11);checks['sv']+=10
  bound=np.sqrt(x.size)*row['eps'];guard=64*np.finfo(float).eps*max(x.shape)*sv[0]
  lower=int(np.sum(sv>bound+guard));rank=int(np.sum(sv>guard))
  assert lower==d['rank_lower_declared'] and rank==d['rank_numeric'];checks['ranks']+=2
  assert abs(bound-d['resolution_error_bound'])<1e-12;checks['bound']+=1
  for r in range(1,11):
   assert d['R_status'][str(r)]==('EXCLUDED_BELOW_LOWER_BOUND' if r<lower else 'NOT_EXCLUDED');checks['grid']+=1
  # Constructed rank is known in the synthetic generator; actual lower bound is not a rank upper bound.
  key=f"{row['split']}|{row['context']}|{n}"
  stats[key]['n']+=1;stats[key]['lower_matches_D']+=lower==row['D'];stats[key]['true_below_lower']+=row['D']<lower;stats[key]['rank_matches_D']+=rank==row['D']
  true=z['true'][i,:n];err=np.linalg.norm((x-true)-(x-true).mean(0),ord=2)
  if row['context'] in ('nominal','declared_noise'):
   assert err<=bound+1e-10;checks['bounded_noise']+=1
  assert len(row['views'])==10;checks['roles']+=1
# exact same multisets under common row permutation wherever source declares paired orders.
for g in np.unique(z['group']):
 idx=np.flatnonzero(z['group']==g)
 assert len(idx)==4;checks['groups']+=1
 for high in (0,1):
  a=idx[z['high'][idx]==high];assert len(a)==2
  # raw exact same unordered true geometry, and same marginals across dimension pairs
  for n in (48,80,128):
   x=z['true'][a[0],:n];y=z['true'][a[1],:n]
   xx=x[np.lexsort(x[:,::-1].T)];yy=y[np.lexsort(y[:,::-1].T)]
   assert np.array_equal(xx,yy);checks['common_order_alias']+=1
   for order in (0,1):
    v=idx[z['order'][idx]==order]
    a1=z['true'][v[0],:n];a2=z['true'][v[1],:n]
    assert np.array_equal(np.sort(a1,axis=0),np.sort(a2,axis=0));checks['marginal_alias']+=1
result={'assertions':sum(checks.values()),'checks':dict(checks),'stats':{k:dict(v) for k,v in sorted(stats.items())},'scope':'synthetic lower rank constraints, not certified equality nor physical dimension'}
out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(result['assertions'],result['checks'])
