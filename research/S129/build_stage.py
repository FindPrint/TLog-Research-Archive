"""Build S129 additions without deleting or changing historical payloads."""
from pathlib import Path,PurePosixPath
import json,zipfile,hashlib,sys
ROOT=Path(__file__).resolve().parent;S129=ROOT.parent;PARENT_DIR=S129.parent/'s128/root/publication'
PARENT='29839d2704ab01906db67df20eb65e5d4b601822'
FROZEN='research/S127/E/TLog_V3_6_4_Universel_Candidate.py'
TAG='s129-physical-scale-spectral-evidence'
ZIP='S129_Physical_Scale_Spectral_Public.zip'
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
 assert len(base)==5576 and all(H(v)==base[n] for n,v in old.items())
 assert base[FROZEN]=='d78ab009da529acaa4314c6780284ee75a9424d6ebd9e9b67fb5fefc3f39a83d'
 def read_sel(m):
  out={}
  for n,s in m.items():
   src=(S129/s).resolve();assert src.is_file() and src.is_relative_to(S129.resolve())
   assert not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and n not in out
   out[n]=src.read_bytes()
  return out
 public=read_sel(d['public']);evidence=read_sel(d['evidence_only']);priv=read_sel(d['private'])
 assert not set(public)&set(evidence)
 payload={**public,**evidence}
 archive=pack(deliver/ZIP,payload)
 def put(n,b):
  p=stage/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b if isinstance(b,bytes) else b.encode())
 for n,b in public.items():put('research/S129/'+n,b)
 url=f'https://github.com/FindPrint/TLog-Research-Archive/releases/download/{TAG}/{ZIP}'
 vtext='[V3.6.4 gelée](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s127-joint-uncertainty-evidence/TLog_V3_6_4_Universel_Candidate.py).'
 put('research/S129/ASSETS.md',f"# S129 — archives publiques\n\n[ZIP complet]({url}) : {archive['bytes']:,} octets, {archive['members']} entrées ; SHA-256 `{archive['sha256']}`. Les traces synthétiques et les rejeux volumineux sont dans le ZIP. Aucune trace source brute tierce redistribuée; transcription sous CC BY 4.0 du tableau publié des zéros de Lee–Yang.\n\n{vtext}\n")
 for n,target in [('README_S129.md','README_S129.md'),('AUDIT_COORDINATION.json','AUDIT_COORDINATION.json'),('F/comparison.png','lee_yang_comparison.png'),('C/comparison.png','estimator_comparison.png'),('D/S129_D_diagnostics.png','csd_diagnostics.png')]:
  (deliver/target).write_bytes(public[n])
 (deliver/'SHA256SUMS.txt').write_text(manifest({f.name:f.read_bytes() for f in deliver.iterdir()}))
 s=d['summary_fr'];en=d['summary_en'];ref='[Rapport S129](research/S129/README_S129.md) · [Archives](research/S129/ASSETS.md).'
 oldstr=lambda n:old[n].decode()
 r=oldstr('README.md');a='Dernière campagne calculée : S128 (précurseurs signés et acquisition).';assert a in r and '## S128 —' in r
 put('README.md',r.replace(a,'Dernière campagne calculée : S129 (frontière physique et dimension spectrale).',1).replace('## S128 —',f'## S129 — Frontière physique et dimension spectrale\n\n{s} {ref}\n\n## S128 —',1))
 r=oldstr('README.en.md');assert '**S128 —' in r;put('README.en.md',r.replace('**S128 —',f'**S129 — Physical scale and spectral dimension.** {en} [Report (FR)](research/S129/README_S129.md) · [Evidence](research/S129/ASSETS.md).\n\n**S128 —',1))
 put('CHANGELOG.md',f'# S129 — 2 janvier 2027\n\n{s} {ref}\n\n'+oldstr('CHANGELOG.md'))
 put('DATA_AVAILABILITY.md',f"# S129 — disponibilité\n\n{d['data_note']} {ref}\n\n"+oldstr('DATA_AVAILABILITY.md'))
 put('experiments/README.md',f'# S129 — Frontière physique et dimension spectrale\n\n{s} [Rapport](../research/S129/README_S129.md) · [Archives](../research/S129/ASSETS.md).\n\n'+oldstr('experiments/README.md'))
 c=oldstr('CITATION.cff');a='S128 is the latest computed research (signed precursors and acquisition)';assert a in c
 put('CITATION.cff',c.replace(a,'S129 is the latest computed research (physical scale and spectral dimension)',1))
 expected=base.copy();changes={}
 for f in stage.rglob('*'):
  if f.is_file():
   n=f.relative_to(stage).as_posix();changes[n]=H(f.read_bytes());expected[n]=changes[n]
 expected.pop('MANIFEST_PUBLICATION.sha256')
 m=''.join(f'{h}  {n}\n' for n,h in sorted(expected.items()))
 put('MANIFEST_PUBLICATION.sha256',m);expected['MANIFEST_PUBLICATION.sha256']=changes['MANIFEST_PUBLICATION.sha256']=H(m.encode())
 assert set(base)<=set(expected) and expected[FROZEN]==base[FROZEN] and all(x.startswith('research/S129/') for x in set(expected)-set(base))
 assert all(expected[n]==base[n] for n in base if n not in changes)
 (out/'expected.json').write_text(json.dumps(expected,sort_keys=True,indent=2)+'\n');(out/'changes.json').write_text(json.dumps(changes,sort_keys=True,indent=2)+'\n')
 priv.update({'public/'+n:b for n,b in payload.items()});priv.update({'release/'+f.name:f.read_bytes() for f in deliver.iterdir()});priv['BACKUP_SCOPE.md']=b'S129 synthetic research and selected reproducibility evidence. No raw third-party source or individual records; licensed public table transcription only, no credentials. V3.6.4 preserved in S127. No engine modifications in S129.'
 back=pack(private/'S129_Private_Full.zip',priv)
 info=dict(parent=PARENT,old=len(base),new=len(expected),changed=len(changes),added=len(set(expected)-set(base)),manifest=expected['MANIFEST_PUBLICATION.sha256'],public=archive,private=back);(out/'publication.json').write_text(json.dumps(info,indent=2)+'\n');print(json.dumps(info,indent=2))
 plans=[]
 for path in sorted(changes):
  b=(stage/path).read_bytes();plans.append(dict(path=path,size=len(b),sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()))
 (out/'blob_plan.json').write_text(json.dumps(plans,indent=2)+'\n')
if __name__=='__main__':main()
