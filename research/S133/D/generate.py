import argparse
from pathlib import Path
import numpy as np
N=128;NMODE=64;SEED=1330207;SCALES=(48,80,128)
def bank(q,rel,a,beta,L,floor,dt,innovation,init):
    # Equal quantile weights of density k^(D+beta-1), support [1/L,1].
    r=q+1+rel;D=r*a-beta
    e=D+beta
    u=(np.arange(NMODE)+.5)/NMODE
    k=(L**(-e)+(1-L**(-e))*u)**(1/e)
    rates=floor+k**a-L**(-a)
    phi=np.exp(-rates*dt);scale=np.sqrt(-np.expm1(-2*rates*dt))
    x=np.empty((N,NMODE));x[0]=init
    for t in range(1,N):x[t]=phi*x[t-1]+scale*innovation[t]
    passive=x.sum(axis=1)/np.sqrt(NMODE)
    response=np.exp(-np.arange(N)[:,None]*dt*rates[None,:]).mean(axis=1)
    return D,a,beta,r,rates,passive,response
def build():
 rng=np.random.default_rng(SEED);rows=[];g=0
 for sp in ('DEV','CAL','HELD','TRANSFER'):
  for j in range(12):
   tr=sp=='TRANSFER';q=((.25,.75,1.25,1.75) if tr else (.5,1.,1.5,2.))[j%4]
   levels=((-1,0),(0,1),(-1,1))[j%3];delta=(.45,.6,.75)[(j//3)%3]
   a0=((1.25,2.75) if tr else (1.5,2.,2.5))[j%(2 if tr else 3)]
   a1=((2.75,1.25) if tr else (2.5,1.5,2.))[j%(2 if tr else 3)]
   beta0=(-.25,.25)[j%2];beta1=-beta0;L=(8,12)[j%2] if tr else (24,48)[j%2]
   floor=(.06,.12,.18)[j%3];dt=2 if tr and j%3==0 else 1
   rr=.05 if sp=='HELD' and j%3==0 else 0.
   cx=('stride2','hidden_pulse_swap','nominal')[j%3] if tr else ('quantized' if rr else 'nominal')
   banks=[]
   # The two banks share random innovations to make paired conditional effects
   # interpretable, RED uses an independently drawn set of innovations.
   eps=rng.normal(size=(N,NMODE));ini=rng.normal(size=NMODE)
   eps2=rng.normal(size=(N,NMODE));ini2=rng.normal(size=NMODE)
   sensor=rng.normal(0,.006,(2,N))
   pulse_noise=rng.normal(0,.004,(2,N))
   for b,(a,beta) in enumerate(((a0,beta0),(a1,beta1))):
    x=bank(q,levels[b]*delta,a,beta,L,floor,dt,eps,ini)
    red=bank(q,levels[b]*delta,a,beta,L,floor,dt,eps2,ini2)
    banks.append(dict(D=x[0],a=x[1],beta=x[2],r=x[3],rates=x[4],raw=x[5]+sensor[0],red=red[5]+sensor[1],ideal_response=x[6],pulse=x[6]+pulse_noise[b]))
   for T in (0,1):
    for S in (0,1):
     O=T^S;pulse_target=(1-T if cx=='hidden_pulse_swap' else T)
     data=[banks[O]['raw'],banks[O]['red'],banks[pulse_target]['pulse']]
     if rr:data=[np.round(x/rr)*rr for x in data]
     x=banks[T]
     rows.append(dict(group=g,split=sp,label=levels[T]+1,T=T,S=S,O=O,pulse_target=pulse_target,
                      q=q,L=L,floor=floor,dt=float(dt),resolution=rr,context=cx,D=x['D'],a=x['a'],beta=x['beta'],r=x['r'],
                      rates=x['rates'],ideal_response=x['ideal_response'],observed=np.stack(data)))
   g+=1
 return {k:np.asarray([r[k] for r in rows]) for k in rows[0]}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);a=p.parse_args();np.savez_compressed(a.output,**build())
