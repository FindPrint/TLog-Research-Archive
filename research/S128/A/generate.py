"""New synthetic event/no event pairs with independent probe innovations and instrument noise."""
import numpy as np,argparse
from pathlib import Path
SEED=1280207;N=192;EVENT=128;PULSES=(32,64,96)
CUTS=(64,96,128,144,192);LENS=(48,80,128)
def simulate(family,y,level,trans,innov,x0,pulse=None,sign=1,alias=False):
    x=np.zeros(N);x[0]=x0;phase=x0;traj=np.zeros(N)
    for t in range(1,N):
      w=max(0,min(1,(t-20)/107)) if y and not alias else 0.
      jump=y and t>=EVENT
      impulse=.5*sign if t==pulse else 0
      if family==0:
        bound=(1.2 if not trans else 1.45)+w*(.8 if level==0 else 1.7)
        if jump:bound=5
        v=x[t-1]+.30*innov[t]+impulse
        x[t]=bound-abs((v+bound)%(4*bound)-2*bound);traj[t]=bound
      elif family==1:
        rho=(.43 if not trans else .52)+w*(.32 if level==0 else .49)
        mu=0
        if jump:rho=.3;mu=1.4
        x[t]=rho*x[t-1]+(1-rho)*mu+.27*innov[t]+impulse;traj[t]=rho
      else:
        speed=(.15 if not trans else .19)+w*(.028 if level==0 else .085)*np.sin(.055*t)
        if jump:speed=.34
        phase+=speed+.025*innov[t]+impulse
        x[t]=np.sin(phase);traj[t]=speed
    return x,traj
def build():
    rng=np.random.default_rng(SEED);rows=[];g=0
    def group(f,sp,rep,kind):
      nonlocal g
      trans=sp=='TRANSFER';context=['transfer','quantized','hidden_frame','missing'][rep] if trans else 'nominal'
      level=rep%2;innov=rng.standard_t(5,N)*np.sqrt(3/5) if trans else rng.normal(size=N)
      x0=rng.uniform(-.5,.5);signs=rng.choice([-1,1],size=3);noise=0.018 if trans else .009
      # Independent process innovations after each pulse. Independent sensor noise across all acquisitions.
      probeinnov=[rng.standard_t(5,N)*np.sqrt(3/5) if trans else rng.normal(size=N) for p in PULSES]
      batch=[]
      for y in (0,1):
        true,param=simulate(f,y,level,trans,innov,x0,alias=kind=='alias')
        obs=true+rng.normal(0,noise,N);raw_probes=[];resp=[];res=.25 if context=='quantized' else 0.
        if res:obs=np.round(obs/res)*res
        for j,p in enumerate(PULSES):
          ii=innov.copy();ii[p:]=probeinnov[j][p:]
          xx,_=simulate(f,y,level,trans,ii,x0,p,int(signs[j]),kind=='alias')
          ob=xx+rng.normal(0,noise,N)
          if res:ob=np.round(ob/res)*res
          raw_probes.append(ob[p-16:p+32]);resp.append(ob[p-16:p+32]-obs[p-16:p+32])
        if context=='missing':
          obs[90]=np.nan
          for j,p in enumerate(PULSES):
            if p-16<=90<p+32:
              raw_probes[j][90-(p-16)]=np.nan;resp[j][90-(p-16)]=np.nan
        batch.append(dict(group=g,split=sp,kind=kind,label=y,family=f,level=level,rep=rep,context=context,resolution=res,passive=obs,probe=raw_probes,response=resp,true=true,parameter=param,innovation=innov,probe_innov=probeinnov,pulse_signs=signs))
      if context=='hidden_frame':
        for k in ('passive','probe','response'):batch[0][k]=np.array(batch[1][k],copy=True)
      if kind=='alias':
        # Make measurements exactly observationally identical before the scheduled event.
        batch[0]['passive'][:EVENT]=batch[1]['passive'][:EVENT]
        for k in ('probe','response'):batch[0][k]=np.array(batch[1][k],copy=True)
      rows.extend(batch);g+=1
    for split,n in [('DEV',5),('CAL',3),('HELD',6),('TRANSFER',4)]:
      for f in range(3):
        for rep in range(n):group(f,split,rep,'principal')
    for f in range(3):group(f,'HELD',0,'alias')
    return {k:np.array([r[k] for r in rows]) for k in rows[0]}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args();np.savez_compressed(a.out,**build())
