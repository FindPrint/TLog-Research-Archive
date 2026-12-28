"""Validate local bytes read back by root from pre-held private release (not independent network retrieval)."""
import argparse,zipfile,io,json
from pathlib import Path
from common_audit import sha,audit_zip
p=argparse.ArgumentParser();p.add_argument('--checkpoint',type=Path,required=True);p.add_argument('--campaign-root',type=Path,required=True);a=p.parse_args()
out=audit_zip(a.checkpoint);assert out['sha256']=='984748654b5a2ca11a38104266638d819a7489c299d778ba21c98bc2839a86f3' and out['bytes']==1403862
nested={}
with zipfile.ZipFile(a.checkpoint) as z:
 for key in 'ABCD':
  n=f'{key}/S80_{key}_PREHELD.zip';data=z.read(n);d=a.campaign_root/key;assert sha(data)==sha((d/f'S80_{key}_PREHELD.zip').read_bytes())
  with zipfile.ZipFile(io.BytesIO(data)) as k:
   assert k.testzip() is None
   f='fit.json' if key=='C' else 'dev/fit.json';assert k.read(f)==(d/f).read_bytes()
   h='FIT_FROZEN.sha256' if key=='D' else 'FROZEN.sha256';assert k.read(h)==(d/h).read_bytes()
   for ln in k.read(h).decode().splitlines():
    digest,name=ln.split(maxsplit=1);name=name.removeprefix('*');assert sha((d/name).read_bytes())==digest
   nested[key]={'archive_sha256':sha(data),'entries':len(k.namelist()),'actual_fit_sha256':sha(k.read(f)),'all_current_frozen_members_match':True}
print(json.dumps({'checkpoint':out,'nested':nested,'scope':'Exact local remote readback provided by root; no independent network retrieval or attendance at remote timestamp. Root reported private Release s80-preheld-checkpoint pinned commit 5561852cb09746f422fe7a87fb98a7bf01b520e2 before GO.'},indent=2))
