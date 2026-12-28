"""Descriptive maps specified before reserved-run GO; no added adoption gates."""
from pathlib import Path
import json,numpy as np
P=Path(__file__).resolve().parent
def read(n):return json.loads((P/n).read_text())
def describe(x):
 a=np.array([v for v in x if v is not None],float)
 return {'available':len(a),'mean':float(a.mean()) if len(a) else None,'median':float(np.median(a)) if len(a) else None,'q90':float(np.quantile(a,.9)) if len(a) else None,'max':float(a.max()) if len(a) else None}
def run():
 prot=read('PROTOCOL_A.json');h=read('held/groups.json');dev=read('dev/groups.json');pred=read('held/predictions.json')
 methods=h[0]['views'][0]['original'];out={'interpretation':'Descriptive only; no revised gates or post-reserve selection. Noisy latent target not measured support dimension.'}
 bound={}
 for m in methods:
  for key in ('raw','inverse_used'):
   b={}
   for n1,n2 in ((419,420),(420,421),(421,422),(768,1024)):
    vals=[]
    for g in h:
     vs={v['n']:v['predictions'][m][key] for v in pred[str(g['seed'])]}
     u,v=vs[n1],vs[n2];vals.append(None if u is None or v is None else abs(u-v))
    b[f'{n1}->{n2}']=describe(vals)
   bound[f'{m}|{key}']=b
 out['nested_boundary_changes']=bound
 cal={}
 for m in methods:
  rows=[(g,v) for g in h for v in pred[str(g['seed'])]]
  rng=[v['original'][m]['value'] for g in dev for v in g['views'] if v['original'][m]['value'] is not None]
  quants=(min(rng),max(rng))
  extrap=sum(1 for r,v in rows if v['predictions'][m]['raw'] is not None and not quants[0]<=v['predictions'][m]['raw']<=quants[1])
  z={'DEV_raw_estimate_range':list(quants),'HELD_views_outside_DEV_raw_range':extrap,'by_family_d':{}}
  for f in sorted(set(g['family'] for g in h)):
   z['by_family_d'][f]={}
   for d in prot['dimensions']:
    rr=[v['predictions'][m] for g,v in rows if g['d_true']==d and g['family']==f]
    z['by_family_d'][f][str(d)]={k:describe([None if r[k] is None else abs(r[k]-d) for r in rr]) for k in rr[0]}
  cal[m]=z
 out['family_dimension_extrapolation']=cal
 # raw metric/aggregation/support component effects, same observational support where possible
 cells={}
 for s in ('full','stride','canon'):
  for a in ('median','pool'):
   key=f'{s}|{a}|raw_minus_std_absolute_error'
   v=[]
   for g in h:
    d=g['d_true'];r=[(x['predictions'][f'{s}_raw_{a}']['raw'],x['predictions'][f'{s}_std_{a}']['raw']) for x in pred[str(g['seed'])]]
    v.extend([None if u is None or w is None else abs(u-d)-abs(w-d) for u,w in r])
   cells[key]=describe(v)
  for metric in ('raw','std'):
   key=f'{s}|{metric}|median_minus_pool_absolute_error'
   v=[]
   for g in h:
    d=g['d_true'];r=[(x['predictions'][f'{s}_{metric}_median']['raw'],x['predictions'][f'{s}_{metric}_pool']['raw']) for x in pred[str(g['seed'])]]
    v.extend([None if u is None or w is None else abs(u-d)-abs(w-d) for u,w in r])
   cells[key]=describe(v)
 out['component_raw_error_differences']=cells
 print(json.dumps(out,sort_keys=True,separators=(',',':'),allow_nan=False))
if __name__=='__main__':run()
