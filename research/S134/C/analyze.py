import argparse,json,collections,itertools
from pathlib import Path
import numpy as np
from run import dump,sha,POLICIES,CONTEXTS,STRESS,STATES,labels,center,ACTIONS
def main():
 p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 E=json.loads(Path(a.evidence).read_text());gs=E['groups'];out={'source_sha':sha(a.evidence),'tables':{},'contrasts':[],'aliases':{},'null':{}}
 for key,gset in [('HELD',[g for g in gs if g['split']==2])]+[(cx,[g for g in gs if g['context']==cx and g['split']>=2]) for cx in CONTEXTS+STRESS]:
  tab={}
  for P in POLICIES:
   rr=[r for g in gset for w in g['worlds'] for r in w['policies'] if r['policy']==P]
   d={'n':len(rr),'correct':np.sum([r['correct'] for r in rr],axis=0).tolist(),'false':np.sum([r['false'] for r in rr],axis=0).tolist(),'abstained':np.sum([[v is None for v in r['ans']] for r in rr],axis=0).tolist(),'necessary':np.sum([[v is not None for v in r['necessary']] for r in rr],axis=0).tolist(),'truth_retained':sum(r['truth_retained'] for r in rr),'stop':dict(collections.Counter(r['stop'] for r in rr)),'unsupported_R_product_worlds':sum(r['unsupported_R_products']>0 for r in rr),'unsupported_R_products':sum(r['unsupported_R_products'] for r in rr),'H_acquired':sum('H'in r['path'] for r in rr)}
   d.update({k:float(np.mean([r[k] for r in rr])) for k in ('acq','planning','total','readings')});tab[P]=d
  out['tables'][key]=tab
  out['null'][key]={k:{'false_family_groups':sum(g['null_max']>v for g in gset),'n':len(gset),'threshold':v,'false_points':sum(int(np.count_nonzero(np.abs(g['null_z'])>v)) for g in gset)} for k,v in [('pointwise',E['null_calibration']['pointwise']),('bonferroni',E['null_calibration']['bonferroni']),('maxT_CAL',E['null_calibration']['width'])]}
 held=[g for g in gs if g['split']==2];rng=np.random.default_rng(13403822);idx=np.concatenate([rng.choice([i for i,g in enumerate(held) if g['context']==cx],size=(10000,8),replace=True) for cx in CONTEXTS],axis=1)
 for P,Q,j in [('MC8','FIX_CAUSAL',7),('GREEDY','FIX_CAUSAL',7),('MC8_REF','MC8',3),('MC8_CAUSAL','MC8_NONCAUSAL',5)]:
  d=np.array([np.mean([int(next(r for r in w['policies'] if r['policy']==P)['correct'][j])-int(next(r for r in w['policies'] if r['policy']==Q)['correct'][j]) for w in g['worlds']]) for g in held])
  lo,hi=np.quantile(d[idx].mean(axis=1),[.05/8,1-.05/8]);out['contrasts'].append({'P':P,'Q':Q,'question':j,'difference':float(d.mean()),'CI':[float(lo),float(hi)],'gate':bool(lo>0 and all(out['tables']['HELD'][z]['false'][j]==0 for z in (P,Q)))})
 for A in [('Q0','Q1','Q2'),('X','Q0','Q1','Q2'),('A','B'),('X','A','B','G'),('X','A','G','H'),('X','A','B','G','H'),ACTIONS]:
  groups=collections.defaultdict(list)
  for s in STATES:groups[tuple(center(s,x) for x in A)].append(s)
  out['aliases']['+'.join(A)]={'distinct_profiles':len(groups),'identified_states_by_question':[sum(len(v) for v in groups.values() if len({labels(s)[j] for s in v})==1) for j in range(8)],'cross_mechanism_pairs':sum(sum(x[2]!=y[2] for x,y in itertools.combinations(v,2)) for v in groups.values())}
 rv={labels(s)[3] for s in STATES};margins=[sorted({labels(s)[j] for s in STATES}) for j in range(3)]
 out['full_R_dependency']={'marginal_values':margins,'valid_vectors':sorted(rv),'cartesian_count':mathprod(map(len,margins)),'unsupported':mathprod(map(len,margins))-len(rv)}
 dump(a.output,out)
def mathprod(v):
 x=1
 for z in v:x*=z
 return x
if __name__=='__main__':main()
