"""Exploratory after D2, fixed q list and band grid before this calculation."""
from pathlib import Path
import json,sys,math
here=Path(__file__).resolve().parent
j=json.loads((here/'results_D2_R1.json').read_text())
out={}; qs=[0,.5,1,2]; t=[.16,.32,.64,1.28];checks=0
for k,v in j['summary'].items():
 p=[v['date_mean'][f'p{i}'] for i in range(3,7)]
 qdim={'Z':1,'XY':2,'XYZ':3}[k.split('|')[1]]
 d={}
 for q in qs:
  band=[(t[i+1]-t[i])*(t[i]**q*p[i]+t[i+1]**q*p[i+1])/2 for i in range(3)]
  ratios=[band[i+1]/band[i] if band[i]>0 else None for i in range(2)]
  assert all(m>=0 and math.isfinite(m) for m in band);checks+=3
  d[str(q)]={'trapezoidal_band_mass':band,'next_over_previous':ratios,'ideal_qdim_brownian_ratio':2**(q+1-qdim/2)}
 out[k]={'all_long_slope_support_tracks':v['gates'].get('all_long_slope_support',0),'total_tracks':v['gates']['tracks'],'moments':d}
Path(sys.argv[1]).write_text(json.dumps({'status':'retrospective_descriptive_NO_GO_marginality','q_fixed':[0,.5,1,2],'band_grid_seconds':t,'ratio_definition':'M_q(2b,4b)/M_q(b,2b), trapezoidal approximation from only endpoints of each band using date-mean probability, not mean of ratios','assertions':checks,'summary':out},sort_keys=True,indent=2)+'\n')
