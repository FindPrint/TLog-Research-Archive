"""Secondary comparison and witness of measurement G losing K, no new reserve."""
import argparse,json
from pathlib import Path
import numpy as np
from run import dump,sha,CONTEXTS,STATES,mask,LAB,OTHER
def main():
 p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 E=json.loads(Path(a.evidence).read_text());held=[g for g in E['groups'] if g['split']==1]
 rng=np.random.default_rng(13149753)
 idx=np.concatenate([rng.choice([i for i,g in enumerate(held) if g['context']==cx],size=(10000,8),replace=True) for cx in CONTEXTS],axis=1)
 out={'source_sha':sha(a.evidence),'scope':'secondary descriptive same held groups; CI not confirmatory','comparisons':[],'G_loss':{}}
 for P,Q in [('MC8','FIX_PAIR'),('GREEDY','FIX_PAIR'),('FIX_PAIR_G','FIX_PAIR')]:
  dd=np.array([np.mean([int(next(r for r in w['policies'] if r['policy']==P)['correct'][-1])-int(next(r for r in w['policies'] if r['policy']==Q)['correct'][-1]) for w in g['worlds']]) for g in held])
  lo,hi=np.quantile(dd[idx].mean(axis=1),[.025,.975])
  out['comparisons'].append({'P':P,'Q':Q,'difference':float(dd.mean()),'CI95_unadjusted':[float(lo),float(hi)]})
 for cx in CONTEXTS:
  d={'n':0,'pair_correct':0,'pair_G_correct':0,'lost_correct_when_G':0,'gained_correct_when_G':0,'lost_K':0,'lost_L':0,'loss_correct_G_empty_K':0,'U_nonincrease':0,'G_observation_fits_any_exact_box':0}
  for g in held:
   if g['context']!=cx:continue
   for w in g['worlds']:
    pp=next(r for r in w['policies'] if r['policy']=='FIX_PAIR');pg=next(r for r in w['policies'] if r['policy']=='FIX_PAIR_G')
    assert pp['path']==['M','N'] and pg['path']==['M','N','G']
    u,l,k=map(set,[pp['trace'][-1][x] for x in ('U','L','K')]);uu,ll,kk=map(set,[pg['trace'][-1][x] for x in ('U','L','K')])
    assert uu<=u and ll<=l and kk<=k
    b,c=pp['correct'][-1],pg['correct'][-1];d['n']+=1;d['pair_correct']+=b;d['pair_G_correct']+=c;d['lost_correct_when_G']+=b and not c;d['gained_correct_when_G']+=c and not b;d['lost_K']+=bool(k and not kk);d['lost_L']+=bool(l and not ll);d['loss_correct_G_empty_K']+=bool(b and not c and not kk);d['U_nonincrease']+=uu<=u;d['G_observation_fits_any_exact_box']+=bool(mask(cx,'G',w['observations']['G']['z'])[2].any())
  out['G_loss'][cx]=d
 dump(a.output,out)
if __name__=='__main__':main()
