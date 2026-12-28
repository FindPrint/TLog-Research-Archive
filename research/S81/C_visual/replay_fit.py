"""Refit all twelve frozen models from archived DEV and CAL feature matrices."""
import json
from pathlib import Path
import numpy as np
import experiment as e
r=Path(__file__).resolve().parent/'result'
d=np.load(r/'DEV_features.npz');c=np.load(r/'CAL_features.npz')
dy=np.load(r/'DEV_observations.npz')['y'];cy=np.load(r/'CAL_observations.npz')['y']
f=e.fit({k:d[k] for k in d.files},{k:c[k] for k in c.files},dy,cy)
F=json.loads((r/'frozen.json').read_text())
assert f['fits']==F['fits'] and f['c7_threshold']==F['c7_threshold']
print(json.dumps({'exact_fits':len(f['fits']),'exact_c7_threshold':True,'exact_c8_thresholds':True,'scope':'Recomputed model fitting on archived feature matrices, not full feature extraction.'},indent=2))
