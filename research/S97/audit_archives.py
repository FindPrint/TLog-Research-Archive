from pathlib import Path
import hashlib, zipfile, json, io
root=Path(__file__).resolve().parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
out={}
for label in 'ABCDE':
    folder=root/("root" if label=='E' else label)
    files=list(folder.glob('*Public*.zip'))
    if not files:continue
    assert len(files)==1,(label,files)
    path=files[0]
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        assert len(set(names))==len(names) and z.testzip() is None
        assert all(n and not n.startswith('/') and '..' not in Path(n).parts and not n.endswith('/') for n in names)
        manifest=[n for n in names if Path(n).name.casefold() in ('manifest.sha256','sha256sums.txt','sha256_e.txt','sha256.txt','hashes.sha256','manifest_sha256.txt','sha256sum.txt')]
        assert len(manifest)==1,(label,names,manifest)
        hashes={}
        for line in z.read(manifest[0]).decode().splitlines():
            h,n=line.strip().split(maxsplit=1); n=n.lstrip('*')
            assert sha(z.read(n))==h,(label,n)
            assert n not in hashes
            hashes[n]=h
            if n.endswith('.zip'):
                assert label!='D' and 'preheld' in n.lower(),(label,n)
                with zipfile.ZipFile(io.BytesIO(z.read(n))) as nested:assert nested.testzip() is None
        assert set(hashes)==set(names)-{manifest[0]},(label,set(names)-set(hashes)-set(manifest))
        assert not any(n.lower().endswith(('.joblib','.pkl','.pickle','.bin','.tar','.gz')) for n in names)
        if label=='D':
            assert not any(n.lower().endswith(('.edf','.bdf','.fif','.set','.eeg','.tsv','.npy','.npz','.csv')) for n in names)
        out[label]={'filename':path.name,'bytes':path.stat().st_size,'sha256':sha(path.read_bytes()),'internal_hashes':len(hashes),'entries':names,'manifest':manifest[0]}
print(json.dumps(out,indent=2,sort_keys=True))
