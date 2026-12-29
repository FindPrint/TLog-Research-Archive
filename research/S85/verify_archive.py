#!/usr/bin/env python3
"""Check selected S85 evidence archive CRC, member names and exact member digests."""
import hashlib,json,pathlib,sys,zipfile
def verify(path):
    p=pathlib.Path(path)
    with zipfile.ZipFile(p) as z:
        names=[n for n in z.namelist() if not n.endswith('/')]
        if len(names)!=len(set(names)) or any(pathlib.PurePosixPath(n).is_absolute() or '..' in pathlib.PurePosixPath(n).parts or '\\' in n for n in names):
            raise ValueError(f'unsafe or duplicate member: {p}')
        if z.testzip() is not None: raise ValueError(f'CRC error: {p}')
        if 'MANIFEST.sha256' in names:
            mf='MANIFEST.sha256'; rows={}
            for line in z.read(mf).decode().splitlines():
                h,n=line.split(maxsplit=1);n=n.lstrip('*')
                if n in rows:raise ValueError('duplicate manifest')
                rows[n]=h
        elif 'MANIFEST.json' in names:
            mf='MANIFEST.json';rows=json.loads(z.read(mf))
        else:raise ValueError(f'missing manifest: {p}')
        if set(rows)!=set(names)-{mf}:raise ValueError(f'manifest membership differs: {p}')
        for n,h in rows.items():
            if hashlib.sha256(z.read(n)).hexdigest()!=h:raise ValueError(f'member SHA differs: {n}')
        return dict(name=p.name,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),entries=len(names),payload_hashes=len(rows),manifest_member=mf)
if __name__=='__main__':print(json.dumps([verify(p) for p in sys.argv[1:]],ensure_ascii=False,indent=2))
