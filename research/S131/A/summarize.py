import csv,json,argparse
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--results',required=True);p.add_argument('--output',required=True);a=p.parse_args()
j=json.loads(Path(a.results).read_text())
with open(a.output,'w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['split','model','n','MAE_early','MAE_late','MAE_late_latent','certified','sign_errors'])
 for sp,x in j['summary'].items():
  for name,y in x['model'].items():w.writerow([sp,name,y['n'],y['MAE_early'],y['MAE_late'],y['MAE_late_latent'],x['certified'],x['sign_errors']])
