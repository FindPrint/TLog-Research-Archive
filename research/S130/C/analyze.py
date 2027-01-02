import argparse,json,numpy as np
from run import dump,sha,QUESTIONS,POLICIES,CONTEXTS,STRESS
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 e=json.loads(Path(a.evidence).read_text());groups=e['groups'];out={'source_sha':sha(a.evidence),'tables':{},'contrasts':[]}
 for label,gs in [('HELD',[g for g in groups if g['split']==1])]+[(cx,[g for g in groups if g['context']==cx and g['split']!=0]) for cx in CONTEXTS+STRESS]:
  table={}
  for pol in POLICIES:
   rows=[p for g in gs for w in g['worlds'] for p in w['policies'] if p['policy']==pol]
   table[pol]={'n':len(rows),'correct':np.sum([r['correct'] for r in rows],axis=0).tolist(),'false':np.sum([r['false'] for r in rows],axis=0).tolist(),'abstained':np.sum([[v is None for v in r['answers']] for r in rows],axis=0).tolist(),'mean_cost':float(np.mean([r['cost'] for r in rows])),'mean_readings':float(np.mean([r['readings'] for r in rows])),'mean_evaluations':float(np.mean([r['evaluations'] for r in rows])),'truth_retained':sum(r['truth_retained'] for r in rows)}
  out['tables'][label]=table
 held=[g for g in groups if g['split']==1];rng=np.random.default_rng(13093072)
 idx=np.concatenate([rng.choice([i for i,g in enumerate(held) if g['context']==cx],size=(10000,6),replace=True) for cx in CONTEXTS],axis=1)
 for P,Q in [('MC8','FIX_MAIN'),('EXACT','FIX_MAIN'),('MC8','EXACT')]:
  ds=np.array([np.mean([next(p for p in w['policies'] if p['policy']==P)['correct'][-1]-next(p for p in w['policies'] if p['policy']==Q)['correct'][-1] for w in g['worlds']]) for g in held])
  b=ds[idx].mean(axis=1);lo,hi=np.quantile(b,[.05/6,1-.05/6])
  gate=bool(lo>0 and sum(out['tables']['HELD'][p]['false'][-1] for p in (P,Q))==0)
  out['contrasts'].append({'P':P,'Q':Q,'delta':float(ds.mean()),'CI':[float(lo),float(hi)],'gate':gate})
 out['calibration']={str(s):{'covered':sum(g['cal_covered'] for g in groups if g['split']==s),'n':sum(g['split']==s for g in groups)} for s in range(3)}
 dump(a.output,out)
if __name__=='__main__':main()
