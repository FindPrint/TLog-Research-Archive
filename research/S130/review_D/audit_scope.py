"""Verify D public/private ZIPs exactly against authorized aggregate allowlist."""
import argparse, csv, hashlib, io, json, zipfile
from pathlib import Path
PUBLIC=set('CORE.sha256 GEL.sha256 PROTOCOL.md README_S130_D_FR.md SELECTION.sha256 SHA256SUMS.txt aggregate_scores.csv audit.json audit.py fetch_digests.py fetch_source.py replay_verification.json results.json results_R0.json selection.json source_digests.json study.py study_R0.py'.split())
EXTRA=set('audit_R1.json audit_replay.json results_R1.json results_replay.json'.split())
def sha(b):return hashlib.sha256(b).hexdigest()
def manifest(z,name,prefix=''):
    rows={}
    for line in z.read(name).decode().splitlines():
        h,path=line.split(maxsplit=1);p=prefix+path.strip()
        assert p not in rows and h==sha(z.read(p));rows[p]=h
    expected={n for n in z.namelist() if n.startswith(prefix) and n!=name}
    assert set(rows)==expected
    return len(rows)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--D',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();out={}
    for kind,expected in [('Public',PUBLIC),('Backup',{'public/'+p for p in PUBLIC}|{'aggregates/'+p for p in EXTRA}|{'SHA256SUMS.txt'})]:
        path=a.D/f'S130_D_Real_Mouse_Recovery_{kind}.zip'
        with zipfile.ZipFile(path) as z:
            names=z.namelist();assert z.testzip() is None and len(names)==len(set(names)) and set(names)==expected
            count=manifest(z,'SHA256SUMS.txt')
            if kind=='Backup':assert manifest(z,'public/SHA256SUMS.txt','public/')==17
            for n in names:
                if kind=='Public':local=a.D/'public'/n
                elif n.startswith('public/'):local=a.D/n
                elif n.startswith('aggregates/'):local=a.D/'private'/Path(n).name
                else:continue
                assert z.read(n)==local.read_bytes()
            pre='' if kind=='Public' else 'public/'
            # Aggregate exports have no per-subject target, raw measurements or prediction rows.
            for nm in ('results.json','results_R0.json'):
                r=json.loads(z.read(pre+nm));assert set(r)=={'scope','source_proof','qualification','sweeps','batteries','slots','field_status','comparison'}
                assert set(r['comparison'])=={'status','TRAIN','HELD','MAE_mV','columns','gate_descriptive'}
                assert len(r['source_proof'])==13 and all(set(q)=={'index','bytes','sha256'} for q in r['source_proof'])
            tab=list(csv.DictReader(io.StringIO(z.read(pre+'aggregate_scores.csv').decode())))
            assert len(tab)==6 and all(set(r)=={'mode','held_donors','mean_absolute_error_mV'} and r['held_donors']=='3' for r in tab)
            sel=json.loads(z.read(pre+'selection.json'));assert len(sel['files'])==13 and all(set(q)=={'index','split','asset_id','blob','zarr','path','size','created','modified'} for q in sel['files'])
            assert len(json.loads(z.read(pre+'source_digests.json')))==13
            out[kind]=dict(sha256=sha(path.read_bytes()),bytes=path.stat().st_size,members=len(names),manifest=count,crc='PASS',raw_individual_outputs_excluded=True,source_metadata_only=True)
    a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
