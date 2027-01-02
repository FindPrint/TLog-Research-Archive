"""Simulation of paired future transition/no transition, same innovations, independent probe."""
import argparse
from pathlib import Path
import numpy as np
N=160;NOBS=128;SEED=1270207;PULSE=32;EVENT=144
SPLITS=(('DEV',4),('CAL',2),('HELD',4),('TRANSFER',4))
def gen_one(fam,label,level,trans,innov,driver,x0,sgn,probe,alias=False):
 x=np.zeros(N);x[0]=x0;phase=x0
 trajectory=np.zeros(N)
 for t in range(1,N):
  w=max(0,min(1,(t-24)/103)) if label and not alias else 0.
  ev=bool(label and t>=EVENT)
  inp=sgn*(.02 if fam==5 else .5) if probe and t==PULSE else 0.
  if fam==0:
   lim=(1.35 if trans else 1.2)+w*((1.8,3.)[level]-1.2)
   if ev:lim=8.
   v=x[t-1]+.27*innov[t]+inp
   x[t]=lim-abs((v+lim)%(4*lim)-2*lim);trajectory[t]=lim
  elif fam==1:
   start=.88 if trans else .92;r=start+w*((.7,.35)[level]-start);r=.05 if ev else r
   x[t]=r*x[t-1]+np.sqrt(1-r*r)*innov[t]+inp;trajectory[t]=r
  elif fam==2:
   a=w*(.035,.1)[level]
   phase+=(.19 if trans else .16)+a*np.sin(.055*t)+inp
   if ev:phase+=.12
   x[t]=np.sin(phase)+.025*innov[t];trajectory[t]=a
  elif fam==3:
   start=.52 if trans else .45;r=start+w*((.8,.96)[level]-start);r=1.015 if ev else r
   x[t]=r*x[t-1]+.3*innov[t]+inp;trajectory[t]=r
  elif fam==4:
   a=w*(.35,.85)[level];a=1.2 if ev else a
   x[t]=(.42 if trans else .3)*x[t-1]+.5*driver[t-1]+a*(driver[t-1]**2-1)+.2*innov[t]+inp;trajectory[t]=a
  elif fam==5:
   start=3.35 if trans else 3.25;r=start+w*((3.5,3.8)[level]-start);r=3.93 if ev else r
   x[t]=r*x[t-1]*(1-x[t-1])+inp;trajectory[t]=r
   assert 0<=x[t]<=1
  else:raise ValueError(fam)
 return x,trajectory
def build():
 rng=np.random.default_rng(SEED);rows=[];g=0
 def group(fam,split,rep,context,kind,level):
  nonlocal g
  trans=split=='TRANSFER';innov=rng.standard_t(5,N)*np.sqrt(3/5) if trans else rng.normal(size=N);driver=rng.standard_t(5,N)*np.sqrt(3/5) if trans else rng.normal(size=N)
  init=rng.uniform(.2,.7) if fam==5 else rng.uniform(-.5,.5)
  sgn=int(rng.choice([-1,1]));measurement=rng.normal(0,.012 if trans else .004,N)
  batch=[]
  for y in (0,1):
   x,p=gen_one(fam,y,level,trans,innov,driver,init,sgn,False,kind=='alias')
   xp,_=gen_one(fam,y,level,trans,innov,driver,init,sgn,True,kind=='alias')
   true=x.copy();probe=xp.copy();passive=true[:NOBS]+measurement[:NOBS];treated=probe[:NOBS]+measurement[:NOBS];rr=0.
   if context=='orientation_declared':passive=-(-passive);treated=-(-treated)
   elif context=='quantized':rr=.25;passive=np.round(passive/rr)*rr;treated=np.round(treated/rr)*rr
   elif context=='missing':passive[70]=np.nan;treated[70]=np.nan
   batch.append(dict(group=g,split=split,label=y,family=fam,level=level,rep=rep,context=context,kind=kind,passive=passive,treated=treated,response=treated-passive,parameter=p,true=true,probe=probe,innovation=innov,driver=driver,measurement_noise=measurement,pulse_sign=sgn,pulse_amplitude=.02 if fam==5 else .5,resolution=rr))
  if context=='hidden_frame':
   # Exact observational alias induced by unqualified instrument: shared passive and probe.
   for k in ('passive','treated','response'):batch[0][k]=batch[1][k].copy()
  rows.extend(batch);g+=1
 for split,reps in SPLITS:
  for fam in range(6):
   for rep in range(reps):
    cx=('nominal','quantized','hidden_frame','missing')[rep] if split=='TRANSFER' else ('orientation_declared' if split=='HELD' and rep>=2 else 'nominal')
    group(fam,split,rep,cx,'principal',rep%2)
 for fam in range(6):group(fam,'HELD',0,'nominal','alias',1)
 return {k:np.asarray([r[k] for r in rows]) for k in rows[0]}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);a=p.parse_args();np.savez_compressed(a.output,**build())
