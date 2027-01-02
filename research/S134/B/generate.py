import argparse
from pathlib import Path
import numpy as np
N=128;P=10;BLOCK=16;SCALES=(48,80,128);SEED=1340207
def build():
 rng=np.random.default_rng(SEED);rows=[];group=0
 for sp in ('DEV','CAL','HELD','TRANSFER'):
  for lo in range(1,6):
   for rep in range(2):
    # Independent continuous values, shared exact marginal in every block.
    latent=np.empty((N,P))
    for j in range(0,N,BLOCK):
     vals=rng.normal(size=BLOCK)
     for k in range(P):latent[j:j+BLOCK,k]=rng.permutation(vals)
    quant=.1 if sp=='HELD' and rep==1 else 0.
    cx=('noise_declared' if rep==0 else ('hidden_noise' if lo%2 else 'hidden_alignment')) if sp=='TRANSFER' else ('quantized' if quant else 'nominal')
    eps=.02 if cx=='noise_declared' else .05 if quant else 0.
    # Same order permutation choices shared across both D supports.
    perms=[rng.permutation(BLOCK) for _ in range(N//BLOCK)]
    for high,D in enumerate((lo,11-lo)):
     # First x0 always uses latent0; other columns randomized but D active.
     alloc=np.r_[0,rng.permutation(np.arange(1,P)%D)]
     true=latent[:,alloc]
     assert len(set(alloc))==D
     received=true.copy()
     if quant:received=np.round(received/quant)*quant
     if cx in ('noise_declared','hidden_noise'):received+=rng.uniform(-.02,.02,received.shape)
     elif cx=='hidden_alignment':
      for j in range(0,N,BLOCK):
       for k in range(1,P):received[j:j+BLOCK,k]=received[j:j+BLOCK,k][rng.permutation(BLOCK)]
     for order in (0,1):
      ix=np.concatenate([j+(np.argsort(received[j:j+BLOCK,0],kind='stable') if order==0 else perms[j//BLOCK]) for j in range(0,N,BLOCK)])
      rows.append(dict(group=group,split=sp,D=D,high=high,order=order,context=cx,quant=quant,eps=eps,allocation=alloc,true=true[ix],observed=received[ix]))
    group+=1
 return {k:np.asarray([r[k] for r in rows]) for k in rows[0]}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);a=p.parse_args();np.savez_compressed(a.output,**build())
