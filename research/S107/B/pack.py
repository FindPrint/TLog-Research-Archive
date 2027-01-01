import zipfile,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
names='README_FR.md SOURCE.md protocol.json GEL_PROTOCOL.sha256 study.py GEL.sha256 audit.py AUDIT_GEL.sha256 results.json audit.json run.log replay.log replay_verification.json audit.log fetch_source.py convert_local_csv.py test_csv.py csv_test.json requirements.txt figure.py S107_B_Hydraulique.svg pack.py'.split()
def sha(b):return hashlib.sha256(b).hexdigest()
(p/'SHA256SUMS.txt').write_text(''.join(f'{sha((p/n).read_bytes())}  {n}\n' for n in sorted(names)))
names += ['SHA256SUMS.txt']
out=p/'S107_B_Hydraulic_Condition_Public.zip'
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for name in sorted(names):
  info=zipfile.ZipInfo(name,(2027,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,(p/name).read_bytes())
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None and set(z.namelist())==set(names)
 assert all(z.read(n)==(p/n).read_bytes() for n in names)
print(out.name,len(names),out.stat().st_size,sha(out.read_bytes()))
