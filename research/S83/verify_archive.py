#!/usr/bin/env python3
"""Verify public evidence archive bytes, CRC, path safety and outer payload SHA."""
import hashlib,json,pathlib,sys,zipfile

def verify(p):
    p=pathlib.Path(p)
    with zipfile.ZipFile(p) as z:
        names=[n for n in z.namelist() if not n.endswith('/')]
        assert len(names)==len(set(names)),f'duplicate {p}'
        assert all(not pathlib.PurePosixPath(n).is_absolute() and '..' not in pathlib.PurePosixPath(n).parts and '\\' not in n for n in names),f'unsafe {p}'
        assert z.testzip() is None,p
        candidates=[n for n in names if pathlib.PurePosixPath(n).name in {'MANIFEST.sha256','SHA256SUMS','SHA256SUMS.txt'}]
        assert candidates,p
        mf=min(candidates,key=lambda x:len(pathlib.PurePosixPath(x).parts)); links={}
        for line in z.read(mf).decode().splitlines():
            if not line.strip():continue
            digest,relative=line.split(maxsplit=1); relative=relative.strip().lstrip('*')
            n=str(pathlib.PurePosixPath(mf).parent/pathlib.PurePosixPath(relative)); assert n not in links and n in names,(p,n)
            actual=hashlib.sha256(z.read(n)).hexdigest(); assert actual==digest,(p,n,actual,digest)
            links[n]=digest
        assert set(links)==set(names)-{mf},(p,set(names)-{mf}-set(links),set(links)-set(names))
        return {'name':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'entries':len(names),'payload_hashes':len(links),'manifest_member':mf}
if __name__=='__main__':
    print(json.dumps([verify(p) for p in sys.argv[1:]],indent=2,ensure_ascii=False))
