"""Build S127 additions without deleting or changing historical payloads."""
from pathlib import Path,PurePosixPath
import json,zipfile,hashlib,sys
ROOT=Path(__file__).resolve().parent;S127=ROOT.parent;PARENT_DIR=S127.parent/'s126/root/publication'
PARENT='d9e3d7363d6731e6cab978c8ab06f53fc5f44cf1'
FROZEN='research/S125/E/TLog_V3_6_3_Universel_Candidate.py'
TAG='s127-joint-uncertainty-evidence'
ZIP='S127_Joint_Uncertainty_Public.zip'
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
 assert len(base)==5313 and all(H(v)==base[n] for n,v in old.items())
 assert base[FROZEN]=='cdad29e3536431c08cfa080cf4b96793baf575ba41c575f4fe096720e7acc5d4'
 def read_sel(m):
  out={}
  for n,s in m.items():
   src=(S127/s).resolve();assert src.is_file() and src.is_relative_to(S127.resolve())
   assert not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and n not in out
   out[n]=src.read_bytes()
  return out
 public=read_sel(d['public']);evidence=read_sel(d['evidence_only']);priv=read_sel(d['private'])
 assert not set(public)&set(evidence)
 payload={**public,**evidence}
 archive=pack(deliver/ZIP,payload)
 def put(n,b):
  p=stage/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b if isinstance(b,bytes) else b.encode())
 for n,b in public.items():put('research/S127/'+n,b)
 url=f'https://github.com/FindPrint/TLog-Research-Archive/releases/download/{TAG}/{ZIP}'
 candidate=d.get('candidate',False)
 vtext='[V3.6.4 candidate](https://github.com/FindPrint/TLog-Research-Archive/releases/download/'+TAG+'/TLog_V3_6_4_Universel_Candidate.py) ; ' if candidate else ''
 vtext+='[V3.6.3 gelée](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s125-class-monte-carlo-evidence/TLog_V3_6_3_Universel_Candidate.py).'
 put('research/S127/ASSETS.md',f"# S127 — archives publiques\n\n[ZIP complet]({url}) : {archive['bytes']:,} octets, {archive['members']} entrées ; SHA-256 `{archive['sha256']}`. Les traces synthétiques et les rejeux volumineux sont dans le ZIP ; aucune trace source tierce redistribuée.\n\n{vtext}\n")
 for n in ['README_S127.md','AUDIT_COORDINATION.json','comparison.png']:(deliver/n).write_bytes(public[n])
 if candidate:
  (deliver/'TLog_V3_6_4_Universel_Candidate.py').write_bytes(public['E/TLog_V3_6_4_Universel_Candidate.py'])
  (deliver/'GUIDE_V364_FR.md').write_bytes(public[d['guide_path']])
 (deliver/'SHA256SUMS.txt').write_text(manifest({f.name:f.read_bytes() for f in deliver.iterdir()}))
 s=d['summary_fr'];en=d['summary_en'];ref='[Rapport S127](research/S127/README_S127.md) · [Archives](research/S127/ASSETS.md).'
 oldstr=lambda n:old[n].decode()
 r=oldstr('README.md');a='Dernière campagne calculée : S126 (catalogue de signatures mesurées).';assert a in r and '## S126 —' in r
 if candidate:
  r=r.replace('candidate de recherche actuelle : V3.6.3 (S125, Monte-Carlo conjoint de classes déclaré, non promue physiquement)','candidate de recherche actuelle : V3.6.4 (S127, contrat d’incertitude déclaratif, non promue physiquement)',1)
 put('README.md',r.replace(a,'Dernière campagne calculée : S127 (incertitude conjointe et qualification).',1).replace('## S126 —',f'## S127 — Incertitude conjointe et qualification\n\n{s} {ref}\n\n## S126 —',1))
 r=oldstr('README.en.md');assert '**S126 —' in r;put('README.en.md',r.replace('**S126 —',f'**S127 — Joint uncertainty and qualification.** {en} [Report (FR)](research/S127/README_S127.md) · [Evidence](research/S127/ASSETS.md).\n\n**S126 —',1))
 put('CHANGELOG.md',f'# S127 — 2 janvier 2027\n\n{s} {ref}\n\n'+oldstr('CHANGELOG.md'))
 put('DATA_AVAILABILITY.md',f"# S127 — disponibilité\n\n{d['data_note']} {ref}\n\n"+oldstr('DATA_AVAILABILITY.md'))
 put('experiments/README.md',f'# S127 — Incertitude conjointe et qualification\n\n{s} [Rapport](../research/S127/README_S127.md) · [Archives](../research/S127/ASSETS.md).\n\n'+oldstr('experiments/README.md'))
 c=oldstr('CITATION.cff');a='S126 is the latest computed research (measured signature catalogue)';assert a in c
 if candidate:c=c.replace('V3.6.3 is the current unpromoted research candidate','V3.6.4 is the current unpromoted research candidate',1)
 put('CITATION.cff',c.replace(a,'S127 is the latest computed research (joint uncertainty and qualification)',1))
 for n,src in d.get('ci',{}).items():put(n,(S127/src).read_bytes())
 expected=base.copy();changes={}
 for f in stage.rglob('*'):
  if f.is_file():
   n=f.relative_to(stage).as_posix();changes[n]=H(f.read_bytes());expected[n]=changes[n]
 expected.pop('MANIFEST_PUBLICATION.sha256')
 m=''.join(f'{h}  {n}\n' for n,h in sorted(expected.items()))
 put('MANIFEST_PUBLICATION.sha256',m);expected['MANIFEST_PUBLICATION.sha256']=changes['MANIFEST_PUBLICATION.sha256']=H(m.encode())
 assert set(base)<=set(expected) and expected[FROZEN]==base[FROZEN] and all(x.startswith('research/S127/') or x in d.get('ci',{}) for x in set(expected)-set(base))
 assert all(expected[n]==base[n] for n in base if n not in changes)
 (out/'expected.json').write_text(json.dumps(expected,sort_keys=True,indent=2)+'\n');(out/'changes.json').write_text(json.dumps(changes,sort_keys=True,indent=2)+'\n')
 priv.update({'public/'+n:b for n,b in payload.items()});priv.update({'release/'+f.name:f.read_bytes() for f in deliver.iterdir()});priv['BACKUP_SCOPE.md']=b'S127 synthetic research and selected reproducibility evidence. No raw third-party source or individual records, no credentials. V3.6.3 preserved in S125. S127 software candidate if independently verified.'
 back=pack(private/'S127_Private_Full.zip',priv)
 info=dict(parent=PARENT,old=len(base),new=len(expected),changed=len(changes),added=len(set(expected)-set(base)),manifest=expected['MANIFEST_PUBLICATION.sha256'],public=archive,private=back);(out/'publication.json').write_text(json.dumps(info,indent=2)+'\n');print(json.dumps(info,indent=2))
 plans=[]
 for path in sorted(changes):
  b=(stage/path).read_bytes();plans.append(dict(path=path,size=len(b),sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()))
 (out/'blob_plan.json').write_text(json.dumps(plans,indent=2)+'\n')
if __name__=='__main__':main()
