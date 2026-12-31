"""Independent arithmetic witness for historical loupe null-scale amplitude."""
import argparse, importlib.util, json, pathlib, sys, hashlib
import numpy as np
p=argparse.ArgumentParser();p.add_argument('monolith',type=pathlib.Path);p.add_argument('--out',type=pathlib.Path);a=p.parse_args();spec=importlib.util.spec_from_file_location('tlog_loupe_witness',a.monolith);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
x=float(np.nextafter(1.,2.)); r=[1.,x,1.,x]; results,zs,z=m.s46_loupe_calibration(1.01,r,r,True);assert z>1e12 and results['p_raw']==.2 and m.v25_resolution_contract(r)['unresolved'];out=dict(monolith_sha256=hashlib.sha256(a.monolith.read_bytes()).hexdigest(),numeric_reference=r,observed=1.01,resolution=m.v25_resolution_contract(r),result=results,held_z=zs,scope='historical primitive arithmetic witness; not a physical false positive or S100 external model')
text=json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+'\n';print(text) if a.out is None else a.out.write_text(text)
