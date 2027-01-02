"""Build S126 additions without deleting or changing historical payloads."""
from pathlib import Path,PurePosixPath
import json,zipfile,hashlib,sys
ROOT=Path(__file__).resolve().parent;S126=ROOT.parent;PARENT_DIR=S126.parent/'s125/root/publication'
PARENT='93de5c1308db43e556cb05b795b2bf2e56aff430'
FROZEN='research/S125/E/TLog_V3_6_3_Universel_Candidate.py'
TAG='s126-measured-signature-catalogue-evidence'
ZIP='S126_Measured_Signature_Catalogue_Public.zip'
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
 assert len(base)==5190 and all(H(v)==base[n] for n,v in old.items())
 assert base[FROZEN]=='cdad29e3536431c08cfa080cf4b96793baf575ba41c575f4fe096720e7acc5d4'
 def read_sel(m):
  out={}
  for n,s in m.items():
   src=(S126/s).resolve();assert src.is_file() and src.is_relative_to(S126.resolve())
   assert not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and n not in out
   out[n]=src.read_bytes()
  return out
 public=read_sel(d['public']);evidence=read_sel(d['evidence_only']);priv=read_sel(d['private'])
 assert not set(public)&set(evidence)
 payload={**public,**evidence}
 archive=pack(deliver/ZIP,payload)
 def put(n,b):
  p=stage/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b if isinstance(b,bytes) else b.encode())
 for n,b in public.items():put('research/S126/'+n,b)
 url=f'https://github.com/FindPrint/TLog-Research-Archive/releases/download/{TAG}/{ZIP}'
 put('research/S126/ASSETS.md',f"# S126 — archives publiques\n\n[ZIP complet]({url}) : {archive['bytes']:,} octets, {archive['members']} entrées ; SHA-256 `{archive['sha256']}`. Les traces synthétiques et les replays volumineux sont dans le ZIP ; aucune trace source tierce redistribuée.\n\n[V3.6.3 inchangée](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s125-class-monte-carlo-evidence/TLog_V3_6_3_Universel_Candidate.py).\n")
 for n in ['README_S126.md','AUDIT_COORDINATION.json','comparison.png']:(deliver/n).write_bytes(public[n])
 (deliver/'SHA256SUMS.txt').write_text(manifest({f.name:f.read_bytes() for f in deliver.iterdir()}))
 s=d['summary_fr'];en=d['summary_en'];ref='[Rapport S126](research/S126/README_S126.md) · [Archives](research/S126/ASSETS.md).'
 oldstr=lambda n:old[n].decode()
 r=oldstr('README.md');a='Dernière campagne calculée : S125 (Monte-Carlo de classes et réponse aux perturbations).';assert a in r and '## S125 —' in r
 put('README.md',r.replace(a,'Dernière campagne calculée : S126 (catalogue de signatures mesurées).',1).replace('## S125 —',f'## S126 — Catalogue de signatures mesurées\n\n{s} {ref}\n\n## S125 —',1))
 r=oldstr('README.en.md');assert '**S125 —' in r;put('README.en.md',r.replace('**S125 —',f'**S126 — Measured signature catalogue.** {en} [Report (FR)](research/S126/README_S126.md) · [Evidence](research/S126/ASSETS.md).\n\n**S125 —',1))
 put('CHANGELOG.md',f'# S126 — 2 janvier 2027\n\n{s} {ref}\n\n'+oldstr('CHANGELOG.md'))
 put('DATA_AVAILABILITY.md',f"# S126 — disponibilité\n\n{d['data_note']} {ref}\n\n"+oldstr('DATA_AVAILABILITY.md'))
 put('experiments/README.md',f'# S126 — Catalogue de signatures mesurées\n\n{s} [Rapport](../research/S126/README_S126.md) · [Archives](../research/S126/ASSETS.md).\n\n'+oldstr('experiments/README.md'))
 c=oldstr('CITATION.cff');a='S125 is the latest computed research (class Monte Carlo and perturbation response)';assert a in c
 put('CITATION.cff',c.replace(a,'S126 is the latest computed research (measured signature catalogue)',1))
 expected=base.copy();changes={}
 for f in stage.rglob('*'):
  if f.is_file():
   n=f.relative_to(stage).as_posix();changes[n]=H(f.read_bytes());expected[n]=changes[n]
 expected.pop('MANIFEST_PUBLICATION.sha256')
 m=''.join(f'{h}  {n}\n' for n,h in sorted(expected.items()))
 put('MANIFEST_PUBLICATION.sha256',m);expected['MANIFEST_PUBLICATION.sha256']=changes['MANIFEST_PUBLICATION.sha256']=H(m.encode())
 assert set(base)<=set(expected) and expected[FROZEN]==base[FROZEN] and all(x.startswith('research/S126/') for x in set(expected)-set(base))
 assert all(expected[n]==base[n] for n in base if n not in changes)
 (out/'expected.json').write_text(json.dumps(expected,sort_keys=True,indent=2)+'\n');(out/'changes.json').write_text(json.dumps(changes,sort_keys=True,indent=2)+'\n')
 priv.update({'public/'+n:b for n,b in payload.items()});priv.update({'release/'+f.name:f.read_bytes() for f in deliver.iterdir()});priv['BACKUP_SCOPE.md']=b'S126 synthetic research and selected reproducibility evidence. No raw third-party source or individual records, no credentials. V3.6.3 preserved in S125.'
 back=pack(private/'S126_Private_Full.zip',priv)
 info=dict(parent=PARENT,old=len(base),new=len(expected),changed=len(changes),added=len(set(expected)-set(base)),manifest=expected['MANIFEST_PUBLICATION.sha256'],public=archive,private=back);(out/'publication.json').write_text(json.dumps(info,indent=2)+'\n');print(json.dumps(info,indent=2))
 plans=[]
 for path in sorted(changes):
  b=(stage/path).read_bytes();plans.append(dict(path=path,size=len(b),sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()))
 (out/'blob_plan.json').write_text(json.dumps(plans,indent=2)+'\n')
if __name__=='__main__':main()
