"""Publication manifest and exact nested archive review (no raw data from third-party data)."""
import sys,hashlib,io,zipfile,json
from pathlib import Path
def h(x):return hashlib.sha256(x).hexdigest()
def verify_zip(path):
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        names=z.namelist()
        assert len(names)==len(set(names)) and all(not a.startswith('/') and '..' not in Path(a).parts for a in names)
        manifests=[n for n in names if Path(n).name in ('SHA256SUMS','SHA256SUMS.txt','MANIFEST.sha256','ARCHIVE_SHA256SUMS','ARCHIVE_SHA256SUMS.txt')]
        # outer root manifest (nested archive-specific manifests may occur inside ZIP)
        manifest=min(manifests,key=lambda n:n.count('/'))
        base=manifest.rsplit('/',1)[0]+'/' if '/' in manifest else ''
        inventory={}
        for l in z.read(manifest).decode().splitlines():
            if not l.strip():continue
            hd,n=l.split(maxsplit=1);n=n.lstrip('*').removeprefix('./');inventory[base+n]=hd
        assert inventory and set(inventory)<=set(names)
        assert all(h(z.read(k))==v for k,v in inventory.items())
        return dict(names=names,manifest=manifest,entries=len(inventory),complete=(set(inventory)==set(names)-{manifest}))
def main(folder):
    folder=Path(folder)
    outs={}
    for f in sorted((folder/'deliver').glob('*.zip'))+sorted((folder/'private').glob('*.zip')):
        r=verify_zip(f);assert r['complete'];sub={}
        with zipfile.ZipFile(f) as z:
            for n in r['names']:
                if n.endswith('.zip'):
                    verify=verify_zip(io.BytesIO(z.read(n)))
                    assert verify['complete'],(f,n,verify['manifest'])
                    sub[n]=dict(n_members=len(verify['names']),manifest=verify['manifest'],entries=verify['entries'])
                    if '/D/' in '/'+n:
                        # Source D is third-party pressure time series; raw or individual-derived files excluded.
                        assert not any('/data/' in '/'+v or v.endswith(('.npz','.mat','.h5','.csv')) for v in verify['names']),verify['names']
        outs[f.name]=dict(members=len(r['names']),manifest_entries=r['entries'],sha256=h(f.read_bytes()),nested=sub)
    return outs
if __name__=='__main__':print(json.dumps(main(sys.argv[1]),indent=2,sort_keys=True))
