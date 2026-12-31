import hashlib,zipfile
from pathlib import Path
p=Path(__file__).resolve().parent
names=['README.md','PROTOCOL_FR.md','SOURCE_FR.md','PREHELD.json','results.json','replay.json','audit.json','PROVENANCE_AGGREGATE.json','REPORT_FR.md','fetch.py','run.py','audit.py','provenance.py','summarize.py','package.py']
assert all((p/x).is_file() for x in names)
sha=lambda x:hashlib.sha256(x).hexdigest()
manifest=''.join(f'{sha((p/x).read_bytes())}  {x}\n' for x in sorted(names))
(p/'SHA256SUMS.txt').write_text(manifest);names+=['SHA256SUMS.txt']
z=p/'S97_D_External_EEG_Pilot_Public.zip'
with zipfile.ZipFile(z,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as f:
 for x in sorted(names):
  i=zipfile.ZipInfo(x,date_time=(2026,12,30,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED
  f.writestr(i,(p/x).read_bytes(),compresslevel=9)
with zipfile.ZipFile(z) as f:
 assert f.testzip() is None and sorted(f.namelist())==sorted(names)
 for x in names:assert f.read(x)==(p/x).read_bytes()
print(z,z.stat().st_size,sha(z.read_bytes()),len(names))
