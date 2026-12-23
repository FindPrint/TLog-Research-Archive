"""Verify published local files and archive contents (standard library only)."""
import hashlib,pathlib,zipfile
R=pathlib.Path(__file__).resolve().parent
def parse(raw):
 rows={}
 for l in raw.decode('utf-8').splitlines():
  if not l.strip():continue
  h,n=l.split('  ',1)
  p=pathlib.PurePosixPath(n)
  assert len(h)==64 and not p.is_absolute() and '..' not in p.parts and n not in rows,n
  rows[n]=h
 return rows
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
m=parse((R/'MANIFEST_PUBLICATION.sha256').read_bytes())
total=0
for n,h in m.items():
 p=R/n
 assert sha(p)==h,n
 if p.suffix=='.zip':
  with zipfile.ZipFile(p)as z:
   assert z.testzip()is None and len(z.namelist())==len(set(z.namelist())),n
   q=parse(z.read('MANIFEST_PUBLIC.sha256'))
   assert set(q)==set(z.namelist())-{'MANIFEST_PUBLIC.sha256'},n
   for k,w in q.items(): assert hashlib.sha256(z.read(k)).hexdigest()==w,(n,k)
   total+=len(q)
print(f'PASS: {len(m)} public files, {total} archive entries, SHA-256 and CRC verified.')
