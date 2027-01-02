import argparse
from pathlib import Path
import numpy as np
N=256;SEED=1280207;EVENT=224;TIMES=(127,159,191,223);SCALES=(48,80,128)
SPLITS=('DEV','CAL','HELD','TRANSFER')
def path(fam,label,level,transfer,e,z,init):
 x=np.zeros(N);x[0]=init;phase=init;par=np.zeros(N)
 for t in range(1,N):
  w=max(0,min(1,(t-96)/127)) if label else 0.;ev=label and t>=EVENT
  if fam==0:
   b=(1.65 if transfer else 1.5)+w*((2.5,5.)[level]-1.5);b=9 if ev else b
   v=x[t-1]+.32*e[t];x[t]=b-abs((v+b)%(4*b)-2*b);par[t]=b
  elif fam==1:
   p0=.89 if transfer else .92;r=p0+w*((.75,.25)[level]-p0);r=.05 if ev else r
   x[t]=r*x[t-1]+np.sqrt(1-r*r)*e[t];par[t]=r
  elif fam==2:
   a=w*(.03,.1)[level];phase+=(.20 if transfer else .18)+a*np.sin(.043*t)+(.1 if ev else 0.)
   x[t]=np.sin(phase)+(.06 if transfer else .025)*e[t];par[t]=a
  elif fam==3:
   p0=.52 if transfer else .45;r=p0+w*((.8,.96)[level]-p0);r=1.015 if ev else r
   x[t]=r*x[t-1]+.3*e[t];par[t]=r
  elif fam==4:
   a=w*(.3,.8)[level];a=1.2 if ev else a
   x[t]=(.4 if transfer else .32)*x[t-1]+.45*z[t-1]+a*(z[t-1]**2-1)+.25*e[t];par[t]=a
  elif fam==5:
   p0=3.32 if transfer else 3.2;r=p0+w*((3.5,3.85)[level]-p0);r=3.94 if ev else r
   x[t]=r*x[t-1]*(1-x[t-1]);par[t]=r
  else:raise ValueError(fam)
 return x,par
def build():
 rng=np.random.default_rng(SEED);rows=[];group=0
 for sp in SPLITS:
  for fam in range(6):
   for rep in range(4):
    level=rep%2;trans=sp=='TRANSFER';e=rng.standard_t(5,N)*np.sqrt(3/5) if trans else rng.normal(size=N);z=rng.standard_t(5,N)*np.sqrt(3/5) if trans else rng.normal(size=N)
    init=rng.uniform(.12,.88) if fam==5 else rng.uniform(-.5,.5)
    m=rng.normal(0,.01 if trans else .004,N)
    cx=('nominal','quantized','hidden_frame','missing')[rep] if trans else ('orientation_declared' if sp=='HELD' and rep>=2 else 'nominal')
    batch=[]
    for label in (0,1):
     x,par=path(fam,label,level,trans,e,z,init)
     obs=x+m;rr=0.
     if cx=='orientation_declared':reading=-obs;obs=-reading
     elif cx=='quantized':rr=.25;reading=np.round(obs/rr)*rr;obs=reading.copy()
     elif cx=='missing':obs[165]=np.nan;reading=obs.copy()
     else:reading=obs.copy()
     batch.append(dict(group=group,split=sp,label=label,family=fam,rep=rep,level=level,context=cx,observed=obs,raw_reading=reading,true=x,parameter=par,innovation=e,driver=z,measurement=m,resolution=rr))
    if cx=='hidden_frame':
     for k in ('observed','raw_reading'):batch[0][k]=batch[1][k].copy()
    rows.extend(batch);group+=1
 return {k:np.asarray([r[k] for r in rows]) for k in rows[0]}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);a=p.parse_args();np.savez_compressed(a.output,**build())
