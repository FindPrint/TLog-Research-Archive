"""Reproduce predetermined independent raw sentinels and all analysis."""
import argparse,json,hashlib,subprocess
from pathlib import Path
from run import run_one
def main(bin,root,out):
 out.mkdir(parents=True,exist_ok=True);plan=json.loads((root/'complete_plan.json').read_text())
 cases=[(2,12,0),(4,14,1),(5,8,2)];checks={}
 for D,L,c in cases:
    r=next(r for r in plan if (r['mode'],r['D'],r['L'],r['chain'])==('PRIMARY',D,L,c))
    run_one(bin,out,r);a=(root/'raw'/r['file']).read_bytes();b=(out/'raw'/r['file']).read_bytes()
    assert a==b;checks[r['file']]=hashlib.sha256(a).hexdigest()
 subprocess.run(['python',str(Path(__file__).with_name('analyze.py')),str(root),str(out)],check=True)
 for fn in ['results.json','chains.json','bootstrap.json']:
    a=(root/fn).read_bytes();b=(out/fn).read_bytes();assert a==b;checks[fn]=hashlib.sha256(a).hexdigest()
 (out/'replay_verification.json').write_text(json.dumps(checks,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('bin',type=Path);p.add_argument('root',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.bin,a.root,a.out)
