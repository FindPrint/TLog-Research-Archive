import argparse
from pathlib import Path
import numpy as np
N=192;P=10;SCALES=(96,192);SEED=1350207
def build():
 rng=np.random.default_rng(SEED);rows=[];group=0
 primes=np.array([2,3,5,7,11,13,17,19,23,29])
 for sp in ('DEV','CAL','HELD','TRANSFER'):
  for D in range(1,11):
   tr=sp=='TRANSFER'
   latent=rng.uniform(-1,1,(N,D));pad=np.zeros((N,P));pad[:,:D]=latent
   Q=np.linalg.qr(rng.normal(size=(P,P)))[0] if (D%2 or tr) else np.eye(P)
   clean=pad@Q
   gains=np.geomspace(1,1e-4 if tr else 1e-3,P)
   # Distortion orientation varies independently of D.
   gains=gains[rng.permutation(P)];gain=clean*gains
   quant=np.round(gain/.01)*.01
   delta=.002 if tr else .001
   noise=pad.copy()
   if D<P:noise[:,D:]=rng.uniform(-delta,delta,(N,P-D))
   # Scalar projection of continuous phase torus. This is not cloud D recovered.
   phase=rng.uniform(0,2*np.pi,D);t=np.arange(N)*(1.3 if tr else 1.)
   f=(.037 if tr else .029)*np.sqrt(primes[:D]);amp=rng.uniform(.7,1.3,D)
   raw=(np.sin(t[:,None]*f+phase)*amp).sum(1)/np.sqrt(D)
   raw+=rng.normal(0,.01,N)
   q=np.round(raw/.05)*.05
   perm=np.concatenate([raw[j:j+96][rng.permutation(96)] for j in range(0,N,96)])
   rows.append(dict(group=group,split=sp,D=D,delta=delta,gains=gains,latent=latent if D==P else pad,rotation=Q,
       clean=clean,gain=gain,quant=quant,noise=noise,series=np.stack([raw,q,perm])))
   group+=1
 return {k:np.asarray([r[k] for r in rows]) for k in rows[0]}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);a=p.parse_args();np.savez_compressed(a.output,**build())
