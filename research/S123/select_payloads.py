"""Explicit selection: synthetic A/B/C data allowed; D raw never included."""
from pathlib import Path
import json,sys
R=Path(__file__).resolve().parent.parent
def main():
 pub,ev,priv={},{},{}
 def add(dst,n,src):
  p=(R/src).resolve();assert p.is_file() and p.is_relative_to(R.resolve()) and n not in dst
  dst[n]=src
 for part in ('A','B','C'):
  for p in sorted((R/part/'public').rglob('*')):
   if p.is_file() and '__pycache__' not in p.parts:
    add(pub,part+'/'+p.relative_to(R/part/'public').as_posix(),p.relative_to(R).as_posix())
  for p in (R/part).glob('*Public.zip'):add(ev,part+'/'+p.name,p.relative_to(R).as_posix())
  for p in (R/part).glob('*Private.zip'):
   # A private file byte-identical to public evidence is already retained in backup.
   if any(q.read_bytes()==p.read_bytes() for q in (R/part).glob('*Public.zip')):continue
   add(priv,part+'/'+p.name,p.relative_to(R).as_posix())
 for src in json.loads((R/'root'/'D_public_allowlist.json').read_text()):
  assert src.startswith('D/public/') and Path(src).suffix in {'.py','.md','.json','.sha256','.txt','.svg','.png'}
  add(pub,'D/'+src.removeprefix('D/public/'),src)
 for p in (R/'D').glob('*Public.zip'):add(ev,'D/'+p.name,p.relative_to(R).as_posix())
 for p in (R/'D').glob('*Backup.zip'):add(priv,'D/'+p.name,p.relative_to(R).as_posix())
 for n in ('README_S123.md','README_INVERSE_FR.md','PROTOCOL_INVERSE_FRAME_FR.md','R0_README_FR.md','inverse_frame.py','GEL_INVERSE_R1.sha256','inverse_summary.json','check_core_inverse.py','comparison.png','visualize.py','AUDIT_COORDINATION.json','REPLAY_FR.md','build_stage.py','select_payloads.py','verify_codeload.py','D_public_allowlist.json'):
  add(pub,n,'root/'+n)
 # The complete inverse traces and CLI witnesses are archived rather than duplicating the tree.
 for n in ('inverse_results.json','inverse_results_replay.json','SHA256SUMS_INVERSE.txt'):
  add(ev,n,'root/'+n)
 for part in ('cli','cli_replay'):
  for p in (R/'root'/part).rglob('*'):
   if p.is_file():add(ev,part+'/'+p.relative_to(R/'root'/part).as_posix(),p.relative_to(R).as_posix())
 for p in (R/'root'/'R0').rglob('*'):
  if p.is_file():add(priv,'R0/'+p.relative_to(R/'root'/'R0').as_posix(),p.relative_to(R).as_posix())
 add(priv,'comparison_replay.png','root/comparison_replay.png')
 for p in sorted((R/'root'/'review').rglob('*')):
  if p.is_file() and '__pycache__' not in p.parts and p.suffix in {'.py','.md','.json','.sha256','.log','.txt',''}:
   add(pub,'review/'+p.relative_to(R/'root'/'review').as_posix(),p.relative_to(R).as_posix())
 # Agent public archives contain all synthetic B measurement evidence; A/C raw generation reproducible.
 # Additional exact replays retained privately by explicit allowlist.
 for p in (R/'A/private').glob('*.json'):
  add(priv,'A/private/'+p.name,p.relative_to(R).as_posix())
 for n in ('D/private/replay.json','D/private/audit_replay.json'):
  if (R/n).is_file():add(priv,n,n)
 summary=json.loads((R/'root'/'publication_summary.json').read_text())
 Path(sys.argv[1]).write_text(json.dumps(dict(public=pub,evidence_only=ev,private=priv,**summary),sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
