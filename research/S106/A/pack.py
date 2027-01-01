from pathlib import Path
import hashlib,zipfile
R=Path(__file__).resolve().parent
names=['README_FR.md','protocol.json','study.py','GEL.sha256','TRAIN_seal.json','train.json','calibration.json','held_rows.json','stress_rows.json','results.json','audit.py','AUDIT_GEL.sha256','audit.json','replay.json','figure.py','S106_A_atlas.svg','S106_A_atlas.png','environment.txt','train.log','held.log','pack.py']
def sha(b):return hashlib.sha256(b).hexdigest()
(R/'SHA256SUMS.txt').write_text(''.join(f'{sha((R/n).read_bytes())}  {n}\n' for n in sorted(names)))
names+=['SHA256SUMS.txt'];out=R/'S106_A_Unordered_Geometry_Atlas_Public.zip'
with zipfile.ZipFile(out,'w') as z:
 for n in sorted(names):
  info=zipfile.ZipInfo(n,(2027,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,(R/n).read_bytes(),compresslevel=9)
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None and set(z.namelist())==set(names)
 assert all(z.read(n)==(R/n).read_bytes() for n in names)
print(out.name,out.stat().st_size,len(names),sha(out.read_bytes()))
