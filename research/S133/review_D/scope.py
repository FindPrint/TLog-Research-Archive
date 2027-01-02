import argparse,hashlib,json,zipfile
from pathlib import Path
def hs(b):return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--D',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 pub=set('GEL_PROTOCOL.sha256 PROTOCOL_S133_D_FR.md README_S133_D_FR.md SHA256SUMS aggregate.json analyze.py audit.json audit.py conditional_mc.json conditional_mc.py generate.py measure.py measurement_summary.json replay.sh replay_verification.json'.split())
 extra=set('private/measurements.json private/models.json private/package.py private/raw.npz SHA256SUMS_PRIVATE'.split())
 out={}
 for kind in ('Public','Private'):
  path=a.D/f'S133_D_Finite_Box_Intervention_Signed_{kind}.zip';expected=pub if kind=='Public' else {'public/'+x for x in pub}|extra
  with zipfile.ZipFile(path) as z:
   assert z.testzip() is None and len(z.namelist())==len(expected) and set(z.namelist())==expected
   for n in expected:
    local=a.D/'public'/n if kind=='Public' else a.D/n
    assert z.read(n)==local.read_bytes()
   pre='' if kind=='Public' else 'public/';names=set()
   for line in z.read(pre+'SHA256SUMS').decode().splitlines():
    h,n=line.split();assert hs(z.read(pre+n))==h;names.add(n)
   assert names==pub-{'SHA256SUMS'}
   count=len(names)
   if kind=='Private':
    names=set()
    for line in z.read('SHA256SUMS_PRIVATE').decode().splitlines():
     h,n=line.split();assert hs(z.read(n))==h;names.add(n)
    assert names==expected-{'SHA256SUMS_PRIVATE'};count=len(names)
   out[kind]=dict(sha256=hs(path.read_bytes()),bytes=path.stat().st_size,members=len(expected),manifest=count,crc='PASS',synthetic_only=True)
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
