"""Read-only scope: archive member paths, manifests, known local bytes; no raw D output."""
from pathlib import Path,PurePosixPath
import hashlib,json,sys,re
from zipfile import ZipFile
P=Path(__file__).resolve().parents[2]
checks=0
def ck(v):
 global checks
 assert v
 checks+=1
def sha(b):return hashlib.sha256(b).hexdigest()
out=[]
for letter in 'ABCDE':
 d=P/letter;zs=sorted(d.glob('*.zip'))
 if not zs:continue
 ck(len(zs)==2)
 for f in zs:
  with ZipFile(f) as z:
   ck(z.testzip() is None);ns=z.namelist();ck(len(ns)==len(set(ns)));actual=set(ns);covered=set();manifests=[]
   for n in ns:
    p=PurePosixPath(n);ck(not p.is_absolute() and '..' not in p.parts and '__pycache__' not in p.parts and not n.endswith('/'));ck('source_local' not in p.parts)
    if p.name in ('SHA256SUMS','SHA256SUMS.txt','ARCHIVE_SHA256SUMS.txt','SHA256SUMS_PRIVATE'):
     listed=set();data=z.read(n).decode()
     for line in data.splitlines():
      h,leaf=line.split(maxsplit=1);leaf=leaf.lstrip('*');candidate=str(p.parent/PurePosixPath(leaf))
      if candidate not in actual: raise AssertionError((f.name,n,candidate))
      ck(h==sha(z.read(candidate)));ck(candidate not in listed);listed.add(candidate)
     covered|=listed;manifests.append({'member':n,'covered':len(listed)})
    else:
     # All non-manifest member files must match one known archived local path.
     candidates=[d/n,d/'public'/n,d/'private'/n]
     found=[t for t in candidates if t.is_file()]
     if not found:
      raise AssertionError((f.name,n,'no local source'))
     ck(any(sha(t.read_bytes())==sha(z.read(n)) for t in found))
   man_names={x['member'] for x in manifests}
   ck(actual-man_names<=covered)
   if letter=='D':
    # Explicit allowlist: no source data, row-level predictions, waveform exports.
    expected={x.name for x in (d/'public').iterdir() if x.is_file()}
    ck(set(ns)==expected);ck(all(n.endswith(('.py','.json','.md')) or n=='SHA256SUMS' for n in ns))
    ck(set(ns)=={'SHA256SUMS','README_D.md','analyse.py','audit.json','compare.py','comparison.json','diagnostic_D1.json','diagnostic_D1.py','fetch.py','pilot_choice.json','protocol.json','results.json','source.json','source_audit.json','source_audit.py'})
   out.append({'archive':f.name,'bytes':f.stat().st_size,'sha256':sha(f.read_bytes()),'members':len(ns),'manifests':manifests,'scope':'third-party source not included; aggregate/code/provenance only' if letter=='D' else 'synthetic and software evidence'})
Path(sys.argv[1]).write_text(json.dumps({'checks':checks,'archives':out},sort_keys=True,indent=2)+'\n');print('scope',checks,len(out))
