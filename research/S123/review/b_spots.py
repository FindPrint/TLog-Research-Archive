from pathlib import Path
from collections import Counter
import json,hashlib,sys,importlib.util,math,warnings
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
def load(p):return json.loads((ROOT/p).read_text())
core=ROOT.parent/'s120/A/TLog_V3_6_1_Universel_Candidate.py'
assert hashlib.sha256(core.read_bytes()).hexdigest()=="b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732"
spec=importlib.util.spec_from_file_location('s123_independent_core',core);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
z=np.load(ROOT/'B/private/raw.npz',allow_pickle=False);d=load('B/private/measurements.json');b=load('B/public/results.json');counts=Counter()
def check(cond,k):
 if not cond:raise AssertionError(k)
 counts[k]+=1
# Spot clouds every ninth independent group and all three readings across scales.
for grp in range(0,54,9):
 for label in (grp%3,(grp+1)%3):
  r=d[grp*3+label]
  for j,v in enumerate(('RAW','REL','RES')):
   n=(32,64,128)[(grp//9+j)%3];axis=(label+j)%2
   measured=r['views'][v][str(n)][str(axis)]
   if v!='RAW' and not z['valid'][grp,label,j-1]:
    check(measured['status']=='REFUSED_MISSING_REFERENCE','missing');continue
   x=z['raw'][grp,label,:n,axis].copy()
   if v!='RAW':x-=z['fixed' if v=='REL' else 'mobile'][grp,label,:n,axis]
   with warnings.catch_warnings():
    warnings.simplefilter('ignore')
    q=m.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=1.,clock_provenance='independent audit synthetic declared dt=1')
   check(q['status']==measured['status'] and q['physical_qualification']=='NOT_ESTABLISHED','actual_F3')
   for name,u in measured['fields'].items():
    a=q['fields'][name]
    check(a['status']==u['status'] and a['unit']==u['unit'] and a['value']==u['value'],'actual_field')
for variant,r in b['results'].items():
 for model,v in r['models'].items():
  P=np.array(v['held_probabilities']);H=d[24*3:];assert len(H)==90
  y=np.array([x['label'] for x in H]);context=np.array([x['context'] for x in H])
  check(P.shape==(90,3) and np.isfinite(P).all() and np.all(P>=0) and np.allclose(P.sum(1),1),'prediction_rows')
  for cond,t in [('all',v['HELD']),*v['contexts'].items()]:
   mask=np.ones(90,bool) if cond=='all' else context==cond
   z0=P[mask];y0=y[mask];tab=np.zeros((3,3),dtype=int)
   for a,c in zip(y0,z0.argmax(1)):tab[a,c]+=1
   B=float(np.mean(np.sum((z0-np.eye(3)[y0])**2,axis=1)))
   check(math.isclose(B,t['brier'],rel_tol=1e-12,abs_tol=1e-12),'brier')
   check(np.array_equal(tab,t['confusion']) and math.isclose(np.trace(tab)/len(y0),t['accuracy'],abs_tol=1e-12),'confusion')
print(json.dumps({'checks':counts,'assertions':sum(counts.values()),'scope':'representative actual F3 call plus all held metrics rederived from scored probability vectors; no refit'},indent=2,sort_keys=True))
