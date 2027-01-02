from pathlib import Path
import argparse,numpy as np
N=128
SEED=1240207
LABELS=('intrinsic','collective','instrumental')
CONTEXTS=('nominal','rotation_declared','missing_marker','hidden_bias')
def transform(a):return np.stack((-a[:,1],a[:,0]),axis=-1)
def inverse(a):return np.stack((a[:,1],-a[:,0]),axis=-1)
def build():
 rng=np.random.default_rng(SEED)
 shape=(64,3,N,2)
 data={k:np.empty(shape) for k in ('raw','fixed','mobile','control_raw','control_fixed','control_mobile')}
 data.update({k:np.empty((64,N,2)) for k in ('S0','C0','I0','Q','noise_f','noise_m','noise_control_f','noise_control_m')})
 valid=np.ones((64,3,2),bool);dirs=[];ratios=[];background=[];context=[];tau=[];reps=[]
 def bg(kind,sigma,rho):
  eps=rng.normal(0,sigma,(N,2));x=eps.copy()
  for t in range(1,N):x[t]=rho*x[t-1]+np.sqrt(1-rho*rho)*eps[t]
  return x if kind==0 else np.cumsum(x,axis=0)
 for g in range(64):
  cell=(g%32)//4;rep=g%4;kind=cell%2;ratio=(0,.5,2,8)[cell//2]
  cx='nominal' if g<32 else CONTEXTS[rep]
  S,C,I=[bg(kind,sig,rho) for sig,rho in ((.2,.35),(.15,.75),(.1,.85))]
  nf,nm,ncf,ncm=[rng.normal(0,.06,(N,2)) for _ in range(4)]
  angle=rng.uniform(-np.pi,np.pi);direction=np.array([np.cos(angle),np.sin(angle)])
  tc=(12,32)[kind];t=np.arange(N);f=np.where(t>=12,np.exp(-np.maximum(t-12,0)/tc),0.)
  q0=f[:,None]*direction
  q=q0*(ratio*max(np.linalg.norm(S),np.linalg.norm(C),np.linalg.norm(I))/np.linalg.norm(q0))
  for k,v in zip(('S0','C0','I0','Q','noise_f','noise_m','noise_control_f','noise_control_m'),(S,C,I,q,nf,nm,ncf,ncm)):data[k][g]=v
  for lab in range(3):
   a=(lab+1)%3 if cx=='hidden_bias' else lab
   r=S+C+I+q;f=I+nf+(q if a==2 else 0);m=C+I+nm+(q if a!=0 else 0)
   cr=S+C+I;cf=I+ncf;cm=C+I+ncm
   if cx=='missing_marker':m=cm=np.zeros_like(m);valid[g,lab,1]=False
   if cx=='rotation_declared':
    r,f,m,cr,cf,cm=[inverse(transform(x)) for x in (r,f,m,cr,cf,cm)]
   for k,v in zip(('raw','fixed','mobile','control_raw','control_fixed','control_mobile'),(r,f,m,cr,cf,cm)):data[k][g,lab]=v
  dirs.append(direction);ratios.append(ratio);background.append(kind);context.append(cx);tau.append(tc);reps.append(rep)
 data.update(valid=valid,direction=np.array(dirs),ratio=np.array(ratios),background=np.array(background),context=np.array(context),tau=np.array(tau),rep=np.array(reps))
 return data
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);a=p.parse_args();np.savez_compressed(a.output,**build())
