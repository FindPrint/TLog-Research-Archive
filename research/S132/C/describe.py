"""Secondary diagnostics only on fixed held data; no new tuning or acquisition."""
import argparse,json,collections
from pathlib import Path
import numpy as np
from run import dump,sha,CONTEXTS
def main():
 p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 E=json.loads(Path(a.evidence).read_text());held=[g for g in E['groups'] if g['split']==1]
 rng=np.random.default_rng(13287233);idx=np.concatenate([rng.choice([i for i,g in enumerate(held) if g['context']==cx],size=(10000,8),replace=True) for cx in CONTEXTS],axis=1)
 out={'source_sha':sha(a.evidence),'scope':'secondary descriptive unadjusted CI95','comparisons':[],'paths':{}}
 for P,Q in [('MC8','GREEDY'),('MC8','FIX_DSH'),('GREEDY','FIX_DSH')]:
  d=np.array([np.mean([int(next(r for r in w['policies'] if r['policy']==P)['correct'][-1])-int(next(r for r in w['policies'] if r['policy']==Q)['correct'][-1]) for w in g['worlds']]) for g in held])
  lo,hi=np.quantile(d[idx].mean(axis=1),[.025,.975]);out['comparisons'].append({'P':P,'Q':Q,'difference':float(d.mean()),'CI95_unadjusted':[float(lo),float(hi)]})
 for P in ('GREEDY','MC4','MC8','MC8_REF','MC8_MECH'):
  d=collections.Counter()
  for g in held:
   for w in g['worlds']:
    r=next(r for r in w['policies'] if r['policy']==P)
    d['worlds']+=1;d['O_acquired']+='O'in r['path'];d['O_first']+=bool(r['path'] and r['path'][0]=='O');d['O_first_or_later_with_score_nonpositive']+=any(s['action']=='O' and s['scores'] is not None and s['scores']['O'][0]<=0 for s in r['trace'])
    for k in ('A','B','Q','S','H','D'):
     d[k+'_acquired']+=k in r['path']
    for t,s in enumerate(r['trace']):
     if t==0:continue
     z=r['trace'][t-1]
     if s['action'] in ('H','B'):
      d[s['action']+'_after_prior_K_loss']+=bool(z['K'] and not s['K'])
      d[s['action']+'_after_prior_U_reduction']+=len(z['U'])>len(s['U'])
  out['paths'][P]=dict(d)
 dump(a.output,out)
if __name__=='__main__':main()
