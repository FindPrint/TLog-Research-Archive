"""Check path safety, exact top/nested manifests and publication scope."""
import sys,hashlib,io,zipfile,json,re
from pathlib import Path
def h(x):return hashlib.sha256(x).hexdigest()
def verify_zip(path,depth=0):
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        names=z.namelist()
        assert len(names)==len(set(names)) and all(not a.startswith('/') and '..' not in Path(a).parts for a in names)
        assert not any(re.search(r'(^|/)(\.env|\.git|\.aws|credentials|id_rsa|secrets)(/|$)',n,re.I) for n in names)
        manifests=[n for n in names if Path(n).name in ('SHA256SUMS','SHA256SUMS.txt','MANIFEST.sha256','ARCHIVE_SHA256SUMS','ARCHIVE_SHA256SUMS.txt','PUBLIC_ARCHIVE_SHA256SUMS.txt','PRIVATE_ARCHIVE_SHA256SUMS.txt','MANIFEST_SHA256.txt','MANIFEST_PUBLIC.sha256','MANIFEST_PRIVATE.sha256','SHA256SUMS_PRIVATE.txt','SHA256SUMS_PRIVATE')]
        assert manifests,(path,names[:10])
        # Choose a complete manifest, preferring shallower paths.
        for manifest in sorted(manifests,key=lambda n:n.count('/')):
            base=manifest.rsplit('/',1)[0]+'/' if '/' in manifest else ''
            inventory={}
            for l in z.read(manifest).decode().splitlines():
                if not l.strip():continue
                hd,n=l.split(maxsplit=1);n=n.lstrip('*').removeprefix('./');inventory[base+n]=hd
            if set(inventory)==set(names)-{manifest}:break
        else:
            inventory={}
            for manifest in manifests:
                base=manifest.rsplit('/',1)[0]+'/' if '/' in manifest else ''
                for l in z.read(manifest).decode().splitlines():
                    if not l.strip():continue
                    hd,n=l.split(maxsplit=1);k=base+n.lstrip('*').removeprefix('./')
                    assert k not in inventory or inventory[k]==hd
                    inventory[k]=hd
            assert set(names)-set(manifests)<=set(inventory)<=set(names),(str(path),manifests)
            manifest=';'.join(manifests)
        assert all(h(z.read(k))==v for k,v in inventory.items())
        sub={}
        if depth<3:
            for n in names:
                if n.endswith('.zip'):
                    sub[n]=verify_zip(io.BytesIO(z.read(n)),depth+1)
        return dict(manifest=manifest,members=len(names),entries=len(inventory),nested=sub)
def main(folder):
    folder=Path(folder);outs={}
    for f in sorted((folder/'deliver').glob('*.zip'))+sorted((folder/'private').glob('*.zip')):
        r=verify_zip(f);r['sha256']=h(f.read_bytes());outs[f.name]=r
    # All A/B/C/E/F inputs synthetic or analytic. D contains only aggregate
    # public derived evidence, source manifest and scripts; no individual NWB traces.
    for f in list((folder/'deliver').glob('*.zip'))+list((folder/'private').glob('*.zip')):
        with zipfile.ZipFile(f) as z:
            for n in z.namelist():
                if (n.startswith(('D/','D2/')) or n.startswith(('public/D/','public/D2/'))) and n.endswith('.zip'):
                    with zipfile.ZipFile(io.BytesIO(z.read(n))) as sub:
                        assert not any(v.lower().endswith(('.nwb','.h5','.hdf5','.npz','.mat')) for v in sub.namelist()),sub.namelist()
                elif n.startswith(('D/','D2/')) or n.startswith(('public/D/','public/D2/')):
                    assert not n.lower().endswith(('.nwb','.h5','.hdf5','.npz','.mat'))
    return outs
if __name__=='__main__':print(json.dumps(main(sys.argv[1]),indent=2,sort_keys=True))
