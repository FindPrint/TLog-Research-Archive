import json,hashlib
from pathlib import Path
import numpy as np
from scipy.stats import beta
P=Path(__file__).resolve().parent
def load(n):return json.loads((P/n).read_text())
def sha(n):return hashlib.sha256((P/n).read_bytes()).hexdigest()
checks={}
def check(name,ok):
    assert ok,name;checks[name]=checks.get(name,0)+1
for line in (P/'FREEZE.sha256').read_text().splitlines():
 h,n=line.split('  ');check('freeze',sha(n)==h)
for n in ('HELD','PRED','RESULTS','ATLAS'):
 check('replay_byte_exact',sha(n+'.json')==sha(n+'_REPLAY.json'))
cal=load('CALIBRATION.json');rs=load('RESULTS.json');pred=load('PRED.json');rows=load('HELD.json')
y=np.array([r['y'] for r in rows]);n=len(rows)//2
check('held64',n==64)
for a,b in zip(rows[::2],rows[1::2]):
 check('paired',a['world']==b['world'] and a['y']==0 and b['y']==1)
 check('identical_pre_event',a['endpoints'][0]==b['endpoints'][0])
 check('stratum',a['stratum']==b['stratum']==int(a['control']>=.5))
 for row in (a,b):
  for endpoint in row['endpoints']:
   for lens in endpoint:
    for fields in lens['fields']:
     check('fields',len(fields)==29)
     for k,v in fields.items():
      check('typed',set(v)=={'value','status'} and isinstance(v['status'],str))
for k,ps in pred.items():
 p=np.array(ps);check('shape',p.shape==(2*n,3));res=rs['scores'][k]
 check('Brier',abs(np.mean((p-y[:,None])**2)-res['brier'])<1e-14)
 alert=(p>cal[k]['null_max']).any(1);fp=int(alert[y==0].sum());tp=int(alert[y==1].sum())
 check('group_FP',fp==res['fp']);check('group_TP',tp==res['tp'])
 check('CP',abs(res['upper95']-(float(beta.ppf(.95,fp+1,n-fp)) if fp<n else 1.))<1e-14)
for method in ('LR','ET'):
 for i,r in enumerate(rows):
  check('adaptive_route',pred['ADAPT|'+method][i]==pred[cal[method]['adaptive'][str(r['stratum'])]+'|'+method][i])
  check('fixed_route',pred['FIXED|'+method][i]==pred[cal[method]['fixed']+'|'+method][i])
 for b in ('RAW','29','FIXED'):
  k=b+'|'+method;d=(np.array(pred[k])-y[:,None])**2-(np.array(pred['ADAPT|'+method])-y[:,None])**2
  check('duel_gain',abs(np.mean(d)-rs['duels'][k]['gain'])<1e-14)
  check('duel_gate',rs['gates'][k]==(np.mean(d)>=.02 and rs['duels'][k]['CI99'][0]>0))
a=load('ATLAS.json');check('atlas_count',len(a)==len(rows)*3*28)
for x in a:
 for i,z in enumerate(x['roles']):
  k=f"{[48,96,144].index(x['w'])}|{i}|{x['field']}";lim=cal['fieldlim'][k]
  eligible=[(e,v) for e,v in zip([192,240,288],z['deltas']) if v is not None and lim is not None and abs(v)>lim]
  check('atlas_first_signed',z['first']==(eligible[0][0] if eligible else None) and z['sign']==(int(np.sign(eligible[0][1])) if eligible else None))
print(json.dumps({'checks':checks,'total':sum(checks.values())},sort_keys=True))
