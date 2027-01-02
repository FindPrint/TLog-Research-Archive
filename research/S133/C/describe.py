"""Secondary, post-HELD diagnostics only, no new reserve or change to primary gates."""
import argparse,json,collections
from pathlib import Path
import numpy as np
from run import dump,sha,CONTEXTS,STRESS,STATES,OTHER,LAB,labels,initial,mask,delta,SCALE
def main():
 p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 E=json.loads(Path(a.evidence).read_text());held=[g for g in E['groups'] if g['split']==2]
 out={'source_sha':sha(a.evidence),'scope':'post-HELD simple alternative exploratory; no confirmatory gate','simple':{},'comparisons':[],'bounds':{}}
 for cx in CONTEXTS:
  out['bounds'][cx]={x:delta(cx,x)/SCALE for x in ('R0','R1','R2','L1','F1','I1','G')}
 allrows=[]
 for g in E['groups']:
  if g['split']<2:continue
  rows=[]
  for w in g['worlds']:
   U=initial(g['context']);L=U.copy();L[OTHER]=False;K=L.copy()
   for x in ('R2','G'):
    u,l,k=mask(g['context'],x,w['observations'][x]['z']);U&=u;L&=l;K&=k
   pp=[sorted({LAB[i][j] for i in np.flatnonzero(U)}) for j in range(5)]
   ans=[p[0] if len(p)==1 and K.any() and L.any() and g['context']!='incomplete' and p[0]!='UNKNOWN' else None for p in pp]
   true=labels(w['truth']);rows.append({'correct':[a==b for a,b in zip(ans,true)],'false':[a is not None and a!=b for a,b in zip(ans,true)]})
  allrows.append((g,rows))
 for key in ('HELD',*CONTEXTS,*STRESS):
  rows=[r for g,rs in allrows if (g['split']==2 if key=='HELD' else g['context']==key) for r in rs]
  out['simple'][key]={'n':len(rows),'correct':np.sum([r['correct'] for r in rows],axis=0).tolist(),'false':np.sum([r['false'] for r in rows],axis=0).tolist(),'cost':360,'readings':16}
 rng=np.random.default_rng(13297383);idx=np.concatenate([rng.choice([i for i,g in enumerate(held) if g['context']==cx],size=(10000,8),replace=True) for cx in CONTEXTS],axis=1)
 for P,Q in [('MC8','GREEDY'),('GREEDY','FIX_CAL'),('MC8','FIX_R2G'),('GREEDY','FIX_R2G')]:
  ds=[]
  for g in held:
   r2rows=next(rs for gg,rs in allrows if gg['split']==g['split'] and gg['rep']==g['rep'])
   x=[int(next(r for r in w['policies'] if r['policy']==P)['correct'][-1]) for w in g['worlds']]
   y=[int(r['correct'][-1]) for r in r2rows] if Q=='FIX_R2G' else [int(next(r for r in w['policies'] if r['policy']==Q)['correct'][-1]) for w in g['worlds']]
   ds.append(float(np.mean(np.asarray(x)-np.asarray(y))))
  lo,hi=np.quantile(np.asarray(ds)[idx].mean(axis=1),[.025,.975]);out['comparisons'].append({'P':P,'Q':Q,'difference':float(np.mean(ds)),'CI95_unadjusted':[float(lo),float(hi)]})
 dump(a.output,out)
if __name__=='__main__':main()
