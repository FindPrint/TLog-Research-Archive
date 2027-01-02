import argparse,hashlib,json,zipfile
from pathlib import Path
def hs(b):return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--C',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();out={}
 pub=set('GEL.sha256 PROTOCOL_FR.md README_FR.md analyze.py audit.json audit.py describe.py descriptive.json evidence.json parity_v366.json parity_v366.py replay_verification.json run.py summary.json SHA256SUMS.txt'.split())
 priv=set('TLog_V3_6_5_Universel_Candidate.py TLog_V3_6_6_Universel_Candidate.py audit_replay.json descriptive_replay.json evidence_replay.json parity_v366_replay.json summary_replay.json SHA256SUMS.txt'.split())
 for kind in ('Public','Private'):
  path=a.C/f'S133_C_Return_Metrology_STOP_{kind}.zip';expected={'public/'+x for x in pub}|({'private/'+x for x in priv} if kind=='Private' else set())
  with zipfile.ZipFile(path) as z:
   assert z.testzip() is None and set(z.namelist())==expected and len(z.namelist())==len(expected)
   for n in z.namelist():assert z.read(n)==(a.C/n).read_bytes()
   count=0
   for pre in ('public','private') if kind=='Private' else ('public',):
    lines=z.read(pre+'/SHA256SUMS.txt').decode().splitlines();names=set()
    for line in lines:
     h,n=line.split();assert hs(z.read(pre+'/'+n))==h and n not in names;names.add(n);count+=1
    assert names==((pub if pre=='public' else priv)-{'SHA256SUMS.txt'})
   if kind=='Private':
    assert hs(z.read('private/TLog_V3_6_5_Universel_Candidate.py'))=='a5dcc2ec8caac7b99e383d6e70b168e8bbde14208114178bf6bfe500ca612ce4'
    assert hs(z.read('private/TLog_V3_6_6_Universel_Candidate.py'))=='6f022d1f9b4152a7476b99f6595702e4814e49656b646dfe536c37bd0e2827ca'
   e=json.loads(z.read('public/evidence.json'));assert len(e['groups'])==72 and all(len(g['worlds'])==30 for g in e['groups'])
   out[kind]=dict(sha256=hs(path.read_bytes()),bytes=path.stat().st_size,members=len(expected),manifest=count,crc='PASS',synthetic_only=True)
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
