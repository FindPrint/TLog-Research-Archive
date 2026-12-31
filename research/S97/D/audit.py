import json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x.read_bytes()).hexdigest()
r=json.loads((p/'results.json').read_text())
a=json.loads((p/'PREHELD.json').read_text());assert r['freeze']==a
n=1
for k,f in [('protocol','PROTOCOL_FR.md'),('fetch','fetch.py'),('script','run.py')]:
 assert a[k]==sha(p/f); n+=1
assert (p/'results.json').read_bytes()==(p/'replay.json').read_bytes();n+=1
for model,v in r['transfers'].items():
 assert v['gates_total']==10 and v['gates_pass']==sum(x['pass_gate'] for x in v['contrasts'].values());n+=2
 for k,s in v['scores'].items():
  assert 0<=s['Brier']<=1 and 0<=s['coverage']<=1 and 0<=s['error']<=r['held']['trials'];n+=3
  if s['risk'] is not None:assert 0<=s['risk']<=1;n+=1
 for x in v['contrasts'].values():
  assert x['ci99'][0]<=x['ci99'][1] and -1<=x['gain']<=1;n+=2
  assert x['pass_gate']==(r['held']['groups_qualified']>=4 and x['gain']>=.01 and x['ci99'][0]>0);n+=1
assert r['held']['batteries']==3*r['held']['trials'];n+=1
assert r['held']['groups_qualified']<=4;n+=1
(p/'audit.json').write_text(json.dumps(dict(checks=n,exact_replay=True,results_sha256=sha(p/'results.json'),individual_data_exported=False),sort_keys=True)+'\n')
print(n)
