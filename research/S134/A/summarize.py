import argparse,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--results',required=True);p.add_argument('--output',required=True);a=p.parse_args();j=json.loads(Path(a.results).read_text())
out={'ranks':[j['R_grid_rank'],j['A_rank']],'calibration_critical':j['scores']['thresholds'],'contexts':j['scores']['summary'],'selection':j['selection'],'mixed_incompatible':j['grid']['mixed_incompatible'],'valid_nominal_aggregate':{}}
s=j['scores']['summary']
for m in s['nominal']:
 vals=[s[k][m] for k in ('nominal','near','physical_marginal','broad')]
 out['valid_nominal_aggregate'][m]={k:sum(v[k] for v in vals) if vals[0][k] is not None else None for k in vals[0]}
Path(a.output).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
