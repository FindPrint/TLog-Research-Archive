"""Cross-check S131-A from frozen evidence; independent aggregate and anti-leak checks."""
import copy, hashlib, json, math, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent; A=ROOT.parent.parent/'A/public'
sys.path.insert(0,str(A))
import analyze
from collections import Counter, defaultdict
e=json.loads((A/'evidence.json').read_text());r=json.loads((A/'results.json').read_text())
ck=0
def check(ok):
 global ck
 assert ok
 ck+=1
def close(a,b):check(math.isclose(a,b,rel_tol=1e-11,abs_tol=1e-12))
check(len(e['groups'])==len(r['rows'])==432)
check(hashlib.sha256((A/'evidence.json').read_bytes()).hexdigest()==r['source_sha'])
by_id={g['id']:g for g in e['groups']};check(len(by_id)==432)
val=defaultdict(list);sign=defaultdict(Counter);coverage=defaultdict(Counter)
for row in r['rows']:
 g=by_id[row['id']];check(row['split']==g['split']);w=g['Q']['y']
 obs=[(w[i]+w[i+1])/2 for i in range(0,16,2)]
 met=row['fit']['metrology'];truth=g['truth']
 for m,v in row['fit']['predicted_log_M'].items():
  early=sum(abs(x-y) for x,y in zip(v[:4],obs[:4]))/4;late=sum(abs(x-y) for x,y in zip(v[4:],obs[4:]))/4
  close(early,row['loss'][m]['MAE_early']);close(late,row['loss'][m]['MAE_late']);val[row['split'],m].append(late)
 if met.get('sign') is not None:
  sign[row['split']]['cert']+=1;sg=-1 if truth['kmin']>0 else (1 if truth['s']>1e-12 else -1 if truth['s']< -1e-12 else 0)
  sign[row['split']]['wrong']+=int(sg!=met['sign'])
 for name, field in [('D','G'),('a','K'),('beta','W')]:
  interval=met.get(field,{}).get('interval');v=interval is not None and interval[0]<=truth[name]<=interval[1]
  check(v==row['coverage'][name]);coverage[row['split']][name]+=int(v)
 if 's_interval' in met:
  lo,hi=met['s_interval'];s=truth['s'];check((lo<=s<=hi)==row['coverage']['s'])
for (sp,m),v in val.items():close(sum(v)/len(v),r['summary'][sp]['model'][m]['MAE_late'])
for sp,v in r['summary'].items():
 check(v['certified']==sign[sp]['cert']);check(v['sign_errors']==sign[sp]['wrong'])
 for k in ('D','a','beta'):check(coverage[sp][k]==v['coverage'][k])
# Perturb both reserved Q and truth; no model fit output may change.
poisoned=0
for g in e['groups'][::9]:
 h=copy.deepcopy(g);h['truth']={'poison':'not an input'};h['Q']['y'][8:]=[1000.0+i for i in range(8)]
 check(analyze.fit(g)==analyze.fit(h));poisoned+=1
print(json.dumps({'assertions':ck,'poison_tests':poisoned,'groups':len(by_id),'scope':'Independent recalculation of recorded MAE, signs, coverage, and poison invariance; not an independent physical experiment.'},indent=2))
