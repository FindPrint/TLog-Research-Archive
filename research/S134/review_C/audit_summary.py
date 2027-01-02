"""Independent ledger aggregate and simultaneous-null audit; no author imports."""
import sys,json,hashlib
from pathlib import Path
from collections import Counter,defaultdict
from statistics import mean
import numpy as np
p=Path(sys.argv[1]);summary=Path(sys.argv[2]);out=Path(sys.argv[3])
E=json.loads(p.read_text());S=json.loads(summary.read_text());checks=Counter()
assert hashlib.sha256(p.read_bytes()).hexdigest()==S['source_sha'];checks['source_sha']+=1
# Read actual simulated traces, confirm inclusion and budget. No hidden truth assumption for stress.
for g in E['groups']:
 for w in g['worlds']:
  for r in w['policies']:
   assert r['total']==r['acq']+r['planning'] and r['total']<=1100 and r['readings']<=16;checks['budget']+=3
   assert not any(a and b for a,b in zip(r['correct'],r['false']));checks['exclusive']+=8
   for t in r['trace']:
    assert set(t['K'])<=set(t['L'])<=set(t['U']);checks['nested']+=2
   if g['split']==2:
    assert r['truth_retained'] and not any(r['false']);checks['held_no_false']+=1
def getgroups(cx):
 return [g for g in E['groups'] if g['split']==2] if cx=='HELD' else [g for g in E['groups'] if g['split']>=2 and g['context']==cx]
for cx,tab in S['tables'].items():
 gs=getgroups(cx)
 for name,record in tab.items():
  rr=[r for g in gs for w in g['worlds'] for r in w['policies'] if r['policy']==name]
  assert len(rr)==record['n'];checks['count']+=1
  for key in ('correct','false'):
   assert [sum(column) for column in zip(*[r[key] for r in rr])]==record[key];checks['table']+=len(record[key])
  for vk,ak in [('necessary','necessary'),('abstained','ans')]:
   vals=[sum(column) for column in zip(*[[(v is None if vk=='abstained' else v is not None) for v in r[ak]] for r in rr])]
   assert vals==record[vk];checks['table']+=len(vals)
  assert Counter(r['stop'] for r in rr)==record['stop'];checks['stop']+=1
  for key in ('total','planning','acq','readings'):
   assert abs(mean([r[key] for r in rr])-record[key])<1e-10;checks['mean']+=1
  assert sum('H' in r['path'] for r in rr)==record['H_acquired'];checks['H']+=1
 for k,rec in S['null'][cx].items():
  t=rec['threshold'];n=0;z=0
  for g in gs:
   v=np.abs(g['null_z'])
   assert abs(float(np.max(v))-g['null_max'])<1e-14;checks['null_max']+=1
   m=int(np.count_nonzero(v>t));n+=m>0;z+=m
  assert (len(gs),n,z)==(rec['n'],rec['false_family_groups'],rec['false_points']);checks['null_counts']+=3
# Paired contrasts, group bootstrap independently generated at frozen seed.
held=getgroups('HELD');rng=np.random.default_rng(13403822)
# Source protocol context order nominal,wide,outer,missing, verified from first sequence
contexts=list(dict.fromkeys(g['context'] for g in held))
idx=np.concatenate([rng.choice([i for i,g in enumerate(held) if g['context']==cx],size=(10000,8),replace=True) for cx in contexts],axis=1)
for r in S['contrasts']:
 a,b,j=r['P'],r['Q'],r['question'];vals=[]
 for g in held:
  score=[]
  for w in g['worlds']:
   q={p['policy']:p for p in w['policies']}
   score.append(int(q[a]['correct'][j])-int(q[b]['correct'][j]))
  vals.append(mean(score))
 vals=np.array(vals)
 lim=np.quantile(vals[idx].mean(axis=1),[.05/8,1-.05/8])
 assert abs(vals.mean()-r['difference'])<1e-14 and np.allclose(lim,r['CI'],atol=1e-14,rtol=0)
 assert r['gate']==bool(lim[0]>0 and S['tables']['HELD'][a]['false'][j]==0 and S['tables']['HELD'][b]['false'][j]==0);checks['gates']+=3
cal=[g['null_max'] for g in E['groups'] if g['split']==1]
assert len(cal)==24 and sorted(cal)[23]==E['null_calibration']['width'];checks['CAL']+=1
result={'assertions':sum(checks.values()),'checks':dict(checks),'scope':'conditional ledger and null family; not physics'}
out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(result)
