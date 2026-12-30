"""Independent aggregate audit; no personal source content exported."""
import hashlib,json,math,sys,tarfile,gzip,collections
from pathlib import Path
H=Path(__file__).resolve().parent
R=json.loads((H/'results.json').read_text()); F=json.loads((H/'PREHELD.json').read_text()); checks=0
def chk(x):
 global checks
 assert x; checks+=1
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
chk(R['freeze']==F)
chk(sha(H/'run.py')==F['script']);chk(sha(H/'PROTOCOL_FR.md')==F['protocol'])
chk(sha(H/'results.json')==sha(H/'replay.json'))
groups=[]
with tarfile.open(H/'private/train.tar.gz') as t:
 names=[e.name for e in t if e.isfile() and e.name.endswith('.gz')]
 ids=sorted(set(x.split('/')[1] for x in names),key=lambda g:hashlib.sha256(('S96-C-20261230:'+g).encode()).hexdigest())
 groups=[set(ids[:10]),set(ids[10:14]),set(ids[14:])]
chk(len(names)==600);chk(len(ids)==20)
for i,j in [(0,1),(0,2),(1,2)]:chk(not groups[i]&groups[j])
for key,d,planned in [('DEV',F['dev'],10),('CAL',F['cal'],4),('HELD',R['held'],6)]:
 chk(d['groups_planned']==planned);chk(d['groups_qualified']==planned)
 chk(d['trials']==8*planned);chk(d['positive']==4*planned)
 chk(d['batteries']==3*d['trials']);chk(sum(d['field_statuses'].values())==29*d['batteries'])
 chk(len(set(k.split('|')[0] for k in d['field_statuses']))==29)
 chk(d['permutation_max']<1e-10)
for key,d in R['scores'].items():
 chk(0<=d['Brier']<=1);chk(0<=d['error']<=48);chk(0<=d['coverage']<=1)
 chk(d['risk'] is None or 0<=d['risk']<=1)
for k,v in R['contrasts'].items():
 lhs,rhs=k.split('->');right,model=rhs.split('|')
 mean=R['scores'][lhs+'|'+model]['Brier']-R['scores'][right+'|'+model]['Brier']
 chk(math.isclose(mean,v['gain'],abs_tol=1e-12));chk(v['ci99'][0]<=v['ci99'][1]);chk(v['pass_gate']==(v['gain']>=.01 and v['ci99'][0]>0))
chk(R['gates_pass']==sum(v['pass_gate'] for v in R['contrasts'].values()));chk(R['gates_total']==6)
out=dict(checks=checks,exact_replay=True,individual_data_in_results=False,results_sha=sha(H/'results.json'))
(H/'audit.json').write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n')
print(out)
