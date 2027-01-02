"""Read-only audit of exported synthetic B measurements/predictions; no fitting."""
import json,math,hashlib,sys
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
P=Path(__file__).resolve().parents[2]/'B';p=P/'private';a=P/'public'
raw=np.load(p/'raw.npz',allow_pickle=False)
rows=json.loads((p/'measurements.json').read_text())
pred=json.loads((p/'predictions.json').read_text())
agg=json.loads((a/'aggregate.json').read_text())
summary=json.loads((a/'measurement_summary.json').read_text())
tests=0
def ck(b):
 global tests
 assert b
 tests+=1
def eq(x,y):
 ck((x is None and y is None) or (x is not None and y is not None and abs(x-y)<2e-14))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
ck(sha(p/'raw.npz')==summary['raw_sha256']);ck(sha(p/'measurements.json')==summary['measurement_sha256']==agg['measure_sha256'])
ck(sha(a/'PROTOCOL_S136_B_FR.md')==summary['protocol_sha256'])
GR=defaultdict(list)
for i,g in enumerate(raw['group']):GR[int(g)].append(i)
ck(len(GR)==128 and len(raw['group'])==256)
ck(Counter((raw['split'][v[0]],raw['family'][v[0]]) for v in GR.values())=={(sp,f):8 for sp in ('DEV','CAL','HELD','TRANSFER') for f in range(4)})
# Each independent group's two observed worlds; exact cached support key counting.
cache=defaultdict(set);sig=defaultdict(dict);fields=Counter();battery=Counter()
for r in rows:
 i=r['record'];t=r['time'];g=r['group'];ck(i in GR[g]);ck(t in (191,383));ck(r['split']==raw['split'][i] and r['context']==raw['context'][i] and r['label']==raw['label'][i]);ck(set(r['views'])=={'64','128','192'})
 for n,v in r['views'].items():
  ck(len(v['fields'])==29 and set(v['fields'])==set(agg['families']))
  x=raw['observed'][i,t-int(n)+1:t+1]
  cache[g].add((x.tobytes(),r['resolution'] or None,r['dt']))
  battery['|'.join([r['split'],r['context'],n,v['status']])]+=1
  for k,f in v['fields'].items():
   ck(f['class']==agg['families'][k])
   fields['|'.join([r['split'],r['context'],n,k,f['status']])]+=1
  sig[i][t,n]=v['fields']
ck(battery==summary['battery_status']);ck(fields==summary['field_status']);ck(sum(len(v) for v in cache.values())==summary['actual_f3_calls']==1128);ck(sum(battery.values())==1536);ck(sum(fields.values())==44544)
# Sign direction independently reconstructed with the stated numerical resolution.
signs={}
AV={'AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY'}
contexts=('THERMAL','PERIODIC','COMPLEX','ARTIFACT')
for i in range(len(raw['group'])):
 sp=str(raw['split'][i]);c=str(raw['context'][i]);label=int(raw['label'][i])
 if sp not in ('HELD','TRANSFER'): continue
 cnt,opp=Counter(),0
 for n in ('64','128','192'):
  d=Counter()
  for k in agg['families']:
   q,w=sig[i][191,n][k],sig[i][383,n][k]
   x=q['value'] if q['status'] in AV else None;y=w['value'] if w['status'] in AV else None
   if not isinstance(x,(int,float)) or not isinstance(y,(int,float)):d['NA']+=1;continue
   threshold=32*max(math.ulp(x),math.ulp(y))
   d[str(1 if y-x>threshold else -1 if x-y>threshold else 0)]+=1
  cnt+=d;opp+=d['1']*d['-1']
 key=f'{sp}|{c}|{label}'
 s=signs.setdefault(key,{'directions':Counter(),'opposed_pairs':0});s['directions']+=cnt;s['opposed_pairs']+=opp
