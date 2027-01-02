import argparse
from pathlib import Path
import numpy as np
N=192;SEED=1360207;SCALES=(64,128,192);TIMES=(191,383)
SPLITS=('DEV','CAL','HELD','TRANSFER');CONTEXTS=('THERMAL','PERIODIC','COMPLEX','ARTIFACT')
def gen(fam,label,phase,trans,e,phase0,initial):
    h=phase*label
    if fam in (0,3):
        phi=(.60 if trans else .45)+h*(.24 if fam==0 else .38)
        x=np.empty(len(e));x[0]=initial
        for i in range(1,len(e)):x[i]=phi*x[i-1]+.30*e[i]
        return x,phi
    if fam==1:
        omega=(.29 if trans else .42)-h*.115
        t=np.arange(len(e));return np.sin(omega*t+phase0)+.22*np.sin(2*omega*t+phase0)+.12*e,omega
    r=(3.64 if trans else 3.55)+h*.16
    x=np.empty(len(e));x[0]=.31+.05*np.tanh(initial)
    for i in range(1,len(e)):x[i]=r*x[i-1]*(1-x[i-1])
    return x+.018*e,r
def build():
 rng=np.random.default_rng(SEED);rows=[];group=0
 for split in SPLITS:
  for fam in range(4):
   for rep in range(8):
    tr=split=='TRANSFER';stride=2 if tr and rep%2==0 else 1;rr=.025 if tr and rep%2 else 0.
    n=N*stride;e=[rng.standard_t(6,n)*np.sqrt(4/6) if tr else rng.normal(size=n) for i in range(2)]
    ph=rng.uniform(0,6.28);ini=rng.normal();gg=rng.uniform(1.25,1.8);batch=[]
    for label in (0,1):
      xx=[];yy=[];params=[]
      for phase in (0,1):
       x,p=gen(fam,label,phase,tr,e[phase],ph,ini)
       gain=gg if not label and phase and fam==3 else 1.
       y=x[::stride]*gain
       if rr:y=np.round(y/rr)*rr
       xx.extend(x[::stride]);yy.extend(y);params.append(p)
      ctx=CONTEXTS[(fam+1)%4] if tr and rep in (2,3) else CONTEXTS[fam]
      stress='ALIAS' if tr and rep<2 else ('WRONG_CONTEXT' if tr and rep in (2,3) else 'NOMINAL')
      batch.append(dict(group=group,split=split,label=label,family=fam,context=ctx,stress=stress,observed=yy,true=xx,parameter=params,resolution=rr,dt=float(stride),rep=rep))
    if tr and rep<2:batch[0]['observed']=batch[1]['observed'].copy()
    rows.extend(batch);group+=1
 return {k:np.asarray([r[k] for r in rows]) for k in rows[0]}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);a=p.parse_args();np.savez_compressed(a.output,**build())
