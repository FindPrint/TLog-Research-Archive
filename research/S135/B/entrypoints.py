"""Machine entrypoint parity for V3.6.7 option on independent synthetic input."""
import argparse,json,hashlib,sys,subprocess,tempfile
from pathlib import Path
import numpy as np
def main():
 p=argparse.ArgumentParser();p.add_argument('core',type=Path);p.add_argument('raw',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
 z=np.load(a.raw,allow_pickle=False);cases=[];checks=0
 def ck(v):
  nonlocal checks
  assert v;checks+=1
 with tempfile.TemporaryDirectory() as d:
  d=Path(d);csv=d/'x.csv'
  for i in (0,25):
   csv.write_text('x\n'+'\n'.join(repr(float(v)) for v in z['series'][i,0])+'\n')
   for backend,params in [('native',[]),('f3',[]),('f3',['--m-embed','8','--tau-override','2'])]:
    args=[sys.executable,str(a.core.resolve()),'--qualified-battery','--input',str(csv),'--column','x','--backend',backend]+params
    x=json.loads(subprocess.run(args,capture_output=True,text=True,check=True).stdout)
    y=json.loads(subprocess.run(args+['--metrology-alignment'],capture_output=True,text=True,check=True).stdout)
    al=y.pop('metrology_alignment');ck(x==y);ck(len(x['fields'])==29)
    cases.append({'group':i,'backend':backend,'params':params,'projection':{k:{f:v.get(f) for f in ('constructed_m','tau_effective','theiler_effective_original_slots','algorithmic_identity','cross_backend_estimand_equivalence')} for k,v in al.items()}})
 a.output.write_text(json.dumps({'all_passed':True,'assertions':checks,'cases':cases,'scope':'strict JSON CLI parity optional qualification, no scientific claim'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
