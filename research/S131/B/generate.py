import argparse
from pathlib import Path
import numpy as np
N=256;SEED=1310207;EVENT=224;TIMES=(95,159,223);SCALES=(48,80,96)
SPLITS=('DEV','CAL','HELD','TRANSFER')

def path(fam,label,rep,trans,e,z,init,stride):
    # Underlying latent steps; ramp applies relative to the observation clock,
    # not equivalent physical duration under stride2. Every observed sample
    # is a point reading, never a hidden block average.
    n=N*stride; x=np.zeros(n); x[0]=init; y=.13; phase=init; var=.15; par=np.zeros(n)
    for t in range(1,n):
        tt=t/stride
        w=max(0,min(1,(tt-96)/127)) if label else 0.
        ev=label and tt>=EVENT
        strength=(.7,.85,1.)[rep]
        if fam==0: # tilting double well
            b=(.12 if trans else .08)+w*.65*strength+(.8 if ev else 0)
            u=x[t-1]; x[t]=u+.05*(u-u**3+b)+(.10 if trans else .075)*e[t];par[t]=b
        elif fam==1: # volatility feedback plus intermittent envelope
            a=.27+w*.42*strength+(.12 if ev else 0)
            var=.03+(.51 if trans else .48)*var+a*x[t-1]**2
            var=min(var,16.)
            x[t]=np.sqrt(var)*(1+.28*np.sin(.17*t))*e[t];par[t]=a
        elif fam==2: # nonlinear phase locking
            k=.12+w*.32*strength+(.1 if ev else 0)
            phase += (.35 if trans else .31)-k*np.sin(phase)+.035*e[t]
            x[t]=np.sin(phase)+.05*z[t];par[t]=k
        elif fam==3: # cubic stable return, relaxation slows
            lam=(.7 if trans else .6)-w*.53*strength-(.06 if ev else 0)
            u=x[t-1];x[t]=u-.12*(lam*u+.08*u**3)+(.12 if trans else .1)*e[t];par[t]=lam
        elif fam==4: # delayed nonlinear coupling
            k=.1+w*.62*strength+(.15 if ev else 0)
            y=.64*y+.32*z[t]+k*np.tanh(x[max(0,t-3)])
            x[t]=.25*x[t-1]+.7*np.tanh(y)+(.15 if trans else .1)*e[t];par[t]=k
        elif fam==5: # Hénon-type bounded regime family, clipping only guard
            a=(1.12 if trans else 1.05)+w*.25*strength+(.04 if ev else 0)
            u=x[t-1]; nxt=1-a*u*u+y
            # Explicit guarded dynamics to preserve finite observed support.
            x[t]=np.clip(nxt,-1.6,1.6); y=.25*u;par[t]=a
        else: raise ValueError(fam)
    return x[::stride],par[::stride]

def build():
    rng=np.random.default_rng(SEED);rows=[];group=0
    for sp in SPLITS:
      for fam in range(6):
       for rep in range(3):
        trans=sp=='TRANSFER'
        cx=('stride2','hidden_alias','missing')[rep] if trans else ('quantized' if sp=='HELD' and rep==2 else 'nominal')
        stride=2 if cx=='stride2' else 1
        n=N*stride
        e=rng.standard_t(7,n)*np.sqrt(5/7) if trans else rng.normal(size=n)
        z=rng.normal(size=n)
        init=rng.uniform(-.25,.25)
        m=rng.normal(0,.02 if trans else .007,N)
        batch=[]
        for label in (0,1):
            x,par=path(fam,label,rep,trans,e,z,init,stride)
            obs=x+m;rr=0.
            if cx=='quantized':rr=.05;obs=np.round(obs/rr)*rr
            if cx=='missing':obs[165]=np.nan
            batch.append(dict(group=group,split=sp,label=label,family=fam,rep=rep,level=rep,context=cx,observed=obs,true=x,parameter=par,resolution=rr,dt=float(stride)))
        if cx=='hidden_alias':batch[0]['observed']=batch[1]['observed'].copy()
        rows.extend(batch);group+=1
    return {k:np.asarray([r[k] for r in rows]) for k in rows[0]}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);a=p.parse_args();np.savez_compressed(a.output,**build())
