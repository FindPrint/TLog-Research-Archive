import json,pathlib,hashlib,collections
import numpy as np
from scipy.stats import beta
P=pathlib.Path(__file__).parent
def load(n):return json.loads((P/n).read_text())
def sha(n):return hashlib.sha256((P/n).read_bytes()).hexdigest()
gel=load('FREEZE.json');assert gel['script']==sha('run.py') and gel['protocol']==sha('PROTOCOL.md')
for part in ('DEV','CAL','CALIBRATION'):assert gel[part]==sha(part+'.json')
w=load('HELD.json');p=load('PRED.json');r=load('RESULTS.json');cal=load('CALIBRATION.json')
checks=5
for f in ('HELD','PRED','RESULTS'):
 assert (P/(f+'.json')).read_bytes()==(P/(f+'_REPLAY.json')).read_bytes();checks+=1
nom={(x['method'],x['g'],x['y']):x for x in p['nominal']}
hidden={(x['method'],x['g'],x['y']):x for x in p['hidden']}
assert len(nom)==len(hidden)==96*8*3
for k,v in nom.items():
 s,g,y=k; assert v['op']==nom[s,g,1]['op'];assert hidden[k]['p']==nom[s,g,2-y]['p'];checks+=2
 if v['op'] is not None:
  assert w[g]['support'][v['op']];assert len(v['p'])==3 and all(0<=x<=1 for x in v['p']) and abs(sum(v['p'])-1)<1e-12;checks+=2
 else:assert v['p'] is None;checks+=1
for q in w:
 assert len(q['prefix'])==96 and len(q['fields'])==29;checks+=2
 for y in range(3):
  assert all(len(a)==96 for a in q['signals'][str(y)].values());checks+=1
 assert q['signals']['0']['R']==q['signals']['1']['R']==q['signals']['2']['R'];checks+=1
for cond,key in [('nominal','summary'),('hidden','hidden')]:
 for method,s in r[key].items():
  rows=[j for j in p[cond] if j['method']==method];v=[j for j in rows if j['p'] is not None]
  b=sum(sum((a-float(i==j['y']))**2 for i,a in enumerate(j['p'] or [1/3]*3))/3 for j in rows)/len(rows)
  assert abs(b-s['brier'])<1e-12;checks+=1
  fp=sum(j['y']==1 and 1-j['p'][1]>cal[method]['null_threshold'] for j in v)
  assert fp==s['null_fp'] and abs(beta.ppf(.95,fp+1,96-fp)-s['null_upper95'])<1e-12;checks+=2
  retained=[j for j in v if max(j['p'])>=cal[method]['confidence']]
  assert abs(len(retained)/len(rows)-s['coverage'])<1e-12;checks+=1
  if retained:assert abs(sum(np.argmax(j['p'])!=j['y'] for j in retained)/len(retained)-s['risk'])<1e-12;checks+=1
print({'assertions':checks,'held_worlds':len(w),'alias_pairs':len(nom),'replay_exact':True})
