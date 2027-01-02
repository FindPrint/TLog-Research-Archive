"""Build S123 additions without deleting or changing historical payloads."""
from pathlib import Path,PurePosixPath
import json,zipfile,hashlib,sys
ROOT=Path(__file__).resolve().parent;S123=ROOT.parent;PARENT_DIR=S123.parent/'s122/root/publication'
PARENT='aae7140f0d64869145d52507281481dc4f925066'
FROZEN='research/S120/A/TLog_V3_6_1_Universel_Candidate.py'
TAG='s123-reference-frame-identifiability-evidence'
ZIP='S123_Reference_Frame_Identifiability_Public.zip'
H=lambda b:hashlib.sha256(b).hexdigest()
def manifest(f):return ''.join(f'{H(b)}  {n}\n' for n,b in sorted(f.items()))
def pack(path,f):
 f=dict(f);assert 'SHA256SUMS.txt' not in f;f['SHA256SUMS.txt']=manifest(f).encode()
 with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for name,b in sorted(f.items()):
   i=zipfile.ZipInfo(name,(2027,1,2,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,b)
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None and set(z.namelist())==set(f)
  assert all(z.read(n)==b for n,b in f.items())
 return dict(bytes=path.stat().st_size,sha256=H(path.read_bytes()),members=len(f))
def main():
 selection=Path(sys.argv[1]);out=Path(sys.argv[2]);d=json.loads(selection.read_text())
 stage=out/'stage';deliver=out/'deliver';private=out/'private'
 for p in [stage,deliver,private]:p.mkdir(parents=True,exist_ok=False)
 with zipfile.ZipFile(PARENT_DIR/'merged.zip') as z:
  prefix=z.namelist()[0];assert PARENT in prefix
  base=json.loads((PARENT_DIR/'expected.json').read_text())
  old={n:z.read(prefix+n) for n in base}
 assert len(base)==4913 and all(H(v)==base[n] for n,v in old.items())
 assert base[FROZEN]=='b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732'
 def read_sel(m):
  out={}
  for n,s in m.items():
   src=(S123/s).resolve();assert src.is_file() and src.is_relative_to(S123.resolve())
   assert not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and n not in out
   out[n]=src.read_bytes()
  return out
 public=read_sel(d['public']);evidence=read_sel(d['evidence_only']);priv=read_sel(d['private'])
 assert not set(public)&set(evidence)
 payload={**public,**evidence}
 archive=pack(deliver/ZIP,payload)
 def put(n,b):
  p=stage/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b if isinstance(b,bytes) else b.encode())
 for n,b in public.items():put('research/S123/'+n,b)
 url=f'https://github.com/FindPrint/TLog-Research-Archive/releases/download/{TAG}/{ZIP}'
 put('research/S123/ASSETS.md',f"# S123 — archives publiques\n\n[ZIP complet]({url}) : {archive['bytes']:,} octets, {archive['members']} entrées ; SHA-256 `{archive['sha256']}`. Les traces synthétiques et les replays volumineux sont dans le ZIP ; aucune trace source tierce redistribuée.\n\n[V3.6.1 inchangée](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s120-partial-inverse-certificates-evidence/TLog_V3_6_1_Universel_Candidate.py).\n")
 for n in ['README_S123.md','AUDIT_COORDINATION.json','comparison.png']:(deliver/n).write_bytes(public[n])
 (deliver/'SHA256SUMS.txt').write_text(manifest({f.name:f.read_bytes() for f in deliver.iterdir()}))
 s=d['summary_fr'];en=d['summary_en'];ref='[Rapport S123](research/S123/README_S123.md) · [Archives](research/S123/ASSETS.md).'
 oldstr=lambda n:old[n].decode()
 r=oldstr('README.md');a='Dernière campagne calculée : S122 (calibration, direction et acquisition).';assert a in r and '## S122 —' in r
 put('README.md',r.replace(a,'Dernière campagne calculée : S123 (dynamique intrinsèque et référentiel).',1).replace('## S122 —',f'## S123 — Dynamique intrinsèque et référentiel\n\n{s} {ref}\n\n## S122 —',1))
 r=oldstr('README.en.md');assert '**S122 —' in r;put('README.en.md',r.replace('**S122 —',f'**S123 — Intrinsic dynamics and reference frames.** {en} [Report (FR)](research/S123/README_S123.md) · [Evidence](research/S123/ASSETS.md).\n\n**S122 —',1))
 put('CHANGELOG.md',f'# S123 — 2 janvier 2027\n\n{s} {ref}\n\n'+oldstr('CHANGELOG.md'))
 put('DATA_AVAILABILITY.md',f"# S123 — disponibilité\n\n{d['data_note']} {ref}\n\n"+oldstr('DATA_AVAILABILITY.md'))
 put('experiments/README.md',f'# S123 — Dynamique intrinsèque et référentiel\n\n{s} [Rapport](../research/S123/README_S123.md) · [Archives](../research/S123/ASSETS.md).\n\n'+oldstr('experiments/README.md'))
 c=oldstr('CITATION.cff');a='S122 is the latest computed research (calibration, direction and acquisition)';assert a in c
 put('CITATION.cff',c.replace(a,'S123 is the latest computed research (intrinsic dynamics and reference frames)',1))
 expected=base.copy();changes={}
 for f in stage.rglob('*'):
  if f.is_file():
   n=f.relative_to(stage).as_posix();changes[n]=H(f.read_bytes());expected[n]=changes[n]
 expected.pop('MANIFEST_PUBLICATION.sha256')
 m=''.join(f'{h}  {n}\n' for n,h in sorted(expected.items()))
 put('MANIFEST_PUBLICATION.sha256',m);expected['MANIFEST_PUBLICATION.sha256']=changes['MANIFEST_PUBLICATION.sha256']=H(m.encode())
 assert set(base)<=set(expected) and expected[FROZEN]==base[FROZEN] and all(x.startswith('research/S123/') for x in set(expected)-set(base))
 assert all(expected[n]==base[n] for n in base if n not in changes)
 (out/'expected.json').write_text(json.dumps(expected,sort_keys=True,indent=2)+'\n');(out/'changes.json').write_text(json.dumps(changes,sort_keys=True,indent=2)+'\n')
 priv.update({'public/'+n:b for n,b in payload.items()});priv.update({'release/'+f.name:f.read_bytes() for f in deliver.iterdir()});priv['BACKUP_SCOPE.md']=b'S123 synthetic research and selected reproducibility evidence. No raw third-party source or individual records, no credentials. V3.6.1 preserved in S120.'
 back=pack(private/'S123_Private_Full.zip',priv)
 info=dict(parent=PARENT,old=len(base),new=len(expected),changed=len(changes),added=len(set(expected)-set(base)),manifest=expected['MANIFEST_PUBLICATION.sha256'],public=archive,private=back);(out/'publication.json').write_text(json.dumps(info,indent=2)+'\n');print(json.dumps(info,indent=2))
 plans=[]
 for path in sorted(changes):
  b=(stage/path).read_bytes();plans.append(dict(path=path,size=len(b),sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()))
 (out/'blob_plan.json').write_text(json.dumps(plans,indent=2)+'\n')
if __name__=='__main__':main()
