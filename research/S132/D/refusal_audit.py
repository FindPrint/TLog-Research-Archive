import json,pathlib,gzip,numpy as np,collections,sys,re
from scipy.io import loadmat
p=pathlib.Path(sys.argv[1]); out=collections.Counter()
for f in sorted(p.glob('traj*.gz')):
 if not any(d in f.name for d in ('20230310','20230627','20230912')): continue
 with gzip.open(f,'rb') as g:j=loadmat(g,squeeze_me=True)
 x=np.column_stack([j[k] for k in 'xyz'])
 out['tracks']+=1;out['with_nonfinite']+=int(not np.isfinite(x).all());out['with_xzero']+=int((x[:,0]==0).any());out['with_allzero_tail']+=int((x[-1]==0).all());out['short']+=int(len(x)<4096)
 out['nonfinite_rows']+=int((~np.isfinite(x).all(1)).sum());out['zero_x_rows']+=int((x[:,0]==0).sum())
pathlib.Path(sys.argv[2]).write_text(json.dumps(dict(out),sort_keys=True,indent=2)+'\n')
