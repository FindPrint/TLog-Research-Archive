"""Secondary descriptive summaries, no adoption gates or model fitting."""
from pathlib import Path
import json, numpy as np
P=Path(__file__).resolve().parent
b=json.loads((P/'HELD/BATTERIES.json').read_text())
f=json.loads((P/'HELD/FITS.json').read_text())
out={}
for p in (1,2,3):
    r=[z for z in f if z['p']==p and z['condition']!=0]
    out[f'p{p}_acquisition']={k:{'errors':sum(np.sign(z[k])!=z['condition'] for z in r),'N':len(r)} for k in ('red','complementary','direct')}
for r in ('native','F3'):
    for k in ('TwoNN','LevinaBickel'):
        rr=[z for z in b if z['route']==r and z['observation']=='calibrated']
        v={}
        for n,h in sorted({(z['n'],z['duration']) for z in rr}):
            for s in (-1,0,1):
                z=[z['fields'][k] for z in rr if z['n']==n and z['duration']==h and z['condition']==s]
                zz=[x for x in z if x is not None]
                v[f'{n}_{h}_{s}']={'N':len(z),'finite':len(zz),'median':float(np.median(zz)) if zz else None,'d_lt4':sum(x<4 for x in zz),'d_gt4':sum(x>4 for x in zz)}
        changes={}
        main={(z['seed'],z['condition']):z['fields'][k] for z in rr if z['n']==128 and z['duration']==8}
        for n,h in sorted({(z['n'],z['duration']) for z in rr}-{(128,8)}):
            x=[(main[(z['seed'],z['condition'])],z['fields'][k]) for z in rr if z['n']==n and z['duration']==h]
            x=[(u,vv) for u,vv in x if u is not None and vv is not None]
            changes[f'{n}_{h}']={'common':len(x),'sign_change_4':sum(np.sign(u-4)!=np.sign(vv-4) for u,vv in x)}
        out[r+'_'+k]={'views':v,'changes_vs_128_8':changes}
(P/'DESCRIPTIVE.json').write_text(json.dumps(out,sort_keys=True,indent=2,default=lambda x:int(x))+'\n')
