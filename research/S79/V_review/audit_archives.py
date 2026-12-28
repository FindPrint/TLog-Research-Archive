"""Audit S79 public evidence manifests, CRC, nested pre-reserve A and D raw exclusion."""
from common_audit import audit_zip,sha
import argparse,json,zipfile,io
from pathlib import Path,PurePosixPath
def extra(p):
    result=audit_zip(p)
    with zipfile.ZipFile(p) as z:
        names=z.namelist()
        if p.name.startswith('S79_D_'):
            assert all(PurePosixPath(n).suffix.lower() not in ('.mat','.pdf','.html','.csv','.npz','.npy','.7z','.zip','.rar','.tar','.gz','.wav') and 'raw' not in PurePosixPath(n).parts for n in names)
            # Explicit check raw trace keys are not serialized as arrays.
            for n in ('DEV.json','HELD.json'):
                data=json.loads(z.read(n))
                for r in data:
                    assert set(r)=={'index','state','target','windows'}
                    for w,d in r['windows'].items():
                        assert set(d)=={'force_sha256','sensors'}
                        for c,rec in d['sensors'].items():
                            assert set(rec)=={'rich','f3','sha256'}
                            assert len(rec['rich'])==81 and len(rec['f3']['fields'])==29
            result['third_party_raw_excluded']=True
        if p.name.startswith('S79_A_'):
            n=[n for n in names if n.endswith('PREHELD_LZMA.zip')];assert len(n)==1
            with zipfile.ZipFile(io.BytesIO(z.read(n[0]))) as ZZ:
                assert ZZ.testzip() is None
                result['nested_prefit_archive_crc']='PASS'
    return result
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('archives',nargs='+',type=Path);q=ap.parse_args()
    print(json.dumps([extra(p) for p in q.archives],indent=2,sort_keys=True))
