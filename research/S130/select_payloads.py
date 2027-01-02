"""Allowlisted campaign evidence. Large generated data are in release archives."""
from pathlib import Path
import json,hashlib,sys,zipfile
R=Path(__file__).resolve().parent.parent
def main():
 pub,ev,priv={},{},{}
 def add(dst,n,p):
  p=p.resolve();assert p.is_file() and p.is_relative_to(R.resolve()) and n not in dst
  dst[n]=p.relative_to(R).as_posix()
 for part in 'ABCDE':
  root=R/part/'public';pz=list((R/part).glob('*Public.zip'));assert len(pz)==1,pz
  with zipfile.ZipFile(pz[0]) as z:
   assert z.testzip() is None
   for p in sorted(root.glob('*')):
    if not p.is_file():continue
    if p.suffix.lower() in {'.py','.md','.cpp','.sha256','.txt','.sh','.json','.png','.svg','.csv'} or p.name in {'SHA256SUMS','ARCHIVE_SHA256SUMS'}:
     n=part+'/'+p.name
     if p.stat().st_size<220000 or (part=='E' and p.name=='TLog_V3_6_5_Universel_Candidate.py'):add(pub,n,p)
     else:
      matches=[k for k in z.namelist() if k.endswith('/'+p.name) or k==p.name]
      assert any(z.read(k)==p.read_bytes() for k in matches),p
  add(ev,part+'/'+pz[0].name,pz[0])
  bz=list((R/part).glob('*Private.zip'))+list((R/part).glob('*Backup.zip'));assert len(bz)==1,bz
  if hashlib.sha256(bz[0].read_bytes()).hexdigest()!=hashlib.sha256(pz[0].read_bytes()).hexdigest():add(priv,part+'/'+bz[0].name,bz[0])
 for n in ['README_S130.md','AUDIT_COORDINATION.json','build_stage.py','select_payloads.py','verify_codeload.py','check_scope.py']:
  add(pub,n,R/'root'/n)
 for part in ['F','review_AF','review_C','review_E','review_B','review_D']:
  root=R/'root'/part
  for p in sorted(root.glob('*')):
   if p.is_file() and (p.suffix.lower() in {'.py','.md','.sha256','.txt','.json','.png','.svg','.csv'} or p.name=='SHA256SUMS'):
    n=part+'/'+p.name
    add(pub if p.stat().st_size<220000 or n=='F/paired_probe.png' else ev,n,p)
 assert not set(pub)&set(ev)
 summary=json.loads((R/'root'/'publication_summary.json').read_text())
 if summary.get('candidate'):
  summary['ci']={'.github/workflows/reproduce.yml':'E/ci/reproduce.yml','reproduce/candidate_ci_s130.json':'E/ci/candidate_ci_s130.json','reproduce/verify_s130_candidate.py':'E/ci/verify_s130_candidate.py'}
 Path(sys.argv[1]).write_text(json.dumps(dict(public=pub,evidence_only=ev,private=priv,**summary),sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
