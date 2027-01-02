"""Independent S135-C exported ledger / group metrics / cascade recalculation."""
import sys,json,hashlib,math,itertools
from pathlib import Path
from collections import Counter
import numpy as np
p=Path(sys.argv[1]);out=Path(sys.argv[2]);e=json.loads((p/'evidence.json').read_text());r=json.loads((p/'results.json').read_text());c=Counter()
def ck(k,v):assert v,k;c[k]+=1
ck('evidence_sha',hashlib.sha256((p/'evidence.json').read_bytes()).hexdigest()==r['source_sha'])
groups=e['groups'];ck('split_counts',Counter(g['split'] for g in groups)=={'DEV':20,'CAL':8,'HELD':16})
for name,key in [('semantic_requests','requests'),('executed_requests','executed_requests'),('actual_calls','actual_calls')]:
 ck('request_count',sum(g[key] for g in groups)==e[name])
for g in groups:
 worlds={w['world']:w for w in g['worlds']};ck('worlds',set(worlds)==set(('BASE','SLOW','REV','DIM','FRAME')))
 for t in ('pre','post'):
  # Time single X exactly aliases clean, reflected, expanded and hidden frame.
  xs=np.array(worlds['BASE'][t]);ck('time_alias',all(np.array_equal(xs[:,0],np.array(worlds[v][t])[:,0]) for v in ('REV','DIM','FRAME')))
 ck('reported_full_alias',worlds['REV']['post']==worlds['FRAME']['post'])
 for t in ('trans_pre','trans_post'):
  ck('transverse_alias',all(worlds['BASE'][t]==worlds[v][t] for v in ('SLOW','REV','FRAME')))
 # Registry counts exact in semantic requests; values/statuses preserved.
 for w in worlds.values():
  for epoch in w['epochs']:
   for row in epoch:
    for item in (row['TIME29'],*row['MIX29'].values()):
     ck('29_slots',len(item['fields'])==29)
Y=np.tile(np.arange(5),16);loss={}
for name,variants in r['variants'].items():
 for model,z in variants.items():
  h=z['HELD'];a=np.asarray(h['probabilities'])
  ck('probability_shape',a.shape==(80,5));ck('probability_simplex',np.all(np.isfinite(a)) and np.min(a)>=0 and np.max(np.abs(a.sum(1)-1))<1e-10)
  b=np.array([sum((float(v)-(j==k))**2 for j,v in enumerate(row)) for row,k in zip(a,Y)]);loss[name,model]=b
  ck('held_brier',abs(b.mean()-h['brier'])<1e-14)
  pred=a.argmax(1);ck('held_accuracy',float(np.mean(pred==Y))==h['accuracy'])
  conf=[[int(np.sum((Y==i)&(pred==j))) for j in range(5)] for i in range(5)]
  ck('confusion',conf==h['confusion'])
  ar=r['alias_predictions'][name+'|'+model]
  ck('REV_FRAME_alias',np.max(np.abs(a[2::5]-a[4::5]))==0==ar['REV_FRAME_max_diff'])
  if name in ('BASE_TIME','BASE_TIME+29'):
   ck('time_probability_alias',max(np.max(np.abs(a[0::5]-a[j::5])) for j in (2,3,4))==0==ar['TIME_BASE_REV_DIM_FRAME_max'])
  if name=='BASE_TRANS':
   ck('trans_probability_alias',max(np.max(np.abs(a[0::5]-a[j::5])) for j in (1,2,4))==0==ar['TRANS_BASE_SLOW_REV_FRAME_max'])
