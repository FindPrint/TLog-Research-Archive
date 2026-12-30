"""Predeclared native companion; only earliest world of each family, physical positive."""
import argparse,json,time
import run
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('part',choices=['dev','held']);a=p.parse_args()
rows=json.loads((run.HERE/(a.part.upper()+'.json')).read_text())
out=[]
for r in rows:
 if r['world'] not in (0,1) or r['state']!='PHYS_POS':continue
 for role in ['U','Y','C']:
  for w in ['MICRO','MACRO']:
   j=run.WNAMES.index(w);i,k=run.WINDOWS[j]
   x=np.array(r['signals'][role][i:k])
   b=run.m.s57_qualified_battery(x,backend='native',order='ordered_time',dt=1,clock_provenance='synthetic_known_axis')
   assert len(b['fields'])==29
   out.append({'world':r['world'],'family':r['family'],'state':r['state'],'role':role,'window':w,'native':b,'f3':r['batteries'][role][w]})
   print(a.part,r['world'],role,w,flush=True)
run.write('NATIVE_'+a.part.upper()+'.json',out)
