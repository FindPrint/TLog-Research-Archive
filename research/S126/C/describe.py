"""Secondary transparent summaries and incomplete-catalogue alias witness."""
import argparse,json,collections
from pathlib import Path
import numpy as np
from run import STATES,ACTIONS
p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--results',required=True);p.add_argument('--output',required=True);a=p.parse_args()
j=json.loads(Path(a.evidence).read_text());r=json.loads(Path(a.results).read_text());groups=j['groups']
# Worst-box overlap count by context, independent of realized noise.
overlap={};alias={}
for g in groups:
 if g['split']!='HELD':continue
 cx=g['context'];d=overlap.setdefault(cx,collections.defaultdict(collections.Counter))
 for action,o in g['evidence'].items():
  ideal=np.asarray(o['ideal']);p0=ideal[[s[int(action.startswith('Y'))] for s in STATES]]
  eps=o['eps'];possible=[]
  for mask in range(1,1<<9):
   ii=[i for i in range(9) if mask>>i&1]
   if np.all(np.max(p0[ii]-eps,axis=0)<=np.min(p0[ii]+eps,axis=0)+1e-12):possible.append(len(ii))
  d[action][str(max(possible))]+=1
 # posthoc deterministic witness: restrict observed ambiguous PAIR catalogue to no-delay states.
 # This is explicitly not a pre-gelled policy result.
 c=alias.setdefault(cx,collections.Counter())
 for state,res in [(z['state'],z) for z in g['policies'] if z['policy']=='FIX_PAIR']:
  rem=[s for s in res['remaining'] if 2 not in STATES[s]]
  c['worlds']+=1;c['true_remaining']+=int(state in rem);c['false_unique']+=int(len(rem)==1 and rem[0]!=state);c['empty']+=int(not rem)
models={m:{t:r['models'][m][t]['HELD'] for t in ('LR','ET')} for m in ('DIRECT','OBS29','RESP29','DIRECT+29','DIRECT+SIGN',*sorted(set(r['chosen_CAL'].values())))}
out={'policy_results':r['policies'],'gates':r['gates'],'cal_selection':r['chosen_CAL'],'model_results':models,
     'worst_box_overlap_counts':overlap,'post_hoc_incomplete_pair_alias':alias,
     'scope':'descriptive compact summary; posthoc alias witness explicitly separate from predeclared results'}
Path(a.output).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
