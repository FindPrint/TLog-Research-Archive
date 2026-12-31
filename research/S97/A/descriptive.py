"""Post-reserve descriptive strata and directed responses; no new gates."""
import json
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
load=lambda n:json.loads((P/n).read_text())
r=load('HELD.json'); y=np.array([a['y'] for a in r]); st=np.array([a['stratum'] for a in r]);p=load('PRED.json')
strata={}
for s in (0,1):
 ix=st==s
 strata[str(s)]={k:float(np.mean((np.array(v)[ix]-y[ix,None])**2)) for k,v in p.items()}
a=load('ATLAS.json')
out={}
for w in (48,96,144):
 rr=[v for v in a if v['w']==w]
 res={}
 for field in sorted(set(x['field'] for x in rr)):
    ss=[x for x in rr if x['field']==field]
    t=[x for x in ss if x['y']==1 and all(z['first'] is not None for z in x['roles'])]
    res[field]={'positive_both':len(t),'lead0':sum(x['roles'][0]['first']<x['roles'][1]['first'] for x in t),'lead1':sum(x['roles'][0]['first']>x['roles'][1]['first'] for x in t),'tie':sum(x['roles'][0]['first']==x['roles'][1]['first'] for x in t),'opposite_sign':sum(x['roles'][0]['sign']!=x['roles'][1]['sign'] for x in t)}
 out[str(w)]=res
categories=[]
for row in r:
 for wi,w in enumerate((48,96,144)):
  for ch in range(2):
   seq=[item[wi]['fields'][ch]['SpectralRegime'] for item in row['endpoints']]
   categories.append({'world':row['world'],'y':row['y'],'w':w,'flux':ch,'categories':seq})
(P/'CATEGORY_ATLAS.json').write_text(json.dumps(categories,sort_keys=True,separators=(',',':'))+'\n')
(P/'DESCRIPTIVE.json').write_text(json.dumps({'strata_brier':strata,'atlas_by_window_field':out,'scope':'post-reserve descriptive only'},sort_keys=True,separators=(',',':'))+'\n')
