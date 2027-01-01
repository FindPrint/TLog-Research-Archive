"""Re-fit all frozen predictive comparisons on the exact archived batteries."""
import hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def main():
 dst=HERE/'replay_model_execution'; dst.mkdir(exist_ok=False)
 f=HERE/'frozen'; f.mkdir(exist_ok=True)
 source=HERE.parent/'frozen'/'TLog_V3_4_5_Universel_Candidate.py'
 dest=f/source.name
 if not dest.exists(): shutil.copyfile(source,dest)
 assert source.read_bytes()==dest.read_bytes()
 for n in ('study.py','protocol.json'): shutil.copyfile(HERE/n,dst/n)
 shutil.copytree(HERE/'worlds',dst/'worlds')
 env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',S104_A_WORKERS='1')
 with (dst/'replay.log').open('wb') as log:
  subprocess.run([sys.executable,'study.py'],cwd=dst,stdout=log,stderr=subprocess.STDOUT,env=env,check=True)
 files=['calibration.json','model_preheld_seal.json','results.json','field_atlas.json','opposition_atlas.json.gz']
 result={}
 for name in files:
  a=(HERE/name).read_bytes(); b=(dst/name).read_bytes()
  result[name]={'equal':a==b,'expected_sha256':hashlib.sha256(a).hexdigest(),'observed_sha256':hashlib.sha256(b).hexdigest()}
 (HERE/'model_replay.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
 print('replay results',sum(x['equal'] for x in result.values()),'/',len(result))
 if not all(x['equal'] for x in result.values()): raise SystemExit(1)
if __name__=='__main__':main()
