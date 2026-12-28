"""Independent S80 archive and numerical validation."""
from pathlib import Path, PurePosixPath
import hashlib,json,zipfile
import numpy as np
def sha(data):return hashlib.sha256(data).hexdigest()
def load(p):return json.loads(Path(p).read_text())
def write(p,obj):Path(p).write_text(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n')
def audit_zip(p):
 p=Path(p)
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None
  nn=[i.filename for i in z.infolist() if not i.is_dir()]
  assert len(nn)==len(set(nn)) and all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and chr(92) not in n for n in nn)
  marker=[n for n in nn if PurePosixPath(n).name=='MANIFEST.sha256']
  assert len(marker)==1,(p,marker)
  prefix=str(PurePosixPath(marker[0]).parent);prefix='' if prefix=='.' else prefix+'/'
  rows={}
  for line in z.read(marker[0]).decode().splitlines():
   if not line.strip():continue
   expected,name=line.split(maxsplit=1)
   name=prefix+name.removeprefix('*').removeprefix('./')
   assert name not in rows and sha(z.read(name))==expected,(p,name)
   rows[name]=expected
  assert set(nn)==set(rows)|set(marker),(p,set(nn)-set(rows)-set(marker))
 return dict(filename=p.name,sha256=sha(p.read_bytes()),bytes=p.stat().st_size,entries=len(nn),payload_hashes=len(rows),CRC='PASS',exact_manifest=True)
def wilson_upper(k,n,z=1.959963984540054):
 p=k/n;den=1+z*z/n
 return (p+z*z/(2*n)+z*np.sqrt(p*(1-p)/n+z*z/(4*n*n)))/den
def holm(ps):
 p=np.asarray(ps,dtype=float);o=np.argsort(p,kind='stable');out=np.empty_like(p)
 out[o]=np.minimum(1,np.maximum.accumulate(p[o]*(len(p)-np.arange(len(p)))))
 return out
def close(a,b,rtol=1e-10,atol=1e-10): np.testing.assert_allclose(a,b,rtol=rtol,atol=atol)
