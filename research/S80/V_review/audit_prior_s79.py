"""Independent historical S79-C order/bias audit; no S80 reserve touched.
Usage: python audit_prior_s79.py --zip /path/to/S79_C_Reference4_Metrology_Public.zip
"""
import argparse,zipfile
import numpy as np
from scipy.spatial import cKDTree
from common_audit import sha,load,close,audit_zip
from pathlib import Path
def run(p):
 assert sha(p.read_bytes())=='988d6314b1cd15391c2aaac9135290a7378b81e6a2a095304b85715bb423162b'
 archive=audit_zip(p)
 with zipfile.ZipFile(p) as z:
  import json
  get=lambda n:json.loads(z.read('S79_C/'+n+'.json'))
  held=get('held/groups');dev=get('dev/groups');fit=get('dev/fit')['geometry'];geom=get('held/geometry')
 assert len(held)==80 and len(dev)==60 and len(set(q['seed'] for q in held+dev))==140
 arr=[]
 for g in held:
  rows=[]
  for v in g['views']:
   d=g['d_true'];f=v['estimates']['F3_LB'];native=v['estimates']['native_LB'];n=v['n'];used=f['points']
   a,b,c=fit['F3_LB']['coefs'];a2,b2,c2=fit['native_LB']['coefs']
   ff=a*f['value']+b+c*np.log(n/256);nn=a2*native['value']+b2+c2*np.log(n/256)
   rows.append([d,n,used,f['value'],ff,native['value'],nn])
  arr.append(rows)
 A=np.array(arr);K={name:np.mean(abs(A[:,:,col]-A[:,:,0]),axis=1) for name,col in [('f3_raw',3),('f3_cal',4),('native_raw',5),('native_cal',6)]}
 gain=K['f3_raw']-K['f3_cal'];smooth=np.array([g['family']=='smooth_graph' for g in held]);d2=A[:,0,0]==2
 # Independent paired bootstrap on cluster-level means (not the external script seed).
 rng=np.random.default_rng(8037);delta=K['native_cal']-K['f3_cal'];boot=np.mean(delta[rng.integers(0,len(delta),size=(20000,len(delta)))],axis=1)
 outcomes={384:[],768:[]};dups=0;maxerr=0.
 for g in held:
  rng=np.random.default_rng(g['seed']);L=[3,6,12,24][rng.integers(4)];d=g['d_true']
  if g['family']=='laplace_linear':
   latent=rng.laplace(0,.45,(768,d))*np.linspace(.55,1.45,d);rot=np.linalg.qr(rng.normal(size=(8,d)))[0];x=L*(latent@rot.T)
  elif g['family']=='smooth_graph':
   latent=rng.uniform(-1,1,(768,d));proj=rng.normal(size=(d,8-d));lat=np.column_stack((latent,.35*np.sin(latent@proj)));rot=np.linalg.qr(rng.normal(size=(8,8)))[0];x=L*(lat@rot)
  else:raise AssertionError(g['family'])
  for v in g['views']:
   assert sha(np.ascontiguousarray(x[:v['n']],dtype='<f8').tobytes())==v['sha']
  for n in outcomes:
   vals=[]
   for cloud in [x[:n],x[:n][::-1]]:
    # independent implementation: cKDTree and ordinary std, equivalent metric
    s=cloud[::int(np.ceil(n/420))];assert len(s)==384
    z=(s-s.mean(axis=0))/s.std(axis=0)
    ds=cKDTree(z).query(z,k=11)[0][:,1:]
    assert np.all(ds[:,0]>0)
    sums=(np.log(ds[:,-1,None])-np.log(ds[:,:-1])).sum(axis=1)
    raw=9/np.mean(sums)
    a,b,c=fit['F3_LB']['coefs'];vals.append((raw,a*raw+b+c*np.log(n/256)))
   v=next(v for v in g['views'] if v['n']==n)
   maxerr=max(maxerr,abs(vals[0][0]-v['estimates']['F3_LB']['value']))
   close(vals[0][0],v['estimates']['F3_LB']['value'])
   a,b=vals
   outcomes[n].append((abs(a[1]-b[1]),(a[0]-4)*(b[0]-4)<0,(a[1]-4)*(b[1]-4)<0, d==4 and ((abs(a[1]-4)<=.25)!=(abs(b[1]-4)<=.25))))
 order={}
 for n,lst in outcomes.items():
  v=np.array(lst);order[str(n)]={'max_abs_cal_diff':float(v[:,0].max()),'median_abs_cal_diff':float(np.median(v[:,0])),'over_025':int((v[:,0]>.25).sum()),'raw_sign_flips':int(v[:,1].sum()),'cal_sign_flips':int(v[:,2].sum()),'d4_band_switch':int(v[:,3].sum())}
 assert order['768']['over_025']==9 and order['768']['raw_sign_flips']==3 and order['768']['d4_band_switch']==4
 return dict(historical_exploratory_only=True,input_archive=archive,mae={k:float(v.mean()) for k,v in K.items()},smooth_fraction_net_gain=float(gain[smooth].sum()/gain.sum()),d2={k:float(v[d2].mean()) for k,v in K.items()},advantage_calibrated_F3=float(delta.mean()),bootstrap_independent_seed_interval=np.quantile(boot,[.025,.975]).tolist(),fixed_raw_nominal_n_doubling_shift=float(fit['F3_LB']['coefs'][2]*np.log(2)),order=order,cloud_raw_max_delta=maxerr,checks=4*80+2*80+4)
if __name__=='__main__':
 import json
 p=argparse.ArgumentParser();p.add_argument('--zip',type=Path,required=True)
 print(json.dumps(run(p.parse_args().zip),indent=2))
