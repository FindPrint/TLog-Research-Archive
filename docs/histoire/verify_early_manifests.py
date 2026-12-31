import urllib.request,io,zipfile,concurrent.futures,json,hashlib,pathlib
P=pathlib.Path(__file__).resolve().parent
r=json.loads((P/'HISTORICAL_ARCHIVE_CHECKS.json').read_text())['checks']
paths=[x for x in r if x.startswith(('Historique','Campagnes_'))]
raw='https://raw.githubusercontent.com/FindPrint/TLog-Research-Archive/efae97b02e8db79891c33d49a8e00188cff0c6e1/'
sha=lambda d:hashlib.sha256(d).hexdigest()
def f(n):
 with urllib.request.urlopen(urllib.request.Request(raw+n,headers={'User-Agent':'TLog-history-audit'}),timeout=60) as q:b=q.read()
 assert sha(b)==r[n]['sha256']
 with zipfile.ZipFile(io.BytesIO(b)) as z:
  assert z.testzip() is None
  internal=z.read('MANIFEST_PUBLIC.sha256')
  m={l.split('  ',1)[1]:l.split('  ',1)[0] for l in internal.decode().splitlines()}
  files=set(z.namelist())-{'MANIFEST_PUBLIC.sha256'}
  assert files==set(m)
  for x,h in m.items():assert sha(z.read(x))==h
 print(n,len(m),'PASS',flush=True)
 return n,{'outer_sha256':sha(b),'internal_manifest_sha256':sha(internal),'member_sha256_count':len(m),'all_members_verified':True}
with concurrent.futures.ThreadPoolExecutor(3) as pool:d=dict(pool.map(f,paths))
(P/'EARLY_MANIFESTS.json').write_text(json.dumps(d,indent=2))
print(sum(v['member_sha256_count'] for v in d.values()),'member hashes verified')