rng=np.random.default_rng(13502272);idx=rng.integers(16,size=(5000,16))
# Source group sorting is lexical (HELD|0, HELD|1, HELD|10,...).
order=sorted(range(16),key=lambda i:'HELD|'+str(i))
for g in r['gates']:
 a=loss[g['A'],g['model']];b=loss[g['B'],g['model']]
 per=(a-b).reshape(16,5).mean(1)[order]
 q=np.quantile(per[idx].mean(1),[.05/12,1-.05/12])
 ck('bootstrap_CI',max(abs(q[0]-g['CI'][0]),abs(q[1]-g['CI'][1]))<1e-14)
 ck('gate_direction',bool(q[0]>0)==g['gate'] and abs(per.mean()-g['difference'])<1e-14)
for m,selected in r['CAL_selected_family'].items():
 ck('CAL_only_selection',selected==min((k for k in r['variants'] if k.startswith('FAM_')),key=lambda k:(r['variants'][k][m]['CAL']['brier'],k)))
# Independently derive null scale and per-group alerts from typed ledger.
fields=list(groups[0]['worlds'][0]['epochs'][0][0]['MIX29']['X']['fields'])
slots=[(f,k,j) for f in ('X','Y','Z') for k in fields for j in range(3)]
def num(x):return type(x) in (int,float) and math.isfinite(x)
def val(f):
 return f['value']
def change(w,f,k,j):
 a=val(w['epochs'][0][j]['MIX29'][f]['fields'][k]);b=val(w['epochs'][1][j]['MIX29'][f]['fields'][k])
 return b-a if num(a) and num(b) else None
N=[g['worlds'][0] for g in groups if g['split']=='DEV'];scale={}
for s in slots:
 vs=np.array([v for w in N if (v:=change(w,*s)) is not None])
 if len(vs):
  q=np.percentile(vs,[25,75]);z=q[1]-q[0]
  if z>32*np.spacing(np.max(np.abs(vs))):scale[s]=float(z)
ca=r['cascade'];ck('eligible_slots',len(scale)==ca['eligible_slots']);ck('scale_keys',set('|'.join(map(str,k)) for k in scale)==set(ca['scale']))
for k,v in scale.items():ck('scale_value',abs(v-ca['scale']['|'.join(map(str,k))])<1e-14)
def score(w):return max((abs(v)/den for s,den in scale.items() if (v:=change(w,*s)) is not None),default=0)
cal=[score(g['worlds'][0]) for g in groups if g['split']=='CAL'];th=sorted(cal)[7]
ck('CAL_scores',np.max(np.abs(np.array(cal)-ca['cal_scores']))<1e-12)
ck('cal_rank_threshold',ca['cal_rank']==8 and abs(th-ca['threshold'])<1e-12)
seen=0
for g in [g for g in groups if g['split']=='HELD']:
 for w in g['worlds']:
  z=ca['held'][seen];seen+=1;ck('held_cascade_id',(g['group'],w['world'])==(z['group'],z['world']))
  alerts={s:1 if v>0 else -1 for s,den in scale.items() if (v:=change(w,*s)) is not None and abs(v)/den>th}
  ck('held_alerts',sorted([list(k)+[v] for k,v in alerts.items()])==sorted(z['alerts']))
  ck('held_max',abs(score(w)-z['max_score'])<1e-12)
  first={(f,k):min(j for ff,kk,j in alerts if (ff,kk)==(f,k)) for f,k,_ in alerts}
  ck('first_scale',sorted([list(k)+[j,alerts[(*k,j)]] for k,j in first.items()])==sorted(z['first']))
ck('cascade_count',seen==len(ca['held'])==80)
out.write_text(json.dumps({'assertions':sum(c.values()),'counts':dict(c),'requests':{k:e[k] for k in ('semantic_requests','executed_requests','actual_calls')},'gates':[g['gate'] for g in r['gates']],'calibration_threshold':th,'eligible_slots':len(scale),'source_results_sha256':hashlib.sha256((p/'results.json').read_bytes()).hexdigest(),'scope':'recomputed held probabilities, Brier, confusion, group bootstrap, null scales / threshold / alerts / first scales, no model refit'},sort_keys=True,indent=2,allow_nan=False)+'\n')
print(sum(c.values()))
