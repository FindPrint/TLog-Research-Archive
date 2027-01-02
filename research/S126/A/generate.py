import argparse,math
from pathlib import Path
import numpy as np
N=128;T=256;SEED=1260207
LABELS=('C1_BOUND','C2_ROUGH','C3_PHASE','C4_RELAX','C5_COUPLING','C6_LOGISTIC','C7_NULL')
SPLITS=(('DEV',6),('CAL',2),('HELD',4),('TRANSFER',4))
def component(family,post,level,transfer,rng):
 def noise(n):
  return rng.standard_t(5,n)*np.sqrt(3/5) if transfer else rng.standard_normal(n)
 x=np.zeros(T);c=np.zeros(N);o=0.
 if family==0:
  limit=(3,7)[level] if post else (2 if transfer else 1.5)
  eps=.4*noise(T)
  for j in range(1,T):
   b=(.94 if transfer else 1.)*x[j-1]+eps[j]
   x[j]=limit-abs((b+limit)%(4*limit)-2*limit)
  o=limit
 elif family==1:
  taps=(2,1)[level] if post else (7 if transfer else 3)
  h=np.array([math.comb(taps-1,j) for j in range(taps)],float);h/=np.linalg.norm(h)
  x=np.convolve(noise(T+taps-1),h,mode='valid');o=taps
 elif family==2:
  phase=rng.uniform(0,2*np.pi,2);t=np.arange(T);amp=(.6,1.4)[level] if post else 0
  x=np.sin((.19 if transfer else .15)*t+phase[0]+amp*np.sin((.048 if transfer else .035)*t+phase[1]))+(.08 if transfer else .025)*noise(T);o=amp
 elif family==3:
  rr=(.78,.94)[level] if post else (.65 if transfer else .55);angle=.55 if transfer else .35
  eps=.3*noise(T)
  for j in range(2,T):x[j]=2*rr*np.cos(angle)*x[j-1]-rr*rr*x[j-2]+eps[j]
  o=rr
 elif family==4:
  z=noise(T);amp=(.25,.65)[level] if post else 0;eps=(.35 if transfer else .2)*noise(T)
  for j in range(1,T):x[j]=(.45 if transfer else .3)*x[j-1]+.5*z[j-1]+amp*(z[j-1]**2-1)+eps[j]
  c=z[-N-1:-1]**2-1;o=amp
 elif family==5:
  rr=((3.6,3.95) if transfer else (3.57,3.97))[level] if post else (3.45 if transfer else 3.3)
  x[0]=rng.uniform(.25,.75) if transfer else rng.uniform(.1,.9)
  for j in range(1,T):x[j]=rr*x[j-1]*(1-x[j-1])
  o=float(np.log(np.maximum(abs(rr*(1-2*x[-N:])),np.finfo(float).tiny)).mean())
  x+= (.012 if transfer else .004)*noise(T)
 else:raise ValueError(family)
 return x[-N:],c,o
def build():
 rng=np.random.default_rng(SEED);data=[];g=0
 def add(split,lab,family,level,rep,cx,kind,pre,post,g):
  x=np.stack((pre[0],post[0]));control=np.stack((pre[1],post[1]));oracle=np.array((pre[2],post[2]));reading=x.copy();observed=x.copy();res=0.
  if cx=='orientation_declared':reading=-x;observed=-reading
  elif cx=='quantized':res=.25;reading=np.round(x/res)*res;observed=reading.copy()
  elif cx=='hidden_gain_drift':reading[1]=1.7*x[1]+np.linspace(0,.9,N);observed=reading.copy()
  elif cx=='missing':reading[1,54]=np.nan;observed=reading.copy()
  data.append((g,split,lab,family,level,rep,cx,kind,observed,reading,x,control,oracle,res))
 for split,nr in SPLITS:
  for f in range(6):
   for rep in range(nr):
    level=rep%2;transfer=split=='TRANSFER'
    cx=('nominal','nominal','orientation_declared','orientation_declared')[rep] if split=='HELD' else (('nominal','quantized','hidden_gain_drift','missing')[rep] if transfer else 'nominal')
    pre=component(f,False,level,transfer,rng);post=component(f,True,level,transfer,rng);null=component(f,False,level,transfer,rng)
    add(split,f,f,level,rep,cx,'principal',pre,post,g);add(split,6,f,level,rep,cx,'principal',pre,null,g);g+=1
 for j in range(8):
  f0,f1=(0,3) if j<4 else (1,4)
  p0=component(f0,False,1,False,rng);p1=component(f1,False,1,False,rng);q0=component(f0,True,1,False,rng);q1=component(f1,True,1,False,rng)
  pre=(p0[0]+p1[0],np.zeros(N),0.);post=(q0[0]+q1[0],np.zeros(N),0.)
  add('HELD',-1,f0,1,j%4,'nominal','mixture',pre,post,g);g+=1
 for j in range(8):
  pre=component(3,False,1,False,rng);post=component(3,True,1,False,rng)
  add('HELD',3,3,1,j%4,'nominal','alias',pre,post,g);add('HELD',6,3,1,j%4,'nominal','alias',pre,post,g);g+=1
 keys=('group','split','label','family','level','rep','context','kind','observed','raw_reading','true_signal','control','oracle','resolution')
 return {k:np.asarray(v) for k,v in zip(keys,zip(*data))}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);a=p.parse_args();np.savez_compressed(a.output,**build())
