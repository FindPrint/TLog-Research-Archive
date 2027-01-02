import argparse
from functools import lru_cache
from pathlib import Path
import numpy as np
from scipy.special import gammainc,gammaln
from scipy.linalg import toeplitz,cholesky
N=128;SEED=1320207;SCALES=(48,80,128);DIMS=tuple(range(1,11))+(3.5,4.5,5.5,6.5)
TRAIN_A=(1.5,2.,2.25,3.);TRANSFER_A=(1.75,2.75,3.25)
def p_return(r,t):
    t=np.asarray(t,float);out=np.ones(t.shape);m=t>0
    out[m]=np.exp(gammaln(r+1)-r*np.log(t[m]))*gammainc(r,t[m])
    return out
@lru_cache(None)
def chol(r,dt):
    return cholesky(toeplitz(p_return(r,np.arange(N)*dt)),lower=True)
def draw(r,dt,noise):return chol(r,dt)@noise
def label(D,a):return 0 if D<2*a else 2 if D>2*a else 1
def build():
    rng=np.random.default_rng(SEED);rows=[];group=0
    def row(D,a,sp,dt,cx,rr,r_obs,noise,group,alias):
        obs=draw(r_obs,dt,noise)
        if rr:obs=np.round(obs/rr)*rr
        return dict(group=group,split=sp,label=label(D,a),D=float(D),a=float(a),ratio=D/a,observed_ratio=r_obs,dt=float(dt),context=cx,resolution=float(rr),alias=alias,observed=obs)
    for sp in ('DEV','CAL','HELD','TRANSFER'):
     for ia,a in enumerate(TRANSFER_A if sp=='TRANSFER' else TRAIN_A):
      for i,D in enumerate(DIMS):
       dt=2 if sp=='TRANSFER' and (i+ia)%3==0 else 1
       rr=.1 if sp=='HELD' and (i+ia)%3==0 else 0
       cx='stride2' if dt==2 else 'quantized' if rr else 'nominal'
       rows.append(row(D,a,sp,dt,cx,rr,D/a,rng.normal(size=N),group,'none'));group+=1
    # Paired pure alias vs hidden observation law; no primary training/eval.
    for p,q in [((3,1.5),(4,2.)),((4,1.5),(8,3.)),((3,3.),(2,2.)),((4.5,2.25),(6,3.)),
                ((2,2.),(6,2.)),((8,2.),(2,2.)),((3,1.5),(6,1.5)),((5,2.5),(3,2.5))]:
      noise=rng.normal(size=N);r=p[0]/p[1];kind='spectral_alias' if r==q[0]/q[1] else 'hidden_instrument_alias'
      for D,a in (p,q):rows.append(row(D,a,'ALIAS',1,kind,0,r,noise,group,kind))
      group+=1
    for i in range(8):
      a=TRAIN_A[i%4];D=2*a
      for j in range(2):rows.append(row(D,a,'NULL',1,'matched_marginal_null',0,2.,rng.normal(size=N),group,'null_pair'))
      group+=1
    return {k:np.asarray([r[k] for r in rows]) for k in rows[0]}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);a=p.parse_args();np.savez_compressed(a.output,**build())
