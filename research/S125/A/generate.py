"""Synthetic, parameter-defined interventions. Not a physical validation."""
import argparse
from pathlib import Path
import numpy as np
N=128; BURN=128; T=N+BURN; SEED=1250207
LABELS=('C1_BOUND','C2_ROUGH','C3_GEOMETRY','C4_RETURN','C5_NONLINEAR','C6_LOGISTIC','C7_NULL')
CONTEXTS=('nominal','orientation_declared','hidden_gain_drift','quantized')
def ar(rng,rho,sigma):
 e=rng.normal(0,sigma,T);x=np.zeros(T)
 for j in range(1,T):x[j]=rho*x[j-1]+e[j]
 return x[-N:]
def component(label,post,level,rng):
 z=rng.normal(0,1,T);extra=np.zeros(N);oracle=0.
 if label==0:
  L=(4.,12.)[level] if post else 2.
  x=np.zeros(T);e=rng.normal(0,.45,T)
  for j in range(1,T):
   v=x[j-1]+e[j]
   x[j]=L-abs((v+L)%(4*L)-2*L)
  # Reflection formula: L-abs((v+L)%4L-2L) maps v in [-L,L] to v.
 elif label==1:
  r=(.8,.2)[level] if post else .96
  x=ar(rng,r,np.sqrt(1-r*r));return x,extra,r
 elif label==2:
  t=np.arange(T);p=rng.uniform(0,2*np.pi,2);a=(.3,1.)[level] if post else 0.
  x=np.sin(.175*t+p[0])+a*np.sin(.175*np.sqrt(2)*t+p[1])+rng.normal(0,.035,T);oracle=a
 elif label in (3,6):
  r=(.75,.96)[level] if post and label==3 else (.45 if label==3 else .65)
  return ar(rng,r,.35),extra,r
 elif label==4:
  a=(.3,.8)[level] if post else 0.;x=np.zeros(T);e=rng.normal(0,.25,T)
  for j in range(2,T):x[j]=.45*x[j-1]+.5*z[j-1]+a*z[j-1]*z[j-2]+e[j]
  extra=z[-N-2:-2];oracle=a
  # Aligned product for t in the window is z[t-1]*z[t-2]; expose product directly.
  extra=z[-N-1:-1]*z[-N-2:-2]
 elif label==5:
  r=(3.55,3.93)[level] if post else 3.2;x=np.zeros(T);x[0]=rng.uniform(.1,.9)
  for j in range(1,T):x[j]=r*x[j-1]*(1-x[j-1])
  oracle=float(np.log(np.maximum(abs(r*(1-2*x[-N:])),np.finfo(float).tiny)).mean())
  x=x+rng.normal(0,.005,T)
 else:raise ValueError(label)
 return x[-N:],extra,oracle
def build():
 rng=np.random.default_rng(SEED);data=[]
 def add(g,split,lab,level,rep,ctx,kind='principal',override=None):
  if override is None:
   xs=[];controls=[];oracles=[]
   for post in (False,True):
    if kind=='mixture':
     a,_,o=component(2,post,1,rng);b,_,u=component(3,post,1,rng);x=a+b;control=np.zeros(N);oracle=u
    else:x,control,oracle=component(lab,post,level,rng)
    xs.append(x);controls.append(control);oracles.append(oracle)
   x=np.array(xs);control=np.array(controls);oracle=np.array(oracles)
  else:x,control,oracle=override
  observed=x.copy();raw_reading=x.copy();resolution=0.
  if ctx=='orientation_declared':raw_reading=-x;observed=-raw_reading
  elif ctx=='hidden_gain_drift':
   raw_reading[1]=1.8*x[1]+np.linspace(0,1.5,N);observed=raw_reading.copy()
  elif ctx=='quantized':
   resolution=.5;raw_reading=np.round(x/resolution)*resolution;observed=raw_reading.copy()
  data.append((g,split,lab,level,rep,ctx,kind,observed,raw_reading,x,control,oracle,resolution))
 for split in ('DEV','HELD'):
  for lab in range(7):
   for level in range(2):
    for rep in range(4):
     g=len(data);add(g,split,lab,level,rep,'nominal' if split=='DEV' else CONTEXTS[rep])
 for j in range(8):add(112+j,'HELD',-1,1,j%4,'nominal','mixture')
 for j in range(8):
  x0,_,a=component(3,False,1,rng);x1,_,b=component(3,True,1,rng);x=np.stack((x0,x1));ctrl=np.zeros_like(x);o=np.array([a,b])
  for lab in (3,6):add(120+j,'HELD',lab,1,j%4,'nominal','alias',(x,ctrl,o))
 keys=('group','split','label','level','rep','context','kind','observed','raw_reading','true_signal','control','oracle','resolution')
 return {k:np.asarray(v) for k,v in zip(keys,zip(*data))}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);a=p.parse_args();np.savez_compressed(a.output,**build())
