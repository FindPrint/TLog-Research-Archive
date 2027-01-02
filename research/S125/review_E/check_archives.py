"""Review zip integrity and scope without extracting any raw source."""
import json,hashlib
from pathlib import Path,PurePosixPath
from zipfile import ZipFile
BASE=Path(__file__).resolve().parents[3]
def verify(p):
 with ZipFile(p) as z:
  names=z.namelist();assert len(names)==len(set(names));assert z.testzip() is None
  for n in names:
   pn=PurePosixPath(n);assert not pn.is_absolute() and '..' not in pn.parts
  manifests={}
  for n in names:
   if (n.endswith('SHA256SUMS.txt') or n=='ARCHIVE_SHA256SUMS') and 'REPLAY' not in n:
    rows=z.read(n).decode().splitlines();d={}
    for line in rows:
     h,f=line.split(maxsplit=1);f=f.strip().lstrip('*')
     name=str(PurePosixPath(n).parent/f)
     assert name in names,(name,n);assert hashlib.sha256(z.read(name)).hexdigest()==h;assert name not in d
     d[name]=h
    manifests[n]=len(d)
    if n in ('SHA256SUMS.txt','ARCHIVE_SHA256SUMS'):assert set(d)==set(names)-{n}
  assert manifests
  if 'Public' in p.name:
   assert all(not any(x in n.lower() for x in ['detailed','raw','source.zip','replay.csv','ledger.json','private/']) for n in names)
  return dict(path=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size,members=len(names),manifests=manifests,crc_ok=True)
if __name__=='__main__':
 import sys
 for p in map(Path,sys.argv[1:]): print(json.dumps(verify(p),sort_keys=True))
