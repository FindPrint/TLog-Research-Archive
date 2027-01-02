from scipy.io import loadmat
from pathlib import Path
import numpy as np,collections,json,sys
p=Path(sys.argv[1]);c=collections.Counter()
for f in sorted(p.glob('*.mat')):
 j=loadmat(f,squeeze_me=True,struct_as_record=False)
 if 'Time' in j:t=np.asarray(j['Time']).ravel();dt=float(j['dt'])
 elif 'Theta1' in j and hasattr(j['Theta1'],'time'):t=np.asarray(j['Theta1'].time).ravel();dt=.0001
 else:continue
 tol=max(1e-10,32*np.spacing(max(1.,np.max(np.abs(t)))));d=np.diff(t)
 if np.any(d<=0) or np.max(np.abs(d-dt))>tol:
  c['time_refused_runs']+=1;c['nonpositive_delta_runs']+=int(np.any(d<=0));c['off_nominal_runs']+=int(np.max(np.abs(d-dt))>tol);c['nonpositive_intervals']+=int((d<=0).sum());c['off_nominal_intervals']+=int((np.abs(d-dt)>tol).sum())
Path(sys.argv[2]).write_text(json.dumps(dict(c),sort_keys=True,indent=2)+'\n')