ck(signs==agg['signs'])
# All model score rows, cal choices and 75% selective-risk metrics, no refit.
y=[int(v) for v in raw['label']]; pp=pred['predictions']
ck(len(pp)==82 and agg['fits']==78)
splits=['DEV','CAL','HELD','TRANSFER'];sp={s:[i for i,v in enumerate(raw['split']) if v==s] for s in splits};CAL=sp['CAL'];HELD=sp['HELD']
def score(ix,p):
 return math.fsum((p[i]-y[i])**2 for i in ix)/len(ix)
def verify(ix,p,q):
 if not ix:ck(q is None);return
 ck(q['n']==len(ix));eq(q['brier'],score(ix,p));eq(q['accuracy'],sum((p[i]>=.5)==y[i] for i in ix)/len(ix))
for key,pr in pp.items():
 ck(len(pr)==len(y));ck(all(math.isfinite(v) and 0<=v<=1 for v in pr));thr=sorted(abs(pr[i]-.5) for i in CAL)[len(CAL)//4]
 for s,ids in sp.items():
  d=agg['diagnostics'][key][s]
  verify(ids,pr,d['overall']);eq(thr,d['threshold'])
  accepted=[i for i in ids if abs(pr[i]-.5)>=thr]
  eq(d['coverage'],len(accepted)/len(ids));verify(accepted,pr,d['accepted'])
  take=sorted(ids,key=lambda i:-abs(pr[i]-.5))[:3*len(ids)//4];verify(take,pr,d['exact75_descriptive'])
  for c in contexts:verify([i for i in ids if raw['context'][i]==c],pr,d['contexts'][c])
  for stress in set(raw['stress'][ids]):
   verify([i for i in ids if raw['stress'][i]==stress],pr,d['stress'][stress])
for m in ('LR','ET'):
 sels=agg['selection'][m];pool=['BASE','C2','C6','C2+C6','29','SIGN26']
 ck(sels['global']==min(pool,key=lambda k:score(CAL,pp[m+':'+k])))
 for c in contexts:
  ids=[i for i in CAL if raw['context'][i]==c]
  ck(sels['context'][c]==min(pool,key=lambda k:score(ids,pp[m+':'+k])))
 for i,c in enumerate(raw['context']):
  ck(pp[m+':SELECT'][i]==pp[m+':'+sels['context'][c]][i]);ck(pp[m+':GLOBAL'][i]==pp[m+':'+sels['global']][i])
aliases=[ii for ii in GR.values() if raw['stress'][ii[0]]=='ALIAS'];ck(len(aliases)==8)
for left,right in aliases:
 ck(np.array_equal(raw['observed'][left],raw['observed'][right]))
 ck(sig[left]==sig[right])
 for k in pp:ck(pp[k][left]==pp[k][right])
# Bootstrap, independently grouped (seeds and finite index resampling are protocol).
rng=np.random.default_rng(136991)
for m in ('LR','ET'):
 for nm in ('BASE','GLOBAL'):
  d=[(pp[m+':'+nm][i]-y[i])**2-(pp[m+':SELECT'][i]-y[i])**2 for i in range(len(y))]
  strata=[]
  for c in contexts:
   groups=[g for g,v in sorted(GR.items()) if raw['split'][v[0]]=='HELD' and raw['context'][v[0]]==c]
   ck(len(groups)==8);vals=[math.fsum(d[i] for i in GR[g])/2 for g in groups]
   ix=rng.integers(0,len(groups),size=(4000,len(groups)))
   strata.append([math.fsum(vals[i] for i in x)/len(x) for x in ix])
  totals=[math.fsum(w)/4 for w in zip(*strata)]
  ci=np.quantile(totals,[.00625,.99375]);q=agg['primary'][m+':'+nm];eq(q['gain'],math.fsum(d[i] for i in HELD)/len(HELD));eq(q['ci98.75'][0],ci[0]);eq(q['ci98.75'][1],ci[1]);ck(q['passes']==bool(ci[0]>0))
out={'checks':tests,'groups':len(GR),'alias_groups':len(aliases),'actual_f3_calls_recount':sum(len(v) for v in cache.values()),'primary_gates':agg['primary'],'scope':'Exported predictions, metadata, geometry support and aggregation; not independent model refitting.'}
Path(sys.argv[1]).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(out)
