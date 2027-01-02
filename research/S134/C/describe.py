"""Secondary diagnostics on fixed HELD only; no optimization or new reserve."""
import argparse,json,collections
from pathlib import Path
import numpy as np
from run import dump,sha,CONTEXTS
def main():
 p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 E=json.loads(Path(a.evidence).read_text());held=[g for g in E['groups'] if g['split']==2];rng=np.random.default_rng(13403823);idx=np.concatenate([rng.choice([i for i,g in enumerate(held) if g['context']==cx],size=(10000,8),replace=True) for cx in CONTEXTS],axis=1)
 out={'source_sha':sha(a.evidence),'scope':'descriptive same held groups, unadjusted CI95','comparisons':[],'paths':{}}
 for P,Q,j in [('MC8','GREEDY',7),('MC8','MC4',7),('MC8_REF','FIX_AXB',3),('MC8_CAUSAL','FIX_CAUSAL',5)]:
  d=np.array([np.mean([int(next(r for r in w['policies'] if r['policy']==P)['correct'][j])-int(next(r for r in w['policies'] if r['policy']==Q)['correct'][j]) for w in g['worlds']]) for g in held])
  lo,hi=np.quantile(d[idx].mean(axis=1),[.025,.975]);out['comparisons'].append({'P':P,'Q':Q,'j':j,'difference':float(d.mean()),'CI95_unadjusted':[float(lo),float(hi)]})
 for P in ('FIX_CAUSAL','GREEDY','MC8','MC4','MC8_REF','MC8_CAUSAL','MC8_NONCAUSAL'):
  out['paths'][P]={}
  for cx in CONTEXTS:
   rows=[r for g in held if g['context']==cx for w in g['worlds'] for r in w['policies'] if r['policy']==P];counter=collections.Counter('+'.join(r['path']) or 'STOP' for r in rows)
   out['paths'][P][cx]={'paths':dict(sorted(counter.items())),'necessary_joint':sum(r['necessary'][-1] is not None for r in rows),'cert_joint':sum(r['ans'][-1] is not None for r in rows),'H_acquired':sum('H'in r['path'] for r in rows),'D_acquired':sum('D'in r['path'] for r in rows),'G_acquired':sum('G'in r['path'] for r in rows),'mean_acq':float(np.mean([r['acq'] for r in rows])),'mean_planning':float(np.mean([r['planning'] for r in rows]))}
 dump(a.output,out)
if __name__=='__main__':main()
