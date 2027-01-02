"""Read-only publication archive proof; recursive manifest checks and exact approved source paths."""
from pathlib import Path,PurePosixPath
from zipfile import ZipFile
from io import BytesIO
import argparse,hashlib,json,re
ROOT=Path(__file__).resolve().parents[2]
sha=lambda b:hashlib.sha256(b).hexdigest()
BANNED=('.csv','.gz','.npz','.npy','.mat','.h5','.pkl','.pickle','.xml','.html','.zip','.rar','.7z')
SYNTH_B={'private/raw.npz':'B/private/raw.npz','private/raw_replay.npz':'B/private/raw_replay.npz'}
B_REPLAYS={f'private/{n}_replay.json':f'{d}/{n}.json' for n,d in [('audit','public'),('diagnostic_signal','public'),('exploratory_dx','public'),('field_summary','public'),('measurement_summary','public'),('results','public'),('measurements','private'),('field_responses','private')]}
RAW_TERMS=('ecoli_rnap_fiducials_rapidstorm','membrane_supp','raw_trajectory','mmc1.zip')
def manifest(z):
 ns=z.namelist()
 assert len(ns)==len(set(ns)) and z.testzip() is None
 assert all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and not n.endswith('/') for n in ns)
 mf=next((n for n in ('ARCHIVE_SHA256SUMS','SHA256SUMS.txt','SHA256SUMS') if n in ns),None)
 assert mf is not None,ns
 entries=[line.split('  ',1) for line in z.read(mf).decode().splitlines() if line]
 rows={n:h for h,n in entries}
 assert len(rows)==len(entries),mf
 assert set(rows)==set(ns)-{mf},(mf,set(ns)-set(rows),set(rows)-set(ns))
 assert all(sha(z.read(n))==h for n,h in rows.items())
 return ns,rows
def scope_member(n,b,region,synthetic_paths):
 low=n.lower()
 assert not any(x in low for x in RAW_TERMS),n
 if n in synthetic_paths:
  p=ROOT/synthetic_paths[n];assert p.is_file() and b==p.read_bytes(),n
  import numpy as np
  with np.load(BytesIO(b),allow_pickle=False) as zz:
   assert set(zz.files)=={'raw','fixed','mobile','measured_raw','measured_fixed','measured_mobile','valid','context','S0','C0','I0','Q','NF','NM'}
  if n=='private/raw_replay.npz':assert b==(ROOT/'B/private/raw.npz').read_bytes()
 else:
  if region=='B' and low.startswith('private/'):
   assert n in ('private/measurements.json','private/field_responses.json') or n in B_REPLAYS,n
   if n in B_REPLAYS:assert (ROOT/'B'/B_REPLAYS[n]).read_bytes()==b,n
   assert (ROOT/'B'/n).is_file() and (ROOT/'B'/n).read_bytes()==b,n
  assert not low.endswith(BANNED) and not b.startswith(b'PK\x03\x04'),n
  if region=='D':assert 'private/' not in low and PurePosixPath(n).suffix in ('.py','.md','.json','.txt','.sha256','.svg','.png'),n
def strict(z,region=None,allow=None):
 ns,rows=manifest(z)
 if allow is not None: assert set(ns)==set(allow),(set(ns)-set(allow),set(allow)-set(ns))
 for n in ns:
  raw=z.read(n);scope_member(n,raw,region,SYNTH_B if region=='B' else {})
  if region in ('A','C','D'):assert (ROOT/region/'public'/n).is_file() and (ROOT/region/'public'/n).read_bytes()==raw,n
  elif region=='B' and n not in ('ARCHIVE_SHA256SUMS','SHA256SUMS.txt','SHA256SUMS'):
   candidate=ROOT/region/n if n.startswith(('public/','private/')) else ROOT/region/'public'/n
   assert candidate.is_file() and candidate.read_bytes()==raw,n
 return {'members':len(ns),'sha_entries':len(rows),'scope':region or 'unclassified non-binary'}
def audit(p,selection=None):
 if selection is None:
  region=p.name.split('_')[1];region=region if region in ('A','B','C','D') else None
  with ZipFile(p) as z:r=strict(z,region)
  return {'archive':p.name,'sha256':sha(p.read_bytes()),**r}
 sel=json.loads(selection.read_text());mapping={**sel['public'],**sel.get('evidence_only',{})}
 nested={part+'/' + f.name: f for part in ('A','B','C','D') for f in (ROOT/part).glob('*Public.zip')}
 d_allow=json.loads((ROOT/'root/D_public_allowlist.json').read_text())
 d_names={x.removeprefix('D/public/') for x in d_allow}
 checks={}
 with ZipFile(p) as z:
  ns,rows=manifest(z);assert set(mapping)==set(rows)
  for n in ns:
   if n in ('SHA256SUMS.txt','SHA256SUMS','ARCHIVE_SHA256SUMS'):continue
   data=z.read(n)
   src=ROOT/mapping[n] if n in mapping else ROOT/'root'/n
   assert src.is_file() and src.read_bytes()==data,n
   if n in nested:
    region=n.split('/')[0];assert data==nested[n].read_bytes(),n
    with ZipFile(BytesIO(data)) as sub:checks[n]=strict(sub,region,d_names if region=='D' else None)
   else:
    region=n.split('/')[0] if n.startswith(('A/','B/','C/','D/')) else None
    scope_member(n,data,region,{})
    if region=='D':assert n.removeprefix('D/') in d_names,n
  assert set(checks)==set(nested)
  assert {n for n in ns if n.startswith('D/') and n not in nested}=={'D/'+n for n in d_names}
 return {'archive':p.name,'sha256':sha(p.read_bytes()),'members':len(ns),'manifest_matches':len(rows),'nested_checks':checks,'D_members':sorted(d_names),'no_unknown_raw_binary':True,'D_raw_not_distributed':True}
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('zip',type=Path);parser.add_argument('--selection',type=Path);a=parser.parse_args(); print(json.dumps(audit(a.zip,a.selection),sort_keys=True,indent=2))
