import argparse,json,collections,itertools
from pathlib import Path
import numpy as np
from run import dump,sha,POLICIES,CONTEXTS,STRESS,STATES,labels,central,ACTIONS,SCALE
def main():
 p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 E=json.loads(Path(a.evidence).read_text());gs=E['groups'];out={'source_sha':sha(a.evidence),'tables':{},'contrasts':[],'aliases':{},'coverage':{}}
 for key,gset in [('HELD',[g for g in gs if g['split']==2])]+[(cx,[g for g in gs if g['context']==cx and g['split']>=2]) for cx in CONTEXTS+STRESS]:
  tab={}
  for P in POLICIES:
   rr=[r for g in gset for w in g['worlds'] for r in w['policies'] if r['policy']==P]
   d={'n':len(rr),'correct':np.sum([r['correct'] for r in rr],axis=0).tolist(),'false':np.sum([r['false'] for r in rr],axis=0).tolist(),'abstained':np.sum([[v is None for v in r['ans']] for r in rr],axis=0).tolist(),'truth_retained':sum(r['truth_retained'] for r in rr),'stop':dict(collections.Counter(r['stop'] for r in rr))}
   d.update({k:float(np.mean([r[k] for r in rr])) for k in ('acq','planning','total','readings')});tab[P]=d
  out['tables'][key]=tab
 held=[g for g in gs if g['split']==2];rng=np.random.default_rng(13297382)
 idx=np.concatenate([rng.choice([i for i,g in enumerate(held) if g['context']==cx],size=(10000,8),replace=True) for cx in CONTEXTS],axis=1)
 for P,Q,j in [('FIX_CAL','FIX_RED',4),('MC8','FIX_CAL',4),('MC8_FORM','MC8',1)]:
  d=np.array([np.mean([int(next(r for r in w['policies'] if r['policy']==P)['correct'][j])-int(next(r for r in w['policies'] if r['policy']==Q)['correct'][j]) for w in g['worlds']]) for g in held])
  lo,hi=np.quantile(d[idx].mean(axis=1),[.05/6,1-.05/6])
  out['contrasts'].append({'P':P,'Q':Q,'question':j,'difference':float(d.mean()),'CI':[float(lo),float(hi)],'gate':bool(lo>0 and all(out['tables']['HELD'][z]['false'][j]==0 for z in (P,Q)))})
 out['calibration']={str(i):{'covered':sum(g['cal_covered'] for g in gs if g['split']==i),'n':sum(g['split']==i for g in gs)} for i in range(4)}
 for A in [('R1',),('R0','R1','R2'),('R1','L1','C1'),('R1','L1','G'),('R1','L1','I1'),ACTIONS]:
  groups=collections.defaultdict(list)
  for i,s in enumerate(STATES):groups[tuple(central(i,x) for x in A)].append(s)
  out['aliases']['+'.join(A)]={'distinct_profiles':len(groups),'identified_states_by_question':[sum(len(v) for v in groups.values() if len({labels(s)[j] for s in v})==1) for j in range(5)]}
 for cx in CONTEXTS+STRESS:
  z=collections.Counter()
  for g in gs:
   if g['split']<2 or g['context']!=cx:continue
   z['groups']+=1;all_local=True
   for w in g['worlds']:
    for x,v in w['observations'].items():
     z['measurements']+=1
     good=abs(v['z']-(v['nominal']+v['eta'])*SCALE)<=v['delta']
     z['local_instrument_covered']+=good;all_local&=good
   z['all_covered_group']+=all_local
  out['coverage'][cx]=dict(z)
 dump(a.output,out)
if __name__=='__main__':main()
