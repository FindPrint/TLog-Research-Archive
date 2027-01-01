"""Independent postprocessing for accurate accuracy labels; no refit."""
import json
import numpy as np
from pathlib import Path
HERE=Path(__file__).resolve().parent
r=json.loads((HERE/'results.json').read_text())
y=np.tile([0,1,0],r['groups']['HELD'])
out={}
for key,m in r['models'].items():
 p=np.array(m['predictions']); pred=p>=.5
 accuracy=float(np.mean(pred==y))
 assert abs(accuracy-m['balanced_accuracy_at_.5'])<=1e-15
 tpr=float(np.mean(pred[y==1])); tnr=float(np.mean(~pred[y==0]))
 out[key]={'accuracy_at_.5':accuracy,'balanced_accuracy_at_.5':(tpr+tnr)/2,
   'sensitivity_at_.5':tpr,'specificity_at_.5':tnr,'Brier':float(np.mean((p-y)**2))}
 if key.startswith('primary') and 'AR1_amp' in m['by_family']:
  assert m['by_family']['AR1_amp']>=1/6-1e-15
(HERE/'independent_metrics.json').write_text(json.dumps({'model_metrics':out,'constant_prevalence_Brier':2/9,
 'note':'results.json legacy variable balanced_accuracy_at_.5 actually denotes ordinary accuracy; corrected distinct metrics are supplied here, neither is a primary gate.'},sort_keys=True,indent=2)+'\n')
print('independent metric labels and alias bound correct',len(out))
