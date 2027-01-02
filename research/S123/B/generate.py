#!/usr/bin/env python3
"""Frozen synthetic acquisition for S123-B."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
SEED=1230207
N=128
CONTEXTS=('nominal','rotation_declared','hidden_bias','missing_marker','hidden_clock')
LABELS=('intrinsic','collective','instrumental')
def integrated(rng,sigma,rho,trend):
    e=rng.normal(0,sigma,(N,2));v=e.copy()
    for t in range(1,N):v[t]=rho*v[t-1]+np.sqrt(1-rho*rho)*e[t]
    v+=rng.normal(0,trend,(1,2))
    return np.cumsum(v,axis=0)
def transform(a):return np.stack((-a[:,1],a[:,0]),axis=-1)
def inverse(a):return np.stack((a[:,1],-a[:,0]),axis=-1)
def lag(a):return np.vstack((np.repeat(a[:1],4,axis=0),a[:-4]))
def build():
    rng=np.random.default_rng(SEED)
    raw=np.empty((54,3,N,2));fixed=raw.copy();mobile=raw.copy()
    measured_raw=raw.copy();measured_fixed=raw.copy();measured_mobile=raw.copy()
    # Independent generated physical/background quantities and marker noise.
    S=np.empty((54,N,2));C=S.copy();I=S.copy();Q=S.copy();NF=S.copy();NM=S.copy()
    valid=np.ones((54,3,2),dtype=bool);context=[]
    for g in range(54):
        cx='nominal' if g<24 else CONTEXTS[(g-24)%5];context.append(cx)
        S[g]=integrated(rng,.20,.30,.020);C[g]=integrated(rng,.10,.70,.030);I[g]=integrated(rng,.08,.80,.034)
        NF[g]=rng.normal(0,.09,(N,2));NM[g]=rng.normal(0,.09,(N,2))
        t=np.arange(N);u=np.maximum(t-8,0)/119
        phi=rng.uniform(-np.pi,np.pi);d=np.array([np.cos(phi),np.sin(phi)])
        e=np.array([-d[1],d[0]]);amp=rng.uniform(2.2,7.5);freq=rng.uniform(1.,2.5)
        Q[g]=amp*(u[:,None]*d+(.12*np.sin(2*np.pi*freq*u)*u)[:,None]*e)
        # Deliberately construct exact shared observation, no arithmetic re-order per label.
        x=S[g]+C[g]+I[g]+Q[g]
        for label in range(3):
            allocation=(label+1)%3 if cx=='hidden_bias' else label
            mf=I[g]+NF[g]+(Q[g] if allocation==2 else 0)
            mc=C[g]+I[g]+NM[g]+(Q[g] if allocation!=0 else 0)
            rr=x.copy()
            if cx=='hidden_clock':mf,mc=lag(mf),lag(mc)
            if cx=='rotation_declared':rr,mf,mc=transform(rr),transform(mf),transform(mc)
            if cx=='missing_marker':mc=np.zeros_like(mc);valid[g,label,1]=False
            measured_raw[g,label]=rr;measured_fixed[g,label]=mf;measured_mobile[g,label]=mc
            if cx=='rotation_declared':rr,mf,mc=inverse(rr),inverse(mf),inverse(mc)
            raw[g,label]=rr;fixed[g,label]=mf;mobile[g,label]=mc
    return dict(raw=raw,fixed=fixed,mobile=mobile,measured_raw=measured_raw,measured_fixed=measured_fixed,
               measured_mobile=measured_mobile,valid=valid,context=np.asarray(context),S0=S,C0=C,I0=I,Q=Q,NF=NF,NM=NM)
def main():
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);a=p.parse_args()
    np.savez_compressed(a.output,**build())
    print('sha256',hashlib.sha256(a.output.read_bytes()).hexdigest())
if __name__=='__main__':main()
