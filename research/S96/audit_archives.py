from pathlib import Path
import hashlib, zipfile, json, io
root=Path(__file__).resolve().parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
files={
'A':('A/S96_A_Transversal_Orientation_Public.zip','SHA256SUMS.txt'),
'B':('B/S96_B_Dimension_Alias_Public.zip','MANIFEST.sha256'),
'D':('D/S96_D_C8_Acquisition_Public.zip','SHA256SUMS.txt'),
'E':('root/S96_E_Exact_Order_Public.zip','SHA256_E.txt')
}
c=list((root/'C').glob('*Public.zip'))
if len(c)==1:
    with zipfile.ZipFile(c[0]) as z:
        m=[n for n in z.namelist() if n.lower() in ['sha256sums.txt','manifest.sha256','sha256.txt']]
        assert len(m)==1, m
    files['C']=(str(c[0].relative_to(root)),m[0])
out={}
for label,(p,manifest) in sorted(files.items()):
    path=root/p
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        assert len(set(names))==len(names) and z.testzip() is None
        assert all(n and not n.startswith('/') and '..' not in Path(n).parts and not n.endswith('/') for n in names)
        assert not any(n.lower().endswith(('.joblib','.pkl','.pickle','.tar','.gz','.bin','.npy','.npz','.csv')) for n in names)
        hashes={}
        for line in z.read(manifest).decode().splitlines():
            h,n=line.strip().split(maxsplit=1); n=n.lstrip('*')
            assert sha(z.read(n))==h,(label,n)
            assert n not in hashes
            hashes[n]=h
            if n.endswith('.zip'):
                assert label=='B' and n=='S96_B_PREHELD.zip'
                with zipfile.ZipFile(io.BytesIO(z.read(n))) as nested: assert nested.testzip() is None
        assert set(hashes)==set(names)-{manifest},(label,set(hashes),set(names))
        out[label]={'filename':path.name,'bytes':path.stat().st_size,'sha256':sha(path.read_bytes()),'internal_hashes':len(hashes),'entries':names}
print(json.dumps(out,indent=2,sort_keys=True))
