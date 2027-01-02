"""Independent R1 result/budget and added-acquisition attrition cross-check."""
import json,hashlib
from collections import Counter,defaultdict
from pathlib import Path
from statistics import mean
P=Path(__file__).resolve().parent.parent.parent/'C/public/R1'
e=json.loads((P/'evidence.json').read_text());s=json.loads((P/'summary.json').read_text())
N=0
def ck(x):
 global N
 assert x
 N+=1
assert hashlib.sha256((P/'evidence.json').read_bytes()).hexdigest()==s['source_sha']
counts=defaultdict(Counter);costs=defaultdict(list);pair_lost=Counter();pair_gained=Counter()
for g in e['groups']:
 if g['split']==0:continue
 for w in g['worlds']:
  d={x['policy']:x for x in w['policies']}
  pair,more=d['FIX_PAIR'],d['FIX_PAIR_G']
  ck(pair['path']==more['path'][:2]);ck(pair['trace'][:2]==more['trace'][:2])
  ck(set(more['trace'][-1]['K'])<=set(pair['trace'][-1]['K']))
  ck(set(more['trace'][-1]['U'])<=set(pair['trace'][-1]['U']))
  if g['split']==1:
   pair_lost[g['context']]+=int(pair['correct'][-1] and not more['correct'][-1])
   pair_gained[g['context']]+=int(more['correct'][-1] and not pair['correct'][-1])
  for name,p in d.items():
   ck(p['acq']+p['planning']==p['total']<=800)
   ck(p['readings']==4*len(p['path'])<=12)
   ck(len(set(p['path']))==len(p['path']))
   last=None
   for t in p['trace']:
    if last is not None:
     for k in 'ULK':ck(set(t[k])<=set(last[k]))
    ck(set(t['K'])<=set(t['L'])<=set(t['U']))
    last=t
   if g['split']==1:
    counts[name]['joint_correct']+=int(p['correct'][-1]);counts[name]['joint_false']+=int(p['false'][-1]);costs[name].append(p['total'])
for name,c in counts.items():
 v=s['tables']['HELD'][name]
 ck(c['joint_correct']==v['correct'][-1]);ck(c['joint_false']==v['false'][-1]);ck(abs(mean(costs[name])-v['total'])<1e-9)
print(json.dumps({'assertions':N,'held_joint_counts':counts,'held_cost':{k:mean(v) for k,v in costs.items()},'additional_G_joint_losses':pair_lost,'additional_G_joint_gains':pair_gained,'scope':'Synthetic conditional certificate; additional measurement narrows U but may reduce K; not real intervention.'},indent=2,sort_keys=True))
