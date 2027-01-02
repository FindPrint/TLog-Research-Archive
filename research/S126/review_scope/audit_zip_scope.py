#!/usr/bin/env python3
"""Exact nested archive source scope and integrity; no third-party raw inspected."""
import hashlib,json,zipfile,io
from pathlib import Path,PurePosixPath
import numpy as np
R=Path(__file__).resolve().parents[2]
def H(b):return hashlib.sha256(b).hexdigest()
D_PUBLIC={'README_S126_D_FR.md','SHA256SUMS.txt','annotations.py','audit.json','audit.py','fetch_source.py',
'protocol.json','protocol.sha256','replay_verification.json','results.json','source_metadata.json','study.py'}
A_RAW={'group','split','label','family','level','rep','context','kind','observed','raw_reading','true_signal','control','oracle','resolution'}
MANIFEST={'SHA256SUMS','SHA256SUMS.txt','ARCHIVE_SHA256SUMS','ARCHIVE_SHA256SUMS.txt','MANIFEST.sha256'}
def audit(part,path):
 with zipfile.ZipFile(path) as z:
  names=z.namelist();assert z.testzip() is None and len(names)==len(set(names))
  assert all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and not n.endswith('/') for n in names)
  manifest=next(n for n in names if '/' not in n and n in MANIFEST)
  entries=[l.split(maxsplit=1) for l in z.read(manifest).decode().splitlines() if l.strip()]
  d={n.lstrip('*').removeprefix('./'):h for h,n in entries}
  assert len(d)==len(entries) and set(d)==set(names)-{manifest}
  assert all(H(z.read(n))==h for n,h in d.items())
  raw=0
  if part=='D':
   expected=D_PUBLIC if path.name.endswith('Public.zip') else {'public/'+n for n in D_PUBLIC}|{'aggregates/audit_replay.json','aggregates/results_replay.json',manifest}
   assert set(names)==expected
  for n in d:
   b=z.read(n)
   if part=='D':
    assert not any(x in n.lower() for x in ('/data/','.atr','.hea','.aux','.csv','.npz','detailed','/records'))
    candidate=R/'D'/('private/'+n.removeprefix('aggregates/') if n.startswith('aggregates/') else n if n.startswith('public/') else 'public/'+n)
   elif part=='C' and n.startswith('core/'):
    candidate=R.parent/'s125/E/public'/n.removeprefix('core/')
   elif part=='C' and n.startswith('replay/'):
    candidate=R/'C/private'/n.removeprefix('replay/')
   elif n.startswith(('public/','private/')):
    candidate=R/part/n
   else:candidate=R/part/'public'/n
   assert candidate.is_file() and candidate.read_bytes()==b,(part,n)
   if n.lower().endswith('.npz'):
    assert part=='A' and n in ('private/raw.npz','private/raw_replay.npz')
    with np.load(io.BytesIO(b),allow_pickle=False) as zz:
     assert set(zz.files)==A_RAW and all(zz[k].shape[0]==216 for k in zz.files)
    raw+=1
   else:
    assert not n.lower().endswith(('.csv','.mat','.h5','.atr','.hea','.aux','.zip','.npy'))
  return {'members':len(names),'manifest':manifest,'sha_entries':len(d),'synthetic_npz_members':raw,'sha256':H(path.read_bytes())}
out={}
for part in 'ABCDE':
 for path in sorted((R/part).glob('*.zip')):
  out[path.name]=audit(part,path)
print(json.dumps({'archives':out,'D_raw_excluded_from_public_and_private':True,'all_nonmanifest_bytes_match_source':True},sort_keys=True,indent=2))
