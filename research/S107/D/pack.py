"""Public aggregate allowlist. Human files never included."""
from pathlib import Path
import zipfile,hashlib
p=Path(__file__).resolve().parent
names='README_FR.md protocol.json protocol_R1.json GEL.sha256 GEL_R1.sha256 AUDIT_GEL.sha256 SCHEDULING.sha256 PREHELD.sha256 qualification.json fetch.py study.py prepare_stream.py convert_local_csv.py test_decoder.py decoder_test.json SYNTHETIC_example.csv preheld_seal.json results.json audit.py audit.json replay.json requirements.txt environment.txt plot.py S107_D_scores.svg S107_D_scores.png pack.py'.split()
assert all((p/n).is_file() and not (p/n).is_symlink() for n in names)
sha=lambda b:hashlib.sha256(b).hexdigest()
manifest=''.join(f'{sha((p/n).read_bytes())}  {n}\n' for n in sorted(names))
(p/'SHA256SUMS.txt').write_text(manifest);names+=['SHA256SUMS.txt']
target=p/'S107_D_PPG_Task_Classification_Public.zip'
with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as z:
    for name in sorted(names):
        i=zipfile.ZipInfo(name,(2027,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,(p/name).read_bytes())
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None and set(z.namelist())==set(names)
    for name in names:assert z.read(name)==(p/name).read_bytes()
print(target.name,target.stat().st_size,sha(target.read_bytes()),len(names))
