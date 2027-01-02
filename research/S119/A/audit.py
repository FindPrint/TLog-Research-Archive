#!/usr/bin/env python3
"""Independent calculus/interval reconstruction of certified 50% complete endpoint."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import json,itertools,math,collections
import numpy as np
H=Path(__file__).resolve().parent
def p1():
    return list(itertools.product(('RELAX','OSC'),(.03,.09,.18),(.4,.85,.4+2*np.pi,.85+2*np.pi),(0.,np.pi/2),(.8,1.2),(.8,1.2),(-.02,0.,.02),(0.,.015)))
def p2():
    return list(itertools.product(('MONO','BI'),(.3,.6,1.2),(.2,.5,1.),(2.,4.),(32,64,128),(-.5,.5),(.8,1.2),(.8,1.2),(-.02,0.,.02),(0.,.015)))
def pair(x,lo,hi,c,d,scale):
    add=np.r_[c*scale,(c+d)*scale];return np.tile(x,2)+add,np.tile(lo,2)+add,np.tile(hi,2)+add
def independent1(state,K=8):
    M,la,omega,phase,A,g,c,d=state
    t=np.arange(32,dtype=float);ph=phase if M=='OSC' else 0.
    w=[1/(i+1) for i in range(12)];w=[v/math.fsum(w) for v in w]
    r=[la*(1+i/12) for i in range(12)];nu=[omega+.03*i if M=='OSC' else 0. for i in range(12)]
    def f(t):return A*g*math.fsum(wj*math.exp(-rj*t)*math.cos(nj*t+ph) for wj,rj,nj in zip(w,r,nu))
    true=np.array([f(x) for x in t]);nd=sorted(set(list(range(0,32,K))+[31]));y=[f(z) for z in nd]
    low=[];high=[]
    for j in t:
        i=max(0,min(len(nd)-2,int(np.searchsorted(nd,j,side='right'))-1));L=nd[i];R=nd[i+1];alpha=(j-L)/(R-L);lin=y[i]+alpha*(y[i+1]-y[i])
        bound=A*g*math.fsum(wj*(rj*rj+nj*nj) for wj,rj,nj in zip(w,r,nu))*math.exp(-la*L)*(j-L)*(R-j)/2
        amp=A*g*math.exp(-la*j)
        low.append(max(lin-bound,-amp)-2e-13);high.append(min(lin+bound,amp)+2e-13)
    return (*pair(true,np.array(low),np.array(high),c,d,t/31),64+32*24,64+24*len(nd)+len(nd)-1+32+32)
def independent2(state,K=16):
    M,W,s,L,N,z0,A,g,c,d=state
    q=np.linspace(-3,3,32);z=np.linspace(-L,L,N)
    w=np.array([math.exp(-((v-z0)/W)**2) for v in z]);w/=math.fsum(w)
    if M=='BI':w=np.array([v if x>=z0 else -v for v,x in zip(w,z)])
    true=A*g*(np.exp(-np.abs(q[:,None]-z[None,:])/s)@w)
    low=np.zeros(32);high=np.zeros(32)
    for i in range(0,N,K):
        zz=z[i:i+K];ww=w[i:i+K]
        distance=np.abs(q-np.clip(q,zz[0],zz[-1]));far=np.maximum(np.abs(q-zz[0]),np.abs(q-zz[-1]))
        lower=np.exp(-far/s);upper=np.exp(-distance/s);plus=math.fsum(x for x in ww if x>=0);minus=-math.fsum(x for x in ww if x<0)
        low+=plus*lower-minus*upper;high+=plus*upper-minus*lower
    return (*pair(true,A*g*low-2e-13,A*g*high+2e-13,c,d,q/3),64+32*N,128+64*int(math.ceil(N/K)))
def main():
    rr={}
    for name,params,fun,seed in (('G1',p1(),independent1,11901001),('G2',p2(),independent2,11902001)):
        packed=[fun(t) for t in params];mat=np.stack([x[0] for x in packed]);lo=np.stack([x[1] for x in packed]);hi=np.stack([x[2] for x in packed]);rc=np.array([x[3] for x in packed]);fc=np.array([x[4] for x in packed])
        checks=0
        for j in range(len(params)):
            assert np.all(lo[j]<=mat[j]+1e-10) and np.all(mat[j]<=hi[j]+1e-10);checks+=1
        r=json.loads((H/(name+'_results.json')).read_text());assert r['choices']['0.5']['K']==(8 if name=='G1' else 16);checks+=1;assert r['full_cost']==int(rc.sum());checks+=1
        rng=np.random.default_rng(seed);dev=rng.choice(len(params),32,replace=False)
        for _ in dev:rng.uniform(-.03,.03,64)
        held=rng.choice(np.setdiff1d(np.arange(len(params)),dev),96,replace=False)
        agg=collections.defaultdict(collections.Counter)
        for i,kind in zip(held,['nominal']*64+['off']*16+['hidden']*16):
            t=list(params[i])
            if kind=='off':
                if name=='G1':t[1]=.06
                else:t[2]=.35
            obs=fun(tuple(t))[0]+rng.uniform(-.03,.03,64)
            if kind=='hidden':
                if name=='G1':obs+=.08*np.tile(np.arange(32)/31,2)
                else:obs+=.12
            exact=np.all((mat>=obs-.03-1e-10)&(mat<=obs+.03+1e-10),axis=1)
            fast=np.all((lo<=obs+.03+1e-10)&(hi>=obs-.03-1e-10),axis=1)
            assert np.all(~exact|fast);checks+=1
            cost=int(fc.sum()+rc[fast].sum())
            assert cost<=r['budgets']['0.5'];checks+=1
            aa=agg[kind];aa['spent']+=cost;aa['sum_safe']+=int(exact.sum());aa['safe_empty']+=int(not exact.any());aa['worlds']+=1
        for kind,a in agg.items():
            old=r['aggregate'][kind]['0.5']['FAST_ROBUST']['all']
            for k,v in a.items():assert old[k]==v,(name,k,v,old[k]);checks+=1
            assert old['extra_states']==old['incomplete']==0;checks+=1
        rr[name]={'checks':checks,'states':len(params),'all_held_certified_replay':True,'aggregate':{k:dict(v) for k,v in agg.items()}}
    (H/'audit.json').write_text(json.dumps(rr,sort_keys=True,indent=2)+'\n');print(json.dumps(rr,indent=2))
if __name__=='__main__':main()
