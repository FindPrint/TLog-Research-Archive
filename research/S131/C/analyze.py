import argparse,json
from pathlib import Path
import numpy as np
from run import dump,sha,POLICIES,CONTEXTS,STRESS
def main():
 p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 e=json.loads(Path(a.evidence).read_text());gs=e['groups'];out={'source_sha':sha(a.evidence),'tables':{},'contrasts':[]}
 for key,gset in [('HELD',[g for g in gs if g['split']==1])]+[(cx,[g for g in gs if g['context']==cx and g['split']!=0]) for cx in CONTEXTS+STRESS]:
  tab={}
  for pol in POLICIES:
   rows=[r for g in gset for w in g['worlds'] for r in w['policies'] if r['policy']==pol]
   tab[pol]={'n':len(rows),'correct':np.sum([r['correct'] for r in rows],axis=0).tolist(),'false':np.sum([r['false'] for r in rows],axis=0).tolist(),'abstained':np.sum([[x is None for x in r['ans']] for r in rows],axis=0).tolist(),'truth_retained':sum(r['truth_retained'] for r in rows)}
   tab[pol].update({k:float(np.mean([r[k] for r in rows])) for k in ('acq','planning','total','readings')})
  out['tables'][key]=tab
 held=[g for g in gs if g['split']==1];rng=np.random.default_rng(13139752)
 idx=np.concatenate([rng.choice([i for i,g in enumerate(held) if g['context']==cx],size=(10000,8),replace=True) for cx in CONTEXTS],axis=1)
 for P,Q in [('MC8','FIX_MAIN'),('GREEDY','FIX_MAIN'),('MC8','GREEDY')]:
  d=np.array([np.mean([int(next(r for r in w['policies'] if r['policy']==P)['correct'][-1])-int(next(r for r in w['policies'] if r['policy']==Q)['correct'][-1]) for w in g['worlds']]) for g in held])
  lo,hi=np.quantile(d[idx].mean(axis=1),[.05/6,1-.05/6])
  out['contrasts'].append({'P':P,'Q':Q,'delta':float(d.mean()),'CI':[float(lo),float(hi)],'gate':bool(lo>0 and all(out['tables']['HELD'][x]['false'][-1]==0 for x in (P,Q)))})
 out['calibration']={str(i):{'covered':sum(g['cal_covered'] for g in gs if g['split']==i),'n':sum(g['split']==i for g in gs)} for i in range(3)}
 dump(a.output,out)
if __name__=='__main__':main()
