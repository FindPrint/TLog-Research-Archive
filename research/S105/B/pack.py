"""Deterministic allowlisted synthetic publication archive."""
from pathlib import Path
import hashlib,zipfile
H=Path(__file__).resolve().parent
FILES=['README_FR.md','protocol.json','GEL.sha256','s105b.py','s105b_r1.py','R1.patch','finalize_r1.py','INCIDENT.md','run.log','resume.log','replay.log','model_preheld_seal.json','calibration.json','results.json','resume_verification.json','replay_verification.json','audit.py','audit.json','requirements.txt','field_atlas.json.gz','oriented_pair_atlas.json.gz','figure.py','S105_B_observabilite.svg','pack.py']
FILES+=sorted(str(p.relative_to(H)) for p in (H/'worlds').glob('*/*.json.gz'))
assert len(FILES)==196
assert len(set(FILES))==len(FILES)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
(H/'SHA256SUMS.txt').write_text(''.join(f'{sha(H/p)}  {p}\n' for p in sorted(FILES)))
out=H/'S105_B_Multiflux_Orientation_Public.zip'
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for p in sorted(FILES+['SHA256SUMS.txt']):
        zi=zipfile.ZipInfo(p,date_time=(2027,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED
        zi.external_attr=0o644<<16
        z.writestr(zi,(H/p).read_bytes(),compresslevel=9)
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    assert set(z.namelist())==set(FILES+['SHA256SUMS.txt'])
    for p in FILES:
        assert hashlib.sha256(z.read(p)).hexdigest()==sha(H/p)
print(out.name,out.stat().st_size,sha(out),len(FILES),'payloads and manifest')
