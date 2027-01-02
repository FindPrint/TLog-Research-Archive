"""S134-D source integrity and independent cadence recheck, aggregate only."""
from pathlib import Path
import json,sys,hashlib,re
from collections import Counter
import numpy as np
from scipy.io import loadmat
b=Path(sys.argv[1]);out=Path(sys.argv[2]);pub=b/'public';src=b/'source_local'
inv=json.loads((pub/'source_inventory.json').read_text());res=json.loads((pub/'results.json').read_text());counts=Counter();checks=Counter()
for row in inv:
 p=src/Path(row['path']).name;blob=p.read_bytes()
 ck=hashlib.sha1(b'blob '+str(len(blob)).encode()+b'\0'+blob).hexdigest()
 assert ck==row['git_sha1'] and len(blob)==row['size'];checks['git_and_bytes']+=2
 d=loadmat(p,squeeze_me=True,struct_as_record=False)
 if p.name.startswith('Single'): t=np.ravel(d['Theta1'].time);dt=.0001
 else: t=np.ravel(d['Time']);dt=float(d['dt'])
 dif=np.diff(t);tol=max(1e-10,32*np.spacing(max(1.,np.max(np.abs(t)))))
 counts['nonpositive_intervals']+=int(np.count_nonzero(dif<=0));counts['off_nominal_intervals']+=int(np.count_nonzero(abs(dif-dt)>tol))
 counts['nonpositive_delta_runs']+=bool(np.any(dif<=0));counts['off_nominal_runs']+=bool(np.any(abs(dif-dt)>tol))
 if np.any(dif<=0) or np.any(abs(dif-dt)>tol):
  counts['time_refused_runs']+=1;continue
 counts['qualified_runs']+=1;counts['raw_samples']+=len(t)
 if 'WithControl' in p.name:counts['missing_cart_qualified']+=('Distance' not in d)
 if p.name.startswith('Triple') and 'FreeSwing' in p.name:
  i=int(re.search(r'FreeSwing_(\d+)_',p.name)[1])
  if i>1:
   # Independently reproduce direct angle cloud 512 samples at start, common end.
   stride=int(round(.01/dt)); n=512
   xx=np.stack([np.unwrap(np.asarray(d[f'Theta{i}']).ravel()) for i in range(1,4)],axis=1)[::stride]
   s=xx[:n][5:];cloud=np.column_stack((np.sin(s),np.cos(s)))
   cov=np.cov(cloud.T,ddof=0);e=np.linalg.eigvalsh(cov);pr=e.sum()**2/(e@e)
   key='3arm_FreeSwing|HELD|512|EARLY|direct_angle'; target=res['geometry'][key]['metrics']['PCA_PR']
   assert target['n']==1 and abs(pr-target['mean'])<1e-10
   checks['direct_PR_independent']+=1
for k in ['qualified_runs','raw_samples']:
 assert res['counts'][k]==counts[k];checks['results_totals']+=1
r=json.loads((pub/'time_refusal_summary.json').read_text())
for k,v in r.items():assert v==counts[k];checks['refusal_totals']+=1
result={'assertions':sum(checks.values()),'checks':dict(checks),'counts':dict(counts),'scope':'raw local access only; no trajectory or metadata identifying human subjects redistributed'}
out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(result)
