"""Exploratory after HELD; no gate changed."""
import json,numpy as np
from pathlib import Path
P=Path(__file__).parent
w=json.loads((P/'HELD.json').read_text());p=json.loads((P/'PRED.json').read_text())['nominal'];lookup={(r['g'],r['y'],r['method']):r for r in p}
rows=[]
for a in w:
 x=np.array(a['prefix']);op='A' if np.corrcoef(x[1:],x[:-1])[0,1]>.45 else 'B'
 if not a['support'][op]:op='B' if op=='A' else 'A'
 if not a['support'][op]:op='R'
 for y in range(3):rows.append(lookup[a['g'],y,'FIX_'+op])
loss=float(np.mean([np.mean((np.array(r['p'])-np.eye(3)[r['y']])**2) for r in rows]))
oracle=[r for r in p if r['method']=='ORACLE' and r['y']==1]
by={r['g']:r['op'] for r in rows if r['y']==1}
print(json.dumps({'posthoc':True,'reason':'Alternative simple fallback to other valid complementary operator instead of red when desired one unavailable; not in frozen gates','brier':loss,'same_operator_as_oracle':sum(by[r['g']]==r['op'] for r in oracle)},sort_keys=True))
