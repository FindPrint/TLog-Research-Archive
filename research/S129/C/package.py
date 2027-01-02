"""S129-C archive builder; excludes interpreter caches and third-party files."""
from pathlib import Path
import hashlib,json,zipfile
base=Path(__file__).resolve().parent.parent
pub=base/'public';priv=base/'private'
def h(b):return hashlib.sha256(b).hexdigest()
def files(dir):return sorted(p for p in dir.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='SHA256SUMS.txt')
def manifest(records):return ''.join(f'{h(b)}  {k}\n' for k,b in sorted(records.items())).encode()
def archive(path,d):
    m=manifest(d)
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for k,b in sorted(dict(d,**{'SHA256SUMS.txt':m}).items()):
            zi=zipfile.ZipInfo(k,date_time=(2027,1,2,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;z.writestr(zi,b)
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==len(d)+1
        assert z.read('SHA256SUMS.txt')==m
        for k,b in d.items():assert z.read(k)==b
    print(path.name,path.stat().st_size,h(path.read_bytes()),len(d)+1)
p={f.relative_to(pub).as_posix():f.read_bytes() for f in files(pub)}
(pub/'SHA256SUMS.txt').write_bytes(manifest(p))
archive(base/'S129_C_Geometry_Mechanism_Public.zip',p)
pr={**{'public/'+k:b for k,b in p.items()},**{'private/'+f.relative_to(priv).as_posix():f.read_bytes() for f in files(priv)}}
pr['public/SHA256SUMS.txt']=manifest(p)
archive(base/'S129_C_Geometry_Mechanism_Private.zip',pr)
