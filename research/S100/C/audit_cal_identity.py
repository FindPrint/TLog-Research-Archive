import hashlib,json,subprocess,sys
from pathlib import Path
P=Path(__file__).resolve().parent
def read(n):return json.loads((P/n).read_text())
for n in ['CAL_ONLY_FREEZE.sha256','IDENTITY_FREEZE.sha256','TABLES.sha256']:
    for l in (P/n).read_text().splitlines():
        h,f=l.split('  ');assert hashlib.sha256((P/f).read_bytes()).hexdigest()==h
a=read('CAL_ONLY_RESULTS.json');b=read('RESULTS.json')
p0=read('CAL_ONLY_PRED.json');p1=read('PRED.json')
checks=0
for t in a:
    assert a[t]['sets']['CAL']==b[t]['sets']['CAL'];checks+=1
    assert p0[t]['CAL']==p1[t]['CAL'];checks+=1
subprocess.run([sys.executable,str(P/'identity.py')],check=True,cwd=P)
i=(P/'IDENTITY_RESULTS.json').read_bytes()
subprocess.run([sys.executable,str(P/'identity.py')],check=True,cwd=P)
assert (P/'IDENTITY_RESULTS.json').read_bytes()==i
check={'cal_scores_predictions_exact':checks,'identity_replay_sha256':hashlib.sha256(i).hexdigest(),'identity_exact_replay':True}
(P/'AUDIT_CAL_IDENTITY.json').write_text(json.dumps(check,indent=2,sort_keys=True)+'\n')
