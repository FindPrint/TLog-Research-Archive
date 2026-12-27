import json,hashlib,zipfile,math
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
p=Path(__file__).resolve().parents[1]/'C_cadence'
z=zipfile.ZipFile(p/'S72_C_Cadence_Memory_Public.zip')
assert z.testzip() is None
manifest=z.read('MANIFEST.sha256').decode().splitlines()
for line in manifest:
 h,n=line.split(maxsplit=1)
 assert hashlib.sha256(z.read(n)).hexdigest()==h
m=[[2,3,1],[1,2,3],[3,1,2]]
mt=list(map(list,zip(*m)));m0=[[2]*3 for i in range(3)]
def mul(a,b):return [[sum(x*y for x,y in zip(r,c)) for c in zip(*b)] for r in a]
def power(a,s):
 r=[[int(i==j) for j in range(3)] for i in range(3)]
 for _ in range(s):r=mul(r,a)
 return r
assert power(m,2)==power(mt,2)
held=json.loads(z.read('HELD.json')); oracle=json.loads(z.read('ORACLE_EXACT.json')); aliases=json.loads(z.read('ALIAS.json'))
idx={}
for d in held['direction']:
 for v in d['views']:
  idx[(d['id'],v['mode'],v['s'],v['phase'])]=v['counts']
def exact(ct,s):
 scores=[math.prod(power(a,s)[i][j]**ct[i][j] for i in range(3) for j in range(3)) for a in (m,mt,m0)]
 return [F(x,sum(scores)) for x in scores]
assert len(oracle['rows'])==576
for r in oracle['rows']:
 ct=idx[(r['id'],r['mode'],r['s'],r['phase'])]
 assert exact(ct,r['s'])==[F(x) for x in r['rational']]
for a in aliases:
 assert a['arms'][0][::2]==a['arms'][1][::2]==a['ends']
 ct=[[0]*3 for i in range(3)]
 for x,y in zip(a['ends'],a['ends'][1:]):ct[x][y]+=1
 assert ct==a['counts'] and exact(ct,2)==[F(x) for x in a['oracle_rational']]
 assert exact(ct,2)[0]==exact(ct,2)[1]
 for v in a['predictions'].values():
  assert v['posterior'][0]==v['posterior'][1]
  assert v['forced_binary_errors']==1
assert len(aliases)==12
results=json.loads(z.read('RESULTS.json'))
fixed_d=0
for r in results['factors']:
 assert (r['T']>0)==(r['T_mult_n']>0) and (r['T']<0)==(r['T_mult_n']<0)
 assert abs((r['T_mult_n']-r['T'])-(r['d']-r['r'])*math.log(r['q']))<1e-10
 fixed_d+=1
out={'archive_hash':hashlib.sha256((p/'S72_C_Cadence_Memory_Public.zip').read_bytes()).hexdigest(),'archive_manifest_entries':len(manifest),'exact_oracle_rows':len(oracle['rows']),'exact_alias_pairs':len(aliases),'fixed_d_checks':fixed_d,'scope':'independent integer arithmetic and artifact integrity only, not a refit or physical validation'}
print(json.dumps(out,indent=2))
