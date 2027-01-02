"""Secondary decision-path/absence diagnostics; no tuning on HELD."""
import argparse,json,collections
from pathlib import Path
import numpy as np
from run import dump,sha,CONTEXTS,STATES,LAB,mask,initial,labels,SCALE
def main():
 p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 E=json.loads(Path(a.evidence).read_text());held=[g for g in E['groups'] if g['split']==2];out={'source_sha':sha(a.evidence),'scope':'secondary descriptive same HELD','short':{},'path_summary':{},'comparisons':[]}
 for cx in CONTEXTS:
  d=collections.Counter();counts=[]
  for g in held:
   if g['context']!=cx:continue
   for w in g['worlds']:
    U=initial(cx)&mask(cx,'SHORT',w['observations']['SHORT']['z'])[0];ids=np.flatnonzero(U);d['worlds']+=1;d['short_U_states']+=len(ids)
    for j,key in enumerate(('Dvec','M','phase','future','gain','joint')):
     n=len({LAB[i][j] for i in ids});d[key+'_necessary']+=n==1;counts.append((key,n))
  out['short'][cx]={'counts':dict(d),'mean_options':{k:float(np.mean([v for a,v in counts if a==k])) for k in ('Dvec','M','phase','future','gain','joint')}}
 for P in ('GREEDY','MC8','MC4','MC8_D','MC8_M','MC8_F','MC8_OBS'):
  out['path_summary'][P]={}
  for cx in CONTEXTS:
   rs=[r for g in held if g['context']==cx for w in g['worlds'] for r in w['policies'] if r['policy']==P];d=collections.Counter()
   for r in rs:
    d['worlds']+=1;d['short_omitted']+='SHORT' not in r['path'];d['repeat_omitted']+='REPEAT' not in r['path'];d['P_omitted']+='P' not in r['path'];d['N_acquired']+='N' in r['path'];d['physical_independent_flux_acquired']+=any(x in r['path'] for x in ('MID_I','LONG_I'));d['F_oracle_never_used']+='F' not in r['path']
    for j,t in enumerate(r['trace']):
     if j==0:continue
     prev=r['trace'][j-1];x=t['action']
     if x=='STOP':continue
     if prev['K'] and not t['K']:d[x+'_lost_K']+=1
     if len(t['U'])<len(prev['U']):d[x+'_reduced_U']+=1
   out['path_summary'][P][cx]={'counts':dict(d),'paths':dict(collections.Counter('+'.join(r['path']) or 'STOP' for r in rs))}
 rng=np.random.default_rng(13605123);idx=np.concatenate([rng.choice([i for i,g in enumerate(held) if g['context']==cx],size=(10000,8),replace=True) for cx in CONTEXTS],axis=1)
 for P,Q,j in [('MC8','GREEDY',5),('FIX_MATCH','FIX_RED',0),('MC8_F','MC8',3),('MC8_F','FIX_CAUSAL',3)]:
  d=np.array([np.mean([int(next(r for r in w['policies'] if r['policy']==P)['correct'][j])-int(next(r for r in w['policies'] if r['policy']==Q)['correct'][j]) for w in g['worlds']]) for g in held])
  lo,hi=np.quantile(d[idx].mean(1),[.025,.975]);out['comparisons'].append({'P':P,'Q':Q,'question':j,'difference':float(d.mean()),'CI95_unadjusted':[float(lo),float(hi)]})
 dump(a.output,out)
if __name__=='__main__':main()
