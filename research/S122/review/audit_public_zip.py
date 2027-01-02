"""Scope audit of consolidated S122 public archive; no extraction required."""
from pathlib import Path,PurePosixPath
from zipfile import ZipFile
from io import BytesIO
import argparse,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
SYNTHETIC={'A/private/raw_synthetic.npz','A/private/derived.json','B/private/paths.npz','C/private/DEV/rows.json','C/private/HELD/rows.json'}
BANNED=('.csv','.gz','.npz','.npy','.mat','.h5','.pkl','.pickle','.xml','.html','.zip','.rar','.7z')
def check_manifest(z):
    ns=z.namelist();assert len(ns)==len(set(ns)) and z.testzip() is None
    assert all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts for n in ns)
    mf=next(x for x in ('SHA256SUMS.txt','SHA256SUMS','ARCHIVE_SHA256SUMS') if x in ns)
    hashes={n:h for h,n in (line.split('  ',1) for line in z.read(mf).decode().splitlines() if line)}
    assert set(hashes)==set(ns)-{mf}
    assert all(hashlib.sha256(z.read(n)).hexdigest()==h for n,h in hashes.items())
    return ns,hashes
def strict_public(z,expected_D=None,synthetic_B=False):
    ns,hashes=check_manifest(z)
    if synthetic_B:
        allowed={'private/paths.npz':ROOT/'B/private/paths.npz','private/measurements.json':ROOT/'B/private/measurements.json'}
        for n in allowed:
            assert n in ns and z.read(n)==allowed[n].read_bytes(),n
        import numpy as np
        with np.load(BytesIO(z.read('private/paths.npz')),allow_pickle=False) as arr:assert set(arr.files)=={'X','noise','coarse','reflected'}
    else:allowed={}
    suspicious=[n for n in ns if n not in allowed and (n.lower().endswith(BANNED) or any(s in n.lower() for s in ('membrane_supp','raw_trajectory','/private/','mmc1.zip')))]
    assert not suspicious,suspicious
    assert not any(z.read(n).startswith(b'PK\x03\x04') for n in ns if n not in allowed)
    if expected_D is not None:assert set(ns)==set(expected_D),ns
    return {'members':len(ns),'manifest_matches':len(hashes)}
def audit(p,selection=None):
    sha=lambda b:hashlib.sha256(b).hexdigest()
    if selection is None:
        with ZipFile(p) as z:r=strict_public(z)
        return {'archive':p.name,'sha256':sha(p.read_bytes()),**r,'no_raw_third_party_binary':True}
    sel=json.loads(selection.read_text());mapping={**sel['public'],**sel['evidence_only']}
    # Root audit additions can be present outside selection map, but must match root files.
    unknown_allowed={'SHA256SUMS.txt'}
    D=json.loads((ROOT/'root/D_public_allowlist.json').read_text());Dset={x.removeprefix('D/public/') for x in D};DXset=set()
    dxfile=ROOT/'root/DX_public_allowlist.json'
    if dxfile.exists():DXset={x.removeprefix('DX/public/') for x in json.loads(dxfile.read_text())}
    nested={}
    for part in ('A','B','C','D','DX'):
        for x in (ROOT/part).glob('*Public.zip'):nested[f'{part}/{x.name}']=x
    with ZipFile(p) as z:
        ns,hashes=check_manifest(z);nested_checks={};d_names=[]
        assert SYNTHETIC<=set(ns)
        for n in ns:
            if n in unknown_allowed:continue
            b=z.read(n);src=mapping.get(n)
            if src is not None:
                source=ROOT/src
                assert source.is_file() and source.read_bytes()==b,n
            else:
                source=ROOT/'root'/n
                assert source.is_file() and source.read_bytes()==b,n
            if n in nested:
                assert b==nested[n].read_bytes()
                with ZipFile(BytesIO(b)) as sub:nested_checks[n]=strict_public(sub,Dset if n.startswith('D/') else DXset if n.startswith('DX/') else None,synthetic_B=n.startswith('B/'))
                continue
            if n in SYNTHETIC:
                assert src==n,n
                if n.endswith('.npz'):
                    import numpy as np
                    with np.load(BytesIO(b),allow_pickle=False) as array:
                        expect={'raw','columns'} if n.startswith('A/') else {'X','noise','coarse','reflected'}
                        assert set(array.files)==expect
                else:json.loads(b)
                continue
            assert not n.lower().endswith(BANNED) and not b.startswith(b'PK\x03\x04'),n
            assert '/private/' not in n,n
            if n.startswith('D/'):
                assert n.removeprefix('D/') in Dset,n
                d_names.append(n)
            if n.startswith('DX/'):
                assert n.removeprefix('DX/') in DXset,n
                d_names.append(n)
            assert not any(s in n.lower() for s in ('membrane_supp','raw_trajectory','mmc1.zip')),n
        assert set(nested_checks)==set(nested)
        assert set(d_names)=={'D/'+x for x in Dset}|{'DX/'+x for x in DXset}
        assert set(mapping)<=set(ns)
        return {'archive':p.name,'sha256':sha(p.read_bytes()),'members':len(ns),'manifest_matches':len(hashes),'D_members':sorted(d_names),'nested_checks':nested_checks,'synthetic_replay_files':sorted(SYNTHETIC),'no_raw_third_party_binary':True,'scope':'explicit selected payloads byte match, D only exact allowlist and verified nested public ZIP'}
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('zip',type=Path);parser.add_argument('--selection',type=Path);a=parser.parse_args();print(json.dumps(audit(a.zip,a.selection),sort_keys=True,indent=2))
