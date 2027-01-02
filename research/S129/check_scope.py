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
        manifests=[n for n in names if Path(n).name in ('SHA256SUMS','SHA256SUMS.txt','MANIFEST.sha256','ARCHIVE_SHA256SUMS','ARCHIVE_SHA256SUMS.txt','PUBLIC_ARCHIVE_SHA256SUMS.txt','PRIVATE_ARCHIVE_SHA256SUMS.txt','MANIFEST_SHA256.txt')]
        assert manifests,(path,names[:10])
        # Choose a complete manifest, preferring shallower paths.
        for manifest in sorted(manifests,key=lambda n:n.count('/')):
            base=manifest.rsplit('/',1)[0]+'/' if '/' in manifest else ''
            inventory={}
            for l in z.read(manifest).decode().splitlines():
                if not l.strip():continue
                hd,n=l.split(maxsplit=1);n=n.lstrip('*').removeprefix('./');inventory[base+n]=hd
            if set(inventory)==set(names)-{manifest}:break
        else:raise AssertionError((str(path),manifests))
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
    # Sources: A–E are generated or analytic. F only licensed published aggregate table.
    # Verify that F payload is restricted to the explicit public reconstruction.
    for f in (folder/'deliver').glob('*.zip'):
        with zipfile.ZipFile(f) as z:
            assert {n for n in z.namelist() if n.startswith('F/')}=={'F/PROTOCOL_FR.md','F/README_FR.md','F/GEL.sha256','F/SHA256SUMS.txt','F/table2.csv','F/analyze.py','F/results.json','F/replay.json','F/comparison.png','F/comparison_replay.png'}
            assert len(z.read('F/table2.csv').splitlines())==29
    return outs
if __name__=='__main__':print(json.dumps(main(sys.argv[1]),indent=2,sort_keys=True))
