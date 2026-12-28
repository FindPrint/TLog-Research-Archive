"""Check public archives and nested prefit packages. No data from external/private raw files."""
from pathlib import Path,PurePosixPath
import zipfile,hashlib,io,json,argparse
from common_audit import sha,write,audit_zip
ROOT=Path(__file__).resolve().parents[1]
def zip_audit(path):
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None
  names=[i.filename for i in z.infolist() if not i.is_dir()]
  assert len(names)==len(set(names)) and all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and '\\' not in n for n in names)
  markers=[n for n in names if PurePosixPath(n).name in ('SHA256SUMS','SHA256SUMS.txt','MANIFEST.sha256')]
  marker=min(markers,key=lambda n:len(PurePosixPath(n).parts))
  prefix=str(PurePosixPath(marker).parent);prefix='' if prefix=='.' else prefix+'/'
  listed={}
  for line in z.read(marker).decode().splitlines():
   if not line.strip():continue
   exp,name=line.split(maxsplit=1);name=prefix+name.removeprefix('*').removeprefix('./')
   assert name not in listed and sha(z.read(name))==exp,(path,name)
   listed[name]=exp
  assert set(names)==set(listed)|{marker},(path,set(names)-set(listed)-{marker})
  for n in names:
   if n.endswith('.zip'):
    with zipfile.ZipFile(io.BytesIO(z.read(n))) as t:assert t.testzip() is None
  assert not any(n.endswith(('.env','.pem','.key')) for n in names)
 return dict(name=path.name,sha256=sha(path.read_bytes()),bytes=path.stat().st_size,payload_hashes=len(listed),entries=len(names),CRC='PASS',manifest=marker)
def combined():
 p=ROOT/'root'/'S81_AB_PREHELD.zip'
 r=audit_zip(p);assert r['sha256']=='e6959fbf2759ecb571c767efca0b65110a7ce1b0844dbd5e4b1e4b227e0c5d66'
 with zipfile.ZipFile(p) as z:
  for k in 'AB':
   b=z.read(f'{k}/preheld.zip');assert b==(ROOT/k/'preheld.zip').read_bytes()
 return r
p=argparse.ArgumentParser();p.add_argument('--preonly',action='store_true');a=p.parse_args()
c_pref=ROOT/'C'/'S81_C_PREHELD.zip'
c=audit_zip(c_pref);assert c['sha256']=='7970ece155f5c2719910b989ad2755d8340ebbb0b9d4845af27778da383f808e'
with zipfile.ZipFile(c_pref) as z:
 for n in z.namelist():
  if not n.endswith('MANIFEST.sha256'):assert z.read(n)==(ROOT/'C'/n).read_bytes()
out={'AB_checkpoint_local':combined(),'C_checkpoint_local':c,'public':[],'scope':'Local bytes; remote publication chronology attested by coordinator, not independently accessed. Public archive only.'}
if not a.preonly:
 for k in 'ABCDE':
  for z in sorted((ROOT/k).glob('*.zip')):
   if 'preheld' in z.name.lower():continue
   out['public'].append(zip_audit(z))
if not a.preonly:
 for z in ROOT.glob('S81_E_*.zip'):out['public'].append(zip_audit(z))
write(ROOT/'review'/'ARCHIVE_AUDIT.json',out);print(json.dumps(out,indent=2))
