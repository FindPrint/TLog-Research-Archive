import argparse,json,collections,itertools
from pathlib import Path
import numpy as np
from run import dump,sha,POLICIES,CONTEXTS,STRESS,STATES,labels,center,ACTIONS,SCALE
def main():
 p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 E=json.loads(Path(a.evidence).read_text());gs=E['groups'];out={'source_sha':sha(a.evidence),'tables':{},'contrasts':[],'aliases':{}}
 for label,gset in [('HELD',[g for g in gs if g['split']==2])]+[(cx,[g for g in gs if g['context']==cx and g['split']>=2]) for cx in CONTEXTS+STRESS]:
  tab={}
  for P in POLICIES:
   rr=[(r,w) for g in gset for w in g['worlds'] for r in w['policies'] if r['policy']==P];rows=[r for r,w in rr]
   d={'n':len(rows),'correct':np.sum([r['correct'] for r in rows],axis=0).tolist(),'false':np.sum([r['false'] for r in rows],axis=0).tolist(),'abstained':np.sum([[v is None for v in r['ans']] for r in rows],axis=0).tolist(),'necessary':np.sum([[v is not None for v in r['necessary']] for r in rows],axis=0).tolist(),'truth_retained':sum(r['truth_retained'] for r in rows),'stop':dict(collections.Counter(r['stop'] for r in rows)),'action_counts':dict(collections.Counter(x for r in rows for x in r['path']))}
   d.update({k:float(np.mean([r[k] for r in rows])) for k in ('acq','planning','total','readings')})
   f=[(r,w) for r,w in rr if r['ans'][3] is not None];di=[abs(w['observations']['F']['z']-int(r['ans'][3])*SCALE) for r,w in f]
   d['oracle_future']={'n':len(f),'compatible':sum(v<=w['observations']['F']['delta']+60001 for v,(r,w) in zip(di,f)),'contained':sum(v+w['observations']['F']['delta']<=60001 for v,(r,w) in zip(di,f)),'measurement_mae':float(np.mean(di)/SCALE) if di else None}
   tab[P]=d
  out['tables'][label]=tab
 held=[g for g in gs if g['split']==2];rng=np.random.default_rng(13605122);idx=np.concatenate([rng.choice([i for i,g in enumerate(held) if g['context']==cx],size=(10000,8),replace=True) for cx in CONTEXTS],axis=1)
 for P,Q,j in [('MC8','FIX_IND',5),('GREEDY','FIX_RED',5),('MC8_D','MC8',0),('MC8_M','MC8_OBS',1)]:
  d=np.array([np.mean([int(next(r for r in w['policies'] if r['policy']==P)['correct'][j])-int(next(r for r in w['policies'] if r['policy']==Q)['correct'][j]) for w in g['worlds']]) for g in held])
  lo,hi=np.quantile(d[idx].mean(1),[.05/8,1-.05/8]);out['contrasts'].append({'P':P,'Q':Q,'question':j,'difference':float(d.mean()),'CI':[float(lo),float(hi)],'gate':bool(lo>0 and all(out['tables']['HELD'][z]['false'][j]==0 for z in (P,Q)))})
 out['calibration']={str(i):{'covered':sum(g['cal_covered'] for g in gs if g['split']==i),'n':sum(g['split']==i for g in gs)} for i in range(4)}
 for actions in [('SHORT',),('SHORT','REPEAT'),('SHORT','P'),('SHORT','MID','LONG'),('SHORT','MID','LONG','G_M'),('SHORT','MID_I','LONG_I','N'),('SHORT','LONG','G_M','N'),ACTIONS]:
  by=collections.defaultdict(list)
  for s in STATES:by[tuple(center(s,a) for a in actions)].append(s)
  out['aliases']['+'.join(actions)]={'profiles':len(by),'identified_states_by_question':[sum(len(v) for v in by.values() if len({labels(s)[j] for s in v})==1) for j in range(6)],'cross_mechanism_pairs':sum(sum(x[3]!=y[3] for x,y in itertools.combinations(v,2)) for v in by.values())}
 dump(a.output,out)
if __name__=='__main__':main()
