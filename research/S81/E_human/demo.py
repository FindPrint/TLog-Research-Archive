"""Create synthetic data for GUIDE_FR.md, never overwrite an existing input."""
import json,pathlib,numpy as np
p=pathlib.Path('.')
rng=np.random.default_rng(8181); n=128
x=rng.normal(size=n); x[64:]+=0.5
y=rng.normal(size=n)
with (p/'demo_series.csv').open('x',encoding='utf-8') as f:
    np.savetxt(f,np.column_stack((np.arange(n),x,y)),delimiter=',',header='t,x,y',comments='')
with (p/'demo_cloud.npy').open('xb') as f:
    np.save(f,rng.normal(size=(768,3)))
with (p/'demo_prefix.json').open('x',encoding='utf-8') as f:
    json.dump(dict(values=x.tolist(),cutoff=64,order='ordered_time',dt=1,clock_provenance='synthetic fixture',backend='f3'),f,allow_nan=False)
