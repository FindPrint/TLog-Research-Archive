import json
from pathlib import Path
from itertools import permutations, combinations
from fractions import Fraction
import math, hashlib
P=list(permutations(range(6)))
edges=[x for x in combinations(range(6),2) if x!=(0,5)]
pos=[{v:i for i,v in enumerate(p)} for p in P]
num=0
methods=['TARGET_GREEDY','ORDER_GREEDY','FIXED_BRIDGE','FIXED_CHAIN','RANDOM']
for part in ['DEV','CAL','HELD']:
 d=json.loads(Path(part+'.json').read_bytes())
 for r in d['rows']:
  true=pos[r['perm']]
  assert r['target']==int(true[0]<true[5]);num+=1
  if r['family'] in ('hidden_flip','hidden_confounded'):
   assert all(y!=int(true[a]<true[b]) for y,(a,b) in zip(r['obs'],edges)); num+=len(edges)
  for m in methods:
   rec=r[m]
   if not r['qualified']:
    assert rec['status']=='REFUSED_DECLARED' and not rec['queries'];num+=1;continue
   queries=rec['queries']
   assert len(queries)==4 and len(set(tuple(q['edge']) for q in queries))==4;num+=2
   assert all(tuple(q['edge']) in edges and q['observed']==r['obs'][edges.index(tuple(q['edge']))] for q in queries);num+=4
   eta=Fraction(str(r['noise']))
   den=0; numer=0;cnt=0
   ep=eta.numerator;eq=eta.denominator
   for p in pos:
    wt=1
    for q in queries:
     a,b=q['edge'];wt*=eq-ep if (p[a]<p[b])==bool(q['observed']) else ep
    if wt:
     cnt+=1;den+=wt
     if p[0]<p[5]:numer+=wt
   assert den>0;num+=1
   assert math.isclose(rec['p'],float(Fraction(numer,den)),rel_tol=1e-12,abs_tol=1e-12);num+=1
   assert rec['cert']==(eta==0 and numer in (0,den));num+=1
   assert rec['order']==(cnt==1);num+=1
   assert queries[-1]['compatible']==cnt;num+=1
   if rec['cert'] and r['family'] not in ('hidden_flip','hidden_confounded'):
    assert rec['p']==r['target'] or abs(rec['p']-r['target'])<1e-12;num+=1
 for f,vals in d['families'].items():
  for m,s in vals.items():
   rows=[r for r in d['rows'] if r['family']==f and r[m]['p'] is not None]
   assert s['available']==len(rows);num+=1
   assert s['errors']==sum((int(r[m]['p']>=.5)!=r['target']) for r in rows);num+=1
   assert s['wrong_certificates']==sum((int(r[m]['p']>=.5)!=r['target']) and r[m]['cert'] for r in rows);num+=1
# Reversal involution gives all pair observations inverted, exactly same set of snapshots.
for i,p in enumerate(P):
 rev={v:5-j for v,j in pos[i].items()}
 assert all((rev[a]<rev[b])!=(pos[i][a]<pos[i][b]) for a,b in combinations(range(6),2));num+=15
print(json.dumps({'fraction_posterior_checks':num,'reversal_alias_orders':len(P)}))
