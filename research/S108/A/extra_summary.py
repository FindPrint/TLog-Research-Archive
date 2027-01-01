"""Post-hoc descriptive fixed-window OLS; no calibration."""
import json,math
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
out={}
r=json.loads((ROOT/'results.json').read_text())['held']
for f in ('uniform_binary','cantor_ternary','anisotropic_binary'):
 for n in (128,512):
  rr=[a for a in r if a['family']==f and a['n']==n]
  for tag in ('continuous_proxy','lattice_observed'):
   for start,end in ((0,3),(3,7),(0,7)):
    errs=[];occ=[]
    for a in rr:
     z=a[tag][start:end+1]
     x=np.array([i['k']*math.log(a['base']) for i in z])
     p=np.array([i['population_probability'] for i in z])
     slope=-np.polyfit(x,np.log(p),1)[0]
     o=np.array([i['occupied'] for i in z])
     # Occupancy counts grow as cells get smaller, unlike mass.
     occ.append(float(np.polyfit(x,np.log(o),1)[0]))
     if all(i['pair_matches'] for i in z):
      m=np.array([i['pair_matches']/i['pair_total'] for i in z])
      est=-np.polyfit(x,np.log(m),1)[0]
      errs.append(float(est-slope))
    out[f'{f}/{n}/{tag}/{start}:{end}']={'n':len(rr),'estimable':len(errs),'mean_signed_bias_conditional':float(np.mean(errs)) if errs else None,'mean_abs_error_conditional':float(np.mean(np.abs(errs))) if errs else None,'mean_occupancy_slope':float(np.mean(occ))}
(ROOT/'extra_summary.json').write_text(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+'\n')
