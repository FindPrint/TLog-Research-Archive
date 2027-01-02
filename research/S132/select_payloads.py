"""S132 explicit publication scope and ZIP readback."""
from pathlib import Path
import json,zipfile,sys
R=Path(__file__).resolve().parent.parent
pub={};ev={};priv={}
def add(dst,n,p):
 p=p.resolve();assert p.is_file() and p.is_relative_to(R.resolve()) and n not in dst
 dst[n]=p.relative_to(R).as_posix()
for part in ('A','B','C','D','D2','E'):
 root=R/part/'public';archives=[q for q in (R/part).glob('*.zip') if q.name.lower().endswith('public.zip')];assert len(archives)==1
 z=zipfile.ZipFile(archives[0]);assert z.testzip() is None
 for p in sorted(root.rglob('*')):
  if not p.is_file() or '__pycache__' in p.parts:continue
  rel=p.relative_to(root).as_posix();match=[x for x in (rel,'public/'+rel) if x in z.namelist()]
  assert match and z.read(match[0])==p.read_bytes(),(part,rel)
  if p.stat().st_size<220000 or (part=='E' and p.name=='TLog_V3_6_6_Universel_Candidate.py'):add(pub,part+'/'+rel,p)
 add(ev,part+'/'+archives[0].name,archives[0])
 arr=[q for q in (R/part).glob('*.zip') if q.name.lower().endswith(('private.zip','backup.zip'))];assert len(arr)==1
 if arr[0].read_bytes()!=archives[0].read_bytes():add(priv,part+'/'+arr[0].name,arr[0])
for n in ['README_S132.md','AUDIT_COORDINATION.json','build_stage.py','select_payloads.py','verify_codeload.py','check_scope.py']:
 add(pub,n,R/'root'/n)
for part in ['F','G','review_A','review_B','review_D','review_D2','review_E','review_F','visuals']:
 for p in sorted((R/'root'/part).glob('*')):
  if p.is_file() and p.suffix!='.pyc':add(pub if p.stat().st_size<220000 else ev,part+'/'+p.name,p)
# All D outputs safe, no individual traces, only source metadata and aggregates.
allowed={'PILOT_CHOICE.json','PROTOCOL_D.json','README_D.md','SHA256SUMS','SOURCES.md','SOURCE_INVENTORY.json','analyse.py','analyse_padding_R1.py','audit.json','fetch.py','refusal_audit.py','refusal_diagnostics.json','results.json','results_R1_exploratory.json'}
assert {n.split('/',1)[1] for n in pub if n.startswith('D/')}==allowed
assert all(n.split('/',1)[1] in {'PILOT_CHOICE.json','PROTOCOL_D2.json','SOURCE_INVENTORY.json','README_D2.md','SOURCES.md','analyse_D2.py','analyse_D2_R1.py','results_D2.json','results_D2_R1.json','fetch.py','audit.py','audit.json','SHA256SUMS','SHA256SUMS.txt','replay_verification.json','audit_D2.json','moments_D2.py','moments_D2.json','results_D2_R1.json'} for n in pub if n.startswith('D2/'))
s=json.loads((R/'root/publication_summary.json').read_text())
Path(sys.argv[1]).write_text(json.dumps(dict(public=pub,evidence_only=ev,private=priv,**s),sort_keys=True,indent=2)+'\n')
