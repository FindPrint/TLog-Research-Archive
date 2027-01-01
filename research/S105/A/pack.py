"""Allowlisted publication archive. No source records or individual metadata."""
from pathlib import Path
import hashlib,zipfile,json
HERE=Path(__file__).resolve().parent
FILES=['README_S105_A.md','protocol.json','GEL.sha256','requirements.txt',
       'decode_cves.py','convert_local_csv.py','fetch_metadata.py','qualify_metadata.py',
       'qualification.json','qualification_replay.json','test_csv.py','csv_test.json',
       'SYNTHETIC_example.csv','audit.py','audit.json','pack.py']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
lines=''.join(sha(HERE/name)+'  '+name+'\n' for name in FILES)
(HERE/'SHA256SUMS.txt').write_text(lines,encoding='utf8')
zpath=HERE/'S105_A_CVES_Qualification_Public.zip'
with zipfile.ZipFile(zpath,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for name in sorted(FILES+['SHA256SUMS.txt']):
        x=zipfile.ZipInfo(name,date_time=(2027,1,1,0,0,0));x.compress_type=zipfile.ZIP_DEFLATED
        z.writestr(x,(HERE/name).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(zpath) as z:
    assert z.testzip() is None
    assert set(z.namelist())==set(FILES+['SHA256SUMS.txt'])
    assert all(hashlib.sha256(z.read(name)).hexdigest()==sha(HERE/name) for name in FILES)
print(zpath.name, len(FILES), zpath.stat().st_size, sha(zpath))
