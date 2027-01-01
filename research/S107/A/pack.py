"""Deterministic publication allowlist. No serialized estimator model, no real data."""
import hashlib,zipfile
from pathlib import Path
p=Path(__file__).resolve().parent
names=['README_FR.md','protocol.json','study.py','GEL.sha256','AUDIT_GEL.sha256','audit.py','summary.py','descriptive.py','descriptive.json','figure.py','requirements.txt','preheld_seal.json','calibration.json','results.json','audit.json','summary.json','run.log','audit.log','replay.log','replay_verification.json','S107_A_ablations.svg','S107_A_ablations.png','field_atlas.json.gz','geometry_atlas.json.gz','pairs_atlas.json.gz','pack.py']
names += [x.relative_to(p).as_posix() for x in sorted((p/'worlds').glob('*/*.json.gz'))]
assert len(names)==len(set(names)), names
h=lambda b:hashlib.sha256(b).hexdigest()
manifest=''.join(f'{h((p/n).read_bytes())}  {n}\n' for n in sorted(names))
(p/'SHA256SUMS.txt').write_text(manifest)
names+=['SHA256SUMS.txt']
zpath=p/'S107_A_Geometric_Ablations_Public.zip'
with zipfile.ZipFile(zpath,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as z:
    for n in sorted(names):
        info=zipfile.ZipInfo(n,(2027,1,1,0,0,0)); info.compress_type=zipfile.ZIP_DEFLATED; z.writestr(info,(p/n).read_bytes())
with zipfile.ZipFile(zpath) as z:
    assert z.testzip() is None and set(z.namelist())==set(names) and all(z.read(n)==(p/n).read_bytes() for n in names)
print(f'{zpath.name} {zpath.stat().st_size} bytes {len(names)} entries SHA-256 {h(zpath.read_bytes())}')
