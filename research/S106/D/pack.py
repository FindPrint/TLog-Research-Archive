"""Package the explicit public evidence allowlist, never the local source directory."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import hashlib
HERE=Path(__file__).resolve().parent
FILES=(
    'README_S106_D.md','protocol.json','GEL.sha256','fetch_metadata.py',
    'qualify_metadata.py','qualification.json','qualification_replay.json',
    'decode_diabetes.py','convert_local_csv.py','test_csv.py',
    'csv_test.json','csv_test_replay.json','SYNTHETIC_example.csv','audit.py','audit.json',
    'requirements.txt','environment.txt','replay_verification.json','pack.py',
)
def sha(data):return hashlib.sha256(data).hexdigest()
manifest=''.join(f'{sha((HERE/name).read_bytes())}  {name}\n' for name in sorted(FILES))
(HERE/'SHA256SUMS.txt').write_text(manifest)
out=HERE/'S106_D_GE71_Active_Qualification_Public.zip'
assert not any('/' in x or x.endswith('.hea') or x.endswith('.dat') for x in FILES)
with ZipFile(out,'w',compression=ZIP_DEFLATED,compresslevel=9) as z:
    for name in sorted((*FILES,'SHA256SUMS.txt')):
        info=ZipInfo(name,date_time=(2027,1,1,0,0,0));info.compress_type=ZIP_DEFLATED;info.external_attr=0o100644<<16
        z.writestr(info,(HERE/name).read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=9)
with ZipFile(out) as z:
    assert z.testzip() is None
    assert set(z.namelist())==set(FILES)|{'SHA256SUMS.txt'} and len(z.namelist())==len(FILES)+1
    assert all(z.read(name)==(HERE/name).read_bytes() for name in z.namelist())
    assert all(sha(z.read(name))==digest for digest,name in [line.split('  ',1) for line in manifest.splitlines()])
print(out.name,out.stat().st_size,sha(out.read_bytes()),len(FILES)+1)
