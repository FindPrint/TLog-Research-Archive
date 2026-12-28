"""Post-HELD descriptive extraction from frozen predictions only; not a new primary gate."""
import json
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
h=json.loads((P/'HELD.json').read_text()); q=json.loads((P/'predictions.json').read_text())
y=np.array([x['target'] for x in h]); g=np.array([x['state'] for x in h])
rng=np.random.default_rng(790413)
a={}
for w in (128,256,512):
 for channel in ('2','3','4'):
  x=np.array(q[f'{w}_0']['each_pair_predictions'][channel]);z=np.array(q[f'{w}_1']['each_pair_predictions'][channel])
  l=(x-y)**2;r=(z-y)**2
  d=np.array([(l[g==v]-r[g==v]).mean() for v in np.unique(g)])
  boot=d[rng.integers(0,len(d),size=(10000,len(d)))].mean(1)
  a[f'{w}_{channel}']={'rich_brier':float(l.mean()),'plus29_brier':float(r.mean()),'errors_rich':int(((x>=.5)!=y).sum()),'errors_plus29':int(((z>=.5)!=y).sum()),'gain':float(d.mean()),'state_gains':d.tolist(),'descriptive_state_bootstrap95':np.quantile(boot,[.025,.975]).tolist()}
print(json.dumps({'status':'post-HELD descriptive; no new gate, no changed fit or predictions','schema':'same first+second co-recorded channels, each window','results':a},sort_keys=True))
