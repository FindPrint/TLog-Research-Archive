"""Check exact release archive bytes and full embedded manifest coverage."""
import hashlib,json,zipfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]; result={}
for b in 'abcd':
 files=list((root/b).glob('*Public.zip'))
 if len(files)!=1:raise RuntimeError(f'{b}: expected one public evidence ZIP, got {files}')
 p=files[0]
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None
  names=z.namelist();assert len(names)==len(set(names));assert 'MANIFEST.sha256' in names
  pairs={name.lstrip('*').removeprefix('./'):h for line in z.read('MANIFEST.sha256').decode().splitlines() if line.strip() for h,name in [line.split(maxsplit=1)]}
  assert set(names)==set(pairs)|{'MANIFEST.sha256'},(b,set(names)-set(pairs))
  for name,h in pairs.items():assert hashlib.sha256(z.read(name)).hexdigest()==h,(b,name)
 result[b]={'filename':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'entries':len(names),'embedded_manifest_entries':len(pairs),'crc':'PASS'}
Path(__file__).with_name('audit_archives.json').write_text(json.dumps(result,indent=2));print(result)
