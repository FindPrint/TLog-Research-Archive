"""Build S124 additions without deleting or changing historical payloads."""
from pathlib import Path,PurePosixPath
import json,zipfile,hashlib,sys
ROOT=Path(__file__).resolve().parent;S124=ROOT.parent;PARENT_DIR=S124.parent/'s123/root/publication'
PARENT='2dee18a7645b49845e89a7dab7556fd6eba1c8b6'
FROZEN='research/S120/A/TLog_V3_6_1_Universel_Candidate.py'
TAG='s124-reference-frame-acquisition-evidence'
ZIP='S124_Reference_Frame_Acquisition_Public.zip'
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
 assert len(base)==4990 and all(H(v)==base[n] for n,v in old.items())
 assert base[FROZEN]=='b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732'
 def read_sel(m):
  out={}
  for n,s in m.items():
   src=(S124/s).resolve();assert src.is_file() and src.is_relative_to(S124.resolve())
   assert not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and n not in out
   out[n]=src.read_bytes()
  return out
 public=read_sel(d['public']);evidence=read_sel(d['evidence_only']);priv=read_sel(d['private'])
 assert not set(public)&set(evidence)
 payload={**public,**evidence}
 archive=pack(deliver/ZIP,payload)
 def put(n,b):
  p=stage/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b if isinstance(b,bytes) else b.encode())
 for n,b in public.items():put('research/S124/'+n,b)
 url=f'https://github.com/FindPrint/TLog-Research-Archive/releases/download/{TAG}/{ZIP}'
 put('research/S124/ASSETS.md',f"# S124 — archives publiques\n\n[ZIP complet]({url}) : {archive['bytes']:,} octets, {archive['members']} entrées ; SHA-256 `{archive['sha256']}`. Les traces synthétiques et les rejeux volumineux sont dans le ZIP ; aucune trace source tierce redistribuée.\n\n[V3.6.2 candidate](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s124-reference-frame-acquisition-evidence/TLog_V3_6_2_Universel_Candidate.py) ; [V3.6.1 gelée](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s120-partial-inverse-certificates-evidence/TLog_V3_6_1_Universel_Candidate.py).\n")
 for n in ['README_S124.md','AUDIT_COORDINATION.json','comparison.png']:(deliver/n).write_bytes(public[n])
 (deliver/'TLog_V3_6_2_Universel_Candidate.py').write_bytes(public['E/TLog_V3_6_2_Universel_Candidate.py'])
 (deliver/'GUIDE_V362_FR.md').write_bytes(public['E/README_S124_E_FR.md'])
 (deliver/'SHA256SUMS.txt').write_text(manifest({f.name:f.read_bytes() for f in deliver.iterdir()}))
 s=d['summary_fr'];en=d['summary_en'];ref='[Rapport S124](research/S124/README_S124.md) · [Archives](research/S124/ASSETS.md).'
 oldstr=lambda n:old[n].decode()
 r=oldstr('README.md').replace('candidate de recherche actuelle : V3.6.1 (S120, certificat inverse conditionnel, non promue physiquement)','candidate de recherche actuelle : V3.6.2 (S124, contrat de référentiel déclaratif, non promue physiquement)',1);a='Dernière campagne calculée : S123 (dynamique intrinsèque et référentiel).';assert a in r and '## S123 —' in r
 put('README.md',r.replace(a,'Dernière campagne calculée : S124 (référentiels, cascades et acquisition).',1).replace('## S123 —',f'## S124 — Référentiels, cascades et acquisition\n\n{s} {ref}\n\n## S123 —',1))
 r=oldstr('README.en.md');assert '**S123 —' in r;put('README.en.md',r.replace('**S123 —',f'**S124 — Reference frames, cascades and acquisition.** {en} [Report (FR)](research/S124/README_S124.md) · [Evidence](research/S124/ASSETS.md).\n\n**S123 —',1))
 put('CHANGELOG.md',f'# S124 — 2 janvier 2027\n\n{s} {ref}\n\n'+oldstr('CHANGELOG.md'))
 put('DATA_AVAILABILITY.md',f"# S124 — disponibilité\n\n{d['data_note']} {ref}\n\n"+oldstr('DATA_AVAILABILITY.md'))
 put('experiments/README.md',f'# S124 — Référentiels, cascades et acquisition\n\n{s} [Rapport](../research/S124/README_S124.md) · [Archives](../research/S124/ASSETS.md).\n\n'+oldstr('experiments/README.md'))
 c=oldstr('CITATION.cff').replace('V3.6.1 is the current unpromoted research candidate','V3.6.2 is the current unpromoted research candidate',1);a='S123 is the latest computed research (intrinsic dynamics and reference frames)';assert a in c
 put('CITATION.cff',c.replace(a,'S124 is the latest computed research (reference frames, cascades and acquisition)',1))
 for n,src in d['ci'].items():put(n,(S124/src).read_bytes())
 expected=base.copy();changes={}
 for f in stage.rglob('*'):
  if f.is_file():
   n=f.relative_to(stage).as_posix();changes[n]=H(f.read_bytes());expected[n]=changes[n]
 expected.pop('MANIFEST_PUBLICATION.sha256')
 m=''.join(f'{h}  {n}\n' for n,h in sorted(expected.items()))
 put('MANIFEST_PUBLICATION.sha256',m);expected['MANIFEST_PUBLICATION.sha256']=changes['MANIFEST_PUBLICATION.sha256']=H(m.encode())
 assert set(base)<=set(expected) and expected[FROZEN]==base[FROZEN] and all(x.startswith('research/S124/') or x in d['ci'] for x in set(expected)-set(base))
 assert all(expected[n]==base[n] for n in base if n not in changes)
 (out/'expected.json').write_text(json.dumps(expected,sort_keys=True,indent=2)+'\n');(out/'changes.json').write_text(json.dumps(changes,sort_keys=True,indent=2)+'\n')
 priv.update({'public/'+n:b for n,b in payload.items()});priv.update({'release/'+f.name:f.read_bytes() for f in deliver.iterdir()});priv['BACKUP_SCOPE.md']=b'S124 synthetic research and selected reproducibility evidence. No raw third-party source or individual records, no credentials. V3.6.1 preserved in S120. V3.6.2 software candidate and tests in S124.'
 back=pack(private/'S124_Private_Full.zip',priv)
 info=dict(parent=PARENT,old=len(base),new=len(expected),changed=len(changes),added=len(set(expected)-set(base)),manifest=expected['MANIFEST_PUBLICATION.sha256'],public=archive,private=back);(out/'publication.json').write_text(json.dumps(info,indent=2)+'\n');print(json.dumps(info,indent=2))
 plans=[]
 for path in sorted(changes):
  b=(stage/path).read_bytes();plans.append(dict(path=path,size=len(b),sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()))
 (out/'blob_plan.json').write_text(json.dumps(plans,indent=2)+'\n')
if __name__=='__main__':main()
