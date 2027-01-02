"""Cross-check S131-B without using its analysis helpers."""
import json,hashlib,math,sys
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent.parent.parent; B=root/'B';pub=B/'public';priv=B/'private'
raw=np.load(priv/'raw.npz',allow_pickle=False)
rows=json.loads((priv/'measurements.json').read_text());models=json.loads((priv/'models.json').read_text())
checks=0
def ck(x):
 global checks
 assert x
 checks+=1
def near(a,b):ck(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
s=json.loads((pub/'measurement_summary.json').read_text())
ck(s['raw_sha256']==digest(priv/'raw.npz'));ck(s['measurement_sha256']==digest(priv/'measurements.json'))
ck(len(rows)==432);ck(len(set(raw['group']))==72);ck(len(models['models'])==49)
for g in sorted(set(raw['group'])):
 ix=np.where(raw['group']==g)[0];ck(len(ix)==2);a,b=ix
 ck(np.array_equal(raw['observed'][a,:96],raw['observed'][b,:96],equal_nan=True))
 if raw['context'][a]=='hidden_alias':ck(np.array_equal(raw['observed'][a],raw['observed'][b],equal_nan=True))
for r in rows:
 i=r['record'];t=r['time'];ck(t in (95,159,223));ck(raw['label'][i]==r['label']);ck(raw['split'][i]==r['split'])
 for ns,v in r['views'].items():
  x=raw['observed'][i,t-int(ns)+1:t+1];ck(len(x)==int(ns));ck(len(v['fields'])==29)
  if np.isfinite(x).all():
   near(np.mean(x),v['direct']['mean']);near(np.std(x),v['direct']['sd']);near(x[-1]-x[0],v['direct']['signed_disp'])
  else:ck(v['status']=='REFUSED_PREFLIGHT')
for name,by_type in models['models'].items():
 for typ,res in by_type.items():
  q=[r for r in rows if r['split']=='CAL' and r['qualified'] and r['label']==0]
  for sp in ('CAL','HELD','TRANSFER'):
   rr=[r for r in rows if r['split']==sp];p=res['probabilities_'+sp];z=res[sp];th=res['threshold_CAL'];ck(len(rr)==len(p))
   valid=[bool(r['qualified']) for r in rr];a=[v and x>th for x,v in zip(p,valid)]
   ck(a==z['alarms']);ck(sum(x and r['label']==0 for x,r in zip(a,rr))==z['false_alarms'])
   ck(len({r['group'] for x,r in zip(a,rr) if x and r['label']==1})==z['detected_groups'])
   near(sum(2*(x-r['label'])**2 for x,r,v in zip(p,rr,valid) if v)/sum(valid),z['Brier_qualified'])
   if sp=='CAL':ck(z['false_alarms']<=3 and z['null_alarm_groups']<=3)
print(json.dumps({'assertions':checks,'groups':72,'rows':len(rows),'alternatives':49,'scope':'Independent prefix slices, raw direct statistics, frozen threshold monitor and paired aliases; not an independent physical experiment.'},indent=2))
