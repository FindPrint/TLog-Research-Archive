"""Read-only audit of final public evidence ZIPs A–E. No extraction or code execution."""
import hashlib,json,zipfile
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parents[1]
NAMES={'A':'A/S82_A_ScalarFlow_Calibration_Public.zip','B':'B/S82_B_Geometry_Flow_Public.zip','C':'C/S82_C_Physical_Dispersion_Public.zip','D':'D/S82_D_Multiscale_Observation_Public_R1.zip','E':'S82_E_Identifiability_Analytic.zip'}
R0='D/S82_D_Multiscale_Observation_Public.zip'

def sha(b):return hashlib.sha256(b).hexdigest()

def manifest(z,name,mapping=None):
    expected={}
    for line in z.read(name).decode().splitlines():
        d,n=line.split(maxsplit=1);n=n.lstrip('* ');n=(mapping or {}).get(n,n)
        assert n not in expected and sha(z.read(n))==d,(name,n)
        expected[n]=d
    return expected

def verify(file):
    p=ROOT/file
    with zipfile.ZipFile(p) as z:
        names=z.namelist();assert len(names)==len(set(names)) and z.testzip() is None
        for n in names:
            q=PurePosixPath(n);assert not q.is_absolute() and '..' not in q.parts and '\\' not in n
            assert not n.startswith('raw_') and not n.endswith(('.dat','.ipynb','.pdf'))
        expected=manifest(z,'MANIFEST.sha256');assert set(expected)==set(names)-{'MANIFEST.sha256'}
        res=dict(path=file,bytes=p.stat().st_size,sha256=sha(p.read_bytes()),entries=len(names),payload_hashes=len(expected),crc='PASS',manifest='PASS')
    return res

if __name__=='__main__':
    results={k:verify(v) for k,v in NAMES.items()}
    mapping={'REPORT_S82_D.md':'REPORT_S82_D_R0.md','REPLAY.md':'REPLAY_R0.md','MANIFEST.sha256':'MANIFEST_R0.sha256'}
    with zipfile.ZipFile(ROOT/NAMES['D']) as r1:
        oldhash=manifest(r1,'MANIFEST_R0.sha256',mapping);assert len(oldhash)==34
        mapped={'r0_payload_hashes_preserved':len(oldhash),'mapping':mapping,'r0_manifest_sha256':sha(r1.read('MANIFEST_R0.sha256'))}
        # Original R0 local ZIP is available during review; users need not download it to verify the mapped hashes.
        original=ROOT/R0
        if original.exists():
            with zipfile.ZipFile(original) as old:
                assert old.testzip() is None;orig_manifest=manifest(old,'MANIFEST.sha256');assert len(orig_manifest)==34
                for n in old.namelist():assert old.read(n)==r1.read(mapping.get(n,n)),n
                mapped.update(original_zip_verified=True,original_zip_sha256=sha(original.read_bytes()),original_zip_entries=len(old.namelist()),all_original_entries_preserved=len(old.namelist()))
    print(json.dumps(dict(archives=results,public_archives=5,total_entries=sum(r['entries'] for r in results.values()),total_payload_hashes=sum(r['payload_hashes'] for r in results.values()),R0_to_R1=mapped),sort_keys=True,indent=2)+'\n',end='')
