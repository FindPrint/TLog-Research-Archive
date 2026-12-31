from pathlib import Path
import hashlib,zipfile
P=Path(__file__).resolve().parent
items=['README_S103_D.md','PROTOCOL.md','PRE_EXECUTION.sha256','generate.py','infer.py','ANALYSIS_FREEZE.sha256','audit.py','AUDIT_FREEZE.sha256','illustrate.py','illustrate_initial.py','ILLUSTRATION_NOTE.md','ILLUSTRATION_FREEZE.sha256','ILLUSTRATION_FINAL.sha256','DATA_FREEZE.sha256','DEV.json','CAL.json','HELD.json','DEV_TRANSFORM.json','RESULTS.json','PRED.json','AUDIT.json','IMAGE_HASHES.json','EXAMPLE_HELD_WORLD0.png','FIGURE_HUMAINE.png','ENVIRONMENT.json','FIRST.sha256','REPLAY.log','infer.log','infer_replay.log','dev.log','cal.log','held.log','audit.log','package.py']
items+=sorted(str(x.relative_to(P)) for x in (P/'images').rglob('*.png'))
manifest=''.join(f'{hashlib.sha256((P/f).read_bytes()).hexdigest()}  {f}\n' for f in items)
(P/'MANIFEST.sha256').write_text(manifest)
out=P/'S103_D_Visual_Representations_Public.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in items+['MANIFEST.sha256']:
  info=zipfile.ZipInfo(f,date_time=(2026,12,31,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,(P/f).read_bytes())
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 for line in manifest.splitlines():
  sha,f=line.split('  ');assert hashlib.sha256(z.read(f)).hexdigest()==sha
print(out, len(items),out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
