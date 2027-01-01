"""Deterministic allowlist archive, no pickle, individual data or source engine duplication."""
from pathlib import Path
import hashlib,zipfile
p=Path(__file__).resolve().parent
names=['README_FR.md','protocol.json','study.py','GEL.sha256','AUDIT_GEL.sha256','audit.py','descriptive.py','figure.py','requirements.txt','preheld_seal.json','calibration.json','results.json','audit.json','descriptive.json','field_atlas.json.gz','geometry_atlas.json.gz','pairs_atlas.json.gz','run.log','audit.log','replay.log','replay_verification.json','S106_B_trois_vues.svg','pack.py']+[f.relative_to(p).as_posix() for f in sorted((p/'worlds').rglob('*.json.gz'))]
assert len(names)==23+136 and len(set(names))==len(names)
sha=lambda b:hashlib.sha256(b).hexdigest()
d={n:(p/n).read_bytes() for n in names};d['SHA256SUMS.txt']=''.join(f'{sha(b)}  {n}\n' for n,b in sorted(d.items())).encode();(p/'SHA256SUMS.txt').write_bytes(d['SHA256SUMS.txt'])
zpath=p/'S106_B_Three_Views_Public.zip'
with zipfile.ZipFile(zpath,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for n,b in sorted(d.items()):
  info=zipfile.ZipInfo(n,(2027,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,b)
with zipfile.ZipFile(zpath) as z:assert z.testzip() is None and set(z.namelist())==set(d) and all(z.read(n)==b for n,b in d.items())
print(zpath.name,zpath.stat().st_size,sha(zpath.read_bytes()),len(d))
