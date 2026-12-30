"""Exploratory technical explanation of sealed DEV/CAL refusals only."""
import json,zipfile,hashlib
from pathlib import Path
import numpy as np
H=Path(__file__).resolve().parent;p=H/'private/twin.zip'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='e8801de3a98d3db2b48fccf0be4d681879a1441f5732ac6fbee1c48a05b49167'
z=zipfile.ZipFile(p)
out={}
for phase in ['dev','cal']:
    j=json.loads((H/f'real_{phase}.json').read_text())
    failures=[]
    for name,why in j['refused']:
        a=np.loadtxt(z.open(name));dt=np.diff(a[:,0])
        failures.append(dict(file=name,rows=len(a),cols=a.shape[1],duplicate_steps=int((dt==0).sum()),reverse_steps=int((dt<0).sum()),nonfinite=int((~np.isfinite(a)).sum())))
    out[phase]=dict(accepted=len(j['rows']),refused=len(failures),duplicate_files=sum(f['duplicate_steps']>0 for f in failures),reverse_files=sum(f['reverse_steps']>0 for f in failures),nonfinite_files=sum(f['nonfinite']>0 for f in failures),total_duplicate_steps=sum(f['duplicate_steps'] for f in failures),total_reverse_steps=sum(f['reverse_steps'] for f in failures),bad_shape=sum(f['cols']!=9 for f in failures))
(H/'source_twin_refusal_audit.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(out)
