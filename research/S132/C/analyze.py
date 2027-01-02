"""Predeclared comparisons and secondary structural alias counts."""
import argparse,json,collections,itertools
from pathlib import Path
import numpy as np
from run import dump,sha,POLICIES,CONTEXTS,STRESS,STATES,labels,center,ACTIONS
def main():
 p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 E=json.loads(Path(a.evidence).read_text());gs=E['groups'];out={'source_sha':sha(a.evidence),'tables':{},'contrasts':[],'aliases':{}}
 for key,gset in [('HELD',[g for g in gs if g['split']==1])]+[(cx,[g for g in gs if g['context']==cx and g['split']!=0]) for cx in CONTEXTS+STRESS]:
  tab={}
  for P in POLICIES:
   rows=[r for g in gset for w in g['worlds'] for r in w['policies'] if r['policy']==P]
   d={'n':len(rows),'correct':np.sum([r['correct'] for r in rows],axis=0).tolist(),'false':np.sum([r['false'] for r in rows],axis=0).tolist(),'abstained':np.sum([[x is None for x in r['ans']] for r in rows],axis=0).tolist(),'truth_retained':sum(r['truth_retained'] for r in rows)}
   d.update({k:float(np.mean([r[k] for r in rows])) for k in ('acq','planning','total','readings')})
   tab[P]=d
  out['tables'][key]=tab
 held=[g for g in gs if g['split']==1];rg=np.random.default_rng(13287232)
 ids=np.concatenate([rg.choice([i for i,g in enumerate(held) if g['context']==cx],size=(10000,8),replace=True) for cx in CONTEXTS],axis=1)
 for P,Q,j in [('MC8','FIX_DASH',4),('GREEDY','FIX_DASH',4),('MC8_REF','MC8',0),('MC8_MECH','MC8',1)]:
  d=np.array([np.mean([int(next(r for r in w['policies'] if r['policy']==P)['correct'][j])-int(next(r for r in w['policies'] if r['policy']==Q)['correct'][j]) for w in g['worlds']]) for g in held])
  lo,hi=np.quantile(d[ids].mean(axis=1),[.05/8,1-.05/8])
  out['contrasts'].append({'P':P,'Q':Q,'question':j,'delta':float(d.mean()),'CI':list(map(float,(lo,hi))),'gate':bool(lo>0 and all(out['tables']['HELD'][x]['false'][j]==0 for x in (P,Q)))})
 out['calibration']={str(i):{'covered':sum(g['cal_covered'] for g in gs if g['split']==i),'n':sum(g['split']==i for g in gs)} for i in range(3)}
 for actions in [('O',),('D','A','B','Q'),('D','A','B','Q','S'),('S',),('D','S'),('D','S','H'),('D','A','S','H'),ACTIONS]:
  by=collections.defaultdict(list)
  for s in STATES:by[tuple(center(s,a) for a in actions)].append(s)
  d={'distinct_profiles':len(by),'cross_mechanism_pairs':sum(sum(x[0]!=y[0] for x,y in itertools.combinations(rr,2)) for rr in by.values())}
  d['identified_states_per_question']=[sum(len(v) for v in by.values() if len({labels(s)[j] for s in v})==1) for j in range(5)]
  out['aliases']['+'.join(actions)]=d
 # Direct acquisition H vs no H paired on identical D,S observations (fixed_DSH path after D,S).
 desc={}
 for cx in CONTEXTS:
  d=collections.Counter()
  for g in held:
   if g['context']!=cx:continue
   for w in g['worlds']:
    r=next(r for r in w['policies'] if r['policy']=='FIX_DSH');before=r['trace'][1];after=r['trace'][2]
    d['worlds']+=1;d['U_decreased']+=len(after['U'])<len(before['U']);d['K_lost']+=bool(before['K'] and not after['K']);d['L_lost']+=bool(before['L'] and not after['L'])
  desc[cx]=dict(d)
 out['H_secondary']=desc
 dump(a.output,out)
if __name__=='__main__':main()
