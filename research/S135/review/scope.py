"""Verify S135 archive manifests and local payloads, forbid raw source D."""
import sys,hashlib,json,zipfile
from pathlib import Path,PurePosixPath
root=Path(sys.argv[1]);out=Path(sys.argv[2]);checks=0;results=[]
def h(b):return hashlib.sha256(b).hexdigest()
def ck(v,k):
 global checks
 assert v,k
 checks+=1
D_ALLOW={'README_D.md','SHA256SUMS','analyse.py','audit.json','compare.py','comparison.json','fetch.py','implementation_note.json','protocol.json','results.json','source.json','source_audit.json','source_audit.py'}
for letter in sys.argv[3:] or 'ABCD':
 base=root/letter
 for fn in sorted(base.glob('*.zip')):
  private='private' in fn.name.lower()
  with zipfile.ZipFile(fn) as z:
   ns=z.namelist();names=set(ns);ck(len(names)==len(ns),fn)
   ck(z.testzip() is None,fn)
   payload={n:z.read(n) for n in ns}
   for n in ns:
    p=PurePosixPath(n);ck(not p.is_absolute() and '..' not in p.parts and '\\' not in n and not n.endswith('/'),n)
   if letter=='D':
    ck(names==D_ALLOW,(letter,names))
    for n in ns:ck(payload[n]==(base/('private' if private else 'public')/n).read_bytes(),n)
    # Individual rows not distributed, D only exact whitelist aggregate JSON + scripts.
    result=json.loads(payload['results.json']);ck('metrics' in result and 'counts' in result and 'records' not in result,n)
   else:
    for n,b in payload.items():
     local=base/n
     if not local.is_file():
      local=base/('private' if private else 'public')/n
     if not local.is_file() and 'TLog_V3_6_7_Universel_Candidate.py' in n:
      ck(h(b)=='37e1e3f994c8669755e35a45e5e4403d613b62eff2f39d0cc3f791f1be388e75',n)
     elif local.is_file():
      ck(local.read_bytes()==b,n)
     else:
      ck(PurePosixPath(n).name in ("ARCHIVE_SHA256SUMS.txt","SHA256SUMS.txt","SHA256SUMS","MANIFEST.sha256","SHA256SUMS_PRIVATE"),("unmapped archive member",n))
   manifests=[]; covered=set(); manifest_names=set()
   for n,b in payload.items():
    if PurePosixPath(n).name not in ('SHA256SUMS','SHA256SUMS.txt','ARCHIVE_SHA256SUMS.txt','MANIFEST.sha256','SHA256SUMS_PRIVATE'):continue
    prefix=PurePosixPath(n).parent
    files=[]
    for row in b.decode().splitlines():
     if not row.strip():continue
     digest,path=row.split(maxsplit=1);path=path.strip().lstrip('*');candidate=(prefix/path).as_posix()
     ck(candidate in payload,(n,candidate));ck(h(payload[candidate])==digest,(n,candidate))
     files.append(candidate)
    ck(len(files)==len(set(files)),n)
    if prefix==PurePosixPath('.'):
     ck(set(files)==names-{n},n)
    covered.update(files);manifest_names.add(n)
    manifests.append({'member':n,'covered':len(files)})
   ck(bool(manifests),fn)
   ck(names-manifest_names <= covered,("manifest union incomplete",fn,names-manifest_names-covered))
   results.append({'letter':letter,'archive':fn.name,'private':private,'bytes':fn.stat().st_size,'sha256':h(fn.read_bytes()),'members':len(ns),'manifests':manifests,'scope':'only whitelist aggregate/no source raw or individual outputs' if letter=='D' else 'synthetic experiment and source lineage'})
out.write_text(json.dumps({'assertions':checks,'archives':results},sort_keys=True,indent=2)+'\n')
print(checks,len(results))
