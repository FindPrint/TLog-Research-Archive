"""Build S130 additions without deleting or changing historical payloads."""
from pathlib import Path,PurePosixPath
import json,zipfile,hashlib,sys
ROOT=Path(__file__).resolve().parent;S130=ROOT.parent;PARENT_DIR=S130.parent/'s129/root/publication'
PARENT='af315936b54a21a4b463541de9770280e993140e'
FROZEN='research/S127/E/TLog_V3_6_4_Universel_Candidate.py'
TAG='s130-conditional-response-instrument-evidence'
ZIP='S130_Conditional_Response_Instrument_Public.zip'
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
 assert len(base)==5682 and all(H(v)==base[n] for n,v in old.items())
 assert base[FROZEN]=='d78ab009da529acaa4314c6780284ee75a9424d6ebd9e9b67fb5fefc3f39a83d'
 def read_sel(m):
  out={}
  for n,s in m.items():
   src=(S130/s).resolve();assert src.is_file() and src.is_relative_to(S130.resolve())
   assert not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and n not in out
   out[n]=src.read_bytes()
  return out
 public=read_sel(d['public']);evidence=read_sel(d['evidence_only']);priv=read_sel(d['private'])
 assert not set(public)&set(evidence)
 payload={**public,**evidence}
 archive=pack(deliver/ZIP,payload)
 def put(n,b):
  p=stage/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b if isinstance(b,bytes) else b.encode())
 for n,b in public.items():put('research/S130/'+n,b)
 url=f'https://github.com/FindPrint/TLog-Research-Archive/releases/download/{TAG}/{ZIP}'
 candidate=d.get('candidate',False)
 vtext='[V3.6.5 candidate](https://github.com/FindPrint/TLog-Research-Archive/releases/download/'+TAG+'/TLog_V3_6_5_Universel_Candidate.py) ; ' if candidate else ''
 vtext+='[V3.6.4 gelée](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s127-joint-uncertainty-evidence/TLog_V3_6_4_Universel_Candidate.py).'
 put('research/S130/ASSETS.md',f"# S130 — archives publiques\n\n[ZIP complet]({url}) : {archive['bytes']:,} octets, {archive['members']} entrées ; SHA-256 `{archive['sha256']}`. Les traces synthétiques et les rejeux volumineux sont dans le ZIP. Aucun enregistrement humain ou individuel redistribué; vérifier la notice de données du volet D.\n\n{vtext}\n")
 for n,target in [('README_S130.md','README_S130.md'),('AUDIT_COORDINATION.json','AUDIT_COORDINATION.json'),('F/paired_probe.png','paired_probe.png')]:
  (deliver/target).write_bytes(public[n])
 if candidate:
  (deliver/'TLog_V3_6_5_Universel_Candidate.py').write_bytes(public['E/TLog_V3_6_5_Universel_Candidate.py'])
  (deliver/'GUIDE_V365_FR.md').write_bytes(public[d['guide_path']])
 (deliver/'SHA256SUMS.txt').write_text(manifest({f.name:f.read_bytes() for f in deliver.iterdir()}))
 s=d['summary_fr'];en=d['summary_en'];ref='[Rapport S130](research/S130/README_S130.md) · [Archives](research/S130/ASSETS.md).'
 oldstr=lambda n:old[n].decode()
 r=oldstr('README.md');a='Dernière campagne calculée : S129 (frontière physique et dimension spectrale).';assert a in r and '## S129 —' in r
 if candidate:
  r=r.replace('candidate de recherche actuelle : V3.6.4 (S127, contrat d’incertitude déclaratif, non promue physiquement)','candidate de recherche actuelle : V3.6.5 (S130, contrat de réponse/fluctuation déclaré, non promue physiquement)',1)
  a0='**V3.4.2 candidate technique (S95, non promue) :**';assert a0 in r
  r=r.replace(a0,'**V3.6.5 candidate logicielle actuelle (S130) :** [Téléchargement .py autonome](https://github.com/FindPrint/TLog-Research-Archive/releases/download/'+TAG+'/TLog_V3_6_5_Universel_Candidate.py) · [Guide](research/S130/E/README_S130_E_FR.md) · [Rapport S130](research/S130/README_S130.md).\n\n'+a0,1)
 put('README.md',r.replace(a,'Dernière campagne calculée : S130 (instrument de réponse conditionnel).',1).replace('## S129 —',f'## S130 — Instrument de réponse conditionnel\n\n{s} {ref}\n\n## S129 —',1))
 r=oldstr('README.en.md');assert '**S129 —' in r;put('README.en.md',r.replace('**S129 —',f'**S130 — Conditional response instrument.** {en} [Report (FR)](research/S130/README_S130.md) · [Evidence](research/S130/ASSETS.md).\n\n**S129 —',1))
 put('CHANGELOG.md',f'# S130 — 2 janvier 2027\n\n{s} {ref}\n\n'+oldstr('CHANGELOG.md'))
 put('DATA_AVAILABILITY.md',f"# S130 — disponibilité\n\n{d['data_note']} {ref}\n\n"+oldstr('DATA_AVAILABILITY.md'))
 put('experiments/README.md',f'# S130 — Instrument de réponse conditionnel\n\n{s} [Rapport](../research/S130/README_S130.md) · [Archives](../research/S130/ASSETS.md).\n\n'+oldstr('experiments/README.md'))
 c=oldstr('CITATION.cff');a='S129 is the latest computed research (physical scale and spectral dimension)';assert a in c
 if candidate:c=c.replace('V3.6.4 is the current unpromoted research candidate','V3.6.5 is the current unpromoted research candidate',1)
 put('CITATION.cff',c.replace(a,'S130 is the latest computed research (conditional response instrument)',1))
 for n,src in d.get('ci',{}).items():put(n,(S130/src).read_bytes())
 expected=base.copy();changes={}
 for f in stage.rglob('*'):
  if f.is_file():
   n=f.relative_to(stage).as_posix();changes[n]=H(f.read_bytes());expected[n]=changes[n]
 expected.pop('MANIFEST_PUBLICATION.sha256')
 m=''.join(f'{h}  {n}\n' for n,h in sorted(expected.items()))
 put('MANIFEST_PUBLICATION.sha256',m);expected['MANIFEST_PUBLICATION.sha256']=changes['MANIFEST_PUBLICATION.sha256']=H(m.encode())
 assert set(base)<=set(expected) and expected[FROZEN]==base[FROZEN] and all(x.startswith('research/S130/') or x in d.get('ci',{}) for x in set(expected)-set(base))
 assert all(expected[n]==base[n] for n in base if n not in changes)
 (out/'expected.json').write_text(json.dumps(expected,sort_keys=True,indent=2)+'\n');(out/'changes.json').write_text(json.dumps(changes,sort_keys=True,indent=2)+'\n')
 priv.update({'public/'+n:b for n,b in payload.items()});priv.update({'release/'+f.name:f.read_bytes() for f in deliver.iterdir()});priv['BACKUP_SCOPE.md']=b'S130 synthetic research and selected reproducibility evidence. No raw individual records or credentials. V3.6.4 preserved in S127. S130 optional software candidate, no physical validation.'
 back=pack(private/'S130_Private_Full.zip',priv)
 info=dict(parent=PARENT,old=len(base),new=len(expected),changed=len(changes),added=len(set(expected)-set(base)),manifest=expected['MANIFEST_PUBLICATION.sha256'],public=archive,private=back);(out/'publication.json').write_text(json.dumps(info,indent=2)+'\n');print(json.dumps(info,indent=2))
 plans=[]
 for path in sorted(changes):
  b=(stage/path).read_bytes();plans.append(dict(path=path,size=len(b),sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()))
 (out/'blob_plan.json').write_text(json.dumps(plans,indent=2)+'\n')
if __name__=='__main__':main()
