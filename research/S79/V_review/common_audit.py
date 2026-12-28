"""Independent S79 archive and common numerical validation helpers."""
from pathlib import Path, PurePosixPath
import hashlib, json, zipfile
import numpy as np
def sha(b): return hashlib.sha256(b).hexdigest()
def load(p): return json.loads(Path(p).read_text())
def audit_zip(p):
    p=Path(p)
    with zipfile.ZipFile(p) as z:
        assert z.testzip() is None
        nn=[i.filename for i in z.infolist() if not i.is_dir()]
        assert len(nn)==len(set(nn))
        assert all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and chr(92) not in n for n in nn)
        markers=[n for n in nn if PurePosixPath(n).name=='MANIFEST.sha256']
        assert len(markers)==1,(p,markers)
        prefix=str(PurePosixPath(markers[0]).parent)
        prefix='' if prefix=='.' else prefix+'/'
        rows={}
        for line in z.read(markers[0]).decode().splitlines():
            if not line.strip():continue
            expected,name=line.split(maxsplit=1)
            name=prefix+name.removeprefix('*').removeprefix('./')
            assert name not in rows and sha(z.read(name))==expected,(p,name)
            rows[name]=expected
        assert set(nn)==set(rows)|set(markers),(p,set(nn)-set(rows)-set(markers))
    return dict(filename=p.name,sha256=sha(p.read_bytes()),bytes=p.stat().st_size,entries=len(nn),payload_hashes=len(rows),CRC="PASS",exact_manifest=True)

def wilson_upper(k,n,z=1.959963984540054):
    p=k/n; den=1+z*z/n
    return (p+z*z/(2*n)+z*np.sqrt(p*(1-p)/n+z*z/(4*n*n)))/den

def holm(ps):
    ps=np.asarray(ps); out=np.empty_like(ps); so=np.argsort(ps,kind='stable')
    out[so]=np.minimum(1,np.maximum.accumulate(ps[so]*(len(ps)-np.arange(len(ps)))))
    return out

def write(p,obj):
    Path(p).write_text(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n')

def assert_close(a,b,tol=1e-10):
    np.testing.assert_allclose(a,b,rtol=tol,atol=tol)
