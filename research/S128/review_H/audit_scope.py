#!/usr/bin/env python3
"""Exact H nested archive scope, original S99 source not redistributed."""
import hashlib,json,zipfile
from pathlib import Path,PurePosixPath
R=Path(__file__).resolve().parents[2]/'H'
public={'CODE.sha256','PROTOCOL.sha256','PROTOCOL_S128_H_FR.md','PROTOCOL_S99_EXPLORATORY_FR.md','README_S128_H_FR.md','S99_CODE.sha256','S99_PROTOCOL.sha256','SHA256SUMS.txt','audit.json','audit.py','results.json','run.py','s99_exploratory.py','s99_results.json'}
private={f'public/{n}' for n in public}|{f'private/{part}/{n}' for part in ('first','replay') for n in ('results.json','rows.json','s99_results.json','s99_rows.json','sources.json','spatial.json','spatial_inputs.json')}|{'ARCHIVE_SHA256SUMS.txt'}
out={}
H=lambda b:hashlib.sha256(b).hexdigest()
for p in sorted(R.glob('*.zip')):
 with zipfile.ZipFile(p) as z:
  names=z.namelist();is_public=p.name.endswith('Public.zip')
  assert set(names)==(public if is_public else private) and len(names)==len(set(names)) and z.testzip() is None
  assert all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and not n.endswith(('.zip','.csv','.npz','.mat','.h5')) for n in names)
  mf='SHA256SUMS.txt' if is_public else 'ARCHIVE_SHA256SUMS.txt'
  entries=[ln.split(maxsplit=1) for ln in z.read(mf).decode().splitlines() if ln.strip()]
  d={n:h for h,n in entries};assert len(d)==len(entries) and set(d)==set(names)-{mf}
  for n,h in d.items():
   b=z.read(n);p1=R/('public/'+n if is_public else n)
   assert H(b)==h and p1.read_bytes()==b
  out[p.name]={'members':len(names),'sha_entries':len(d),'sha256':H(p.read_bytes())}
assert len(out)==2
print(json.dumps({'archives':out,'S99_original_source_zip_excluded':True,'no_raw_CSV_redistributed':True,'all_entries_exact_local_source':True},sort_keys=True,indent=2))
