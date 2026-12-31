"""Independent structural checks and recurrence verification using mpmath-like math functions.
No call to fit/duel functions; inputs expected from A and B.
"""
from pathlib import Path
import csv, math, json, hashlib, sys
import numpy as np
R=Path(__file__).resolve().parent
source=Path(sys.argv[1]); agg=Path(sys.argv[2]); report=json.loads((R/'RESULTS.json').read_text());ct=0
def check(x,message):
 global ct
 assert x,message;ct+=1
check(hashlib.sha256(source.read_bytes()).hexdigest()==report['source_sha256'],'source sha')
check(hashlib.sha256(agg.read_bytes()).hexdigest()==report['source_aggregate_sha256'],'aggregate sha')
rows=list(csv.DictReader(agg.open()))
crows=list(csv.DictReader(source.open()))
check(len(rows)==48,'48 cells');check(len(crows)==192,'192 chains')
check(len({r['seed'] for r in crows})==192,'indep seeds')
for q in report['cell_qualification']:
 a=[r for r in rows if float(r['beta_ratio'])==q['regime'] and int(r['D'])==q['D'] and int(r['L'])==q['L']]
 check(len(a)==1,'exact cell key')
 a=a[0]
 check(q['qualified_A']==bool(int(a['qualified'])),'qc A')
 if q['u'] is not None:check(abs(q['u']-float(a['g4']))<1e-10*max(1,abs(q['u'])),'g4')
for reg,dic in report['regimes'].items():
 for mode,m in dic.items():
  if m['status'].startswith('NON_ESTIMABLE'):
   check(not m['gates']['passed'],'refusal')
   for t in m['missing']:
    x=next(r for r in report['cell_qualification'] if r['regime']==t[0] and r['D']==t[1] and r['L']==t[2])
    check(x['status']!='POOLED_MOMENTS','missing verified')
   continue
  for name,v in m['models'].items():
   for split in ['HELD','CAL','DEV_CAL_fit_score']:
    z=v.get(split)
    if z is None:continue
    residual=[]
    for p in z['predictions']:
     d,L=p['D'], p['L']
     x=next(r for r in rows if float(r['beta_ratio'])==float(reg) and int(r['D'])==d and int(r['L'])==L)
     check(int(x['qualified'])==1,'score support')
     splitname=x['split']
     check(splitname==split if split!='DEV_CAL_fit_score' else splitname in ('DEV','CAL'),'split')
     check(abs(float(x['g4'])-p['true'])<1e-10*max(1,p['true']),'held true')
     residual.append(math.log(p['pred']/p['true']))
    check(abs(sum(abs(t) for t in residual)/len(residual)-z['MAE_log'])<1e-12,'MAE')
    check(abs(math.sqrt(sum(t*t for t in residual)/len(residual))-z['RMSE_log'])<1e-12,'RMSE')
  # gate conjunction
  g=m['gates']
  check(g['passed']==all(v for k,v in g.items() if k!='passed'),'gate conjunction')
  for k,r in m['bootstrap']['gain95_vs_base'].items():
   check(r['n']<=100,'bootstrap repetitions')
   if r['ci'] is not None:check(r['n']>=80 and r['ci'][0]<=r['ci'][1],'ci availability')
print(json.dumps(dict(assertions=ct,passed=True,source_rows=len(crows),cells=len(rows),replay_sha256=hashlib.sha256((R/'RESULTS.json').read_bytes()).hexdigest()),indent=2))
