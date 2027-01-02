#!/usr/bin/env python3
"""Two external synthetic finite catalogues and certified coarse envelopes."""
import numpy as np
import math,itertools

WJ=np.array([1/(j+1) for j in range(12)],float);WJ/=WJ.sum()
J=np.arange(12)
FREQ=(.4,.85,.4+2*np.pi,.85+2*np.pi)
G1_P=list(itertools.product(('RELAX','OSC'),(.03,.09,.18),FREQ,(0.,np.pi/2),(.8,1.2),(.8,1.2),(-.02,0.,.02),(0.,.015)))
G2_P=list(itertools.product(('MONO','BI'),(.3,.6,1.2),(.2,.5,1.),(2.,4.),(32,64,128),(-.5,.5),(.8,1.2),(.8,1.2),(-.02,0.,.02),(0.,.015)))

def two(x,c,d,scale):
    return np.concatenate([x+c[:,None]*scale[None,:],x+(c+d)[:,None]*scale[None,:]],axis=1)

def osc_args(params):
    osc=np.array([t[0]=='OSC' for t in params]);p=np.asarray([t[1:] for t in params],dtype=float)
    la,om,ph,A,g,c,d=p.T;rr=la[:,None]*(1+J/12);nu=(om[:,None]+.03*J[None,:])*osc[:,None];phase=ph*osc
    return rr,nu,phase,A*g,c,d,la
def osc_signal(rr,nu,phase,ag,t):
    return ag[:,None]*np.sum(WJ[None,None,:]*np.exp(-rr[:,None,:]*t[None,:,None])*np.cos(nu[:,None,:]*t[None,:,None]+phase[:,None,None]),axis=2)

class Osc:
    name='G1';params=G1_P;Ks=(2,4,8);seed=11901001
    names=('M','lambda','omega','phase','A','gain','c','d','lambda_sign','delta_sign')
    t=np.arange(32,dtype=float)
    def __init__(self):
        self.args=osc_args(self.params)
        self.N=len(self.params)
        self.fullcost=np.full(self.N,64+32*24,dtype=int)
        self.fc={};self.is_exact={}
        for K in self.Ks:
            nd=self.nodes(K);cost=64+24*len(nd)+(len(nd)-1)+32+32
            c=min(cost,int(self.fullcost[0]));self.fc[K]=np.full(self.N,c,dtype=int);self.is_exact[K]=np.full(self.N,c==self.fullcost[0],bool)
        self.strata=[(p[0],p[1],p[2]) for p in self.params]
        ix=np.arange(32);self.views={'micro':np.r_[ix[:8],ix[:8]+32],'meso':np.r_[ix[8:16],ix[8:16]+32],'macro':np.r_[ix[16:],ix[16:]+32]}
        self.views['micro_meso']=np.r_[self.views['micro'],self.views['meso']];self.views['all']=np.arange(64)
    def nodes(self,K):return np.unique(np.r_[np.arange(0,32,K),31])
    def labels(self,t,delta):
        return tuple(t)+(int(np.sign(t[1]-.09)),sgn(delta))
    def model(self,ix,K=None):
        ix=np.asarray(ix,dtype=int);rr,nu,phase,ag,c,d,la=(a[ix] for a in self.args)
        if K is None or self.is_exact[K][0]:
            x=osc_signal(rr,nu,phase,ag,self.t);v=two(x,c,d,self.t/31);return v,v
        nd=self.nodes(K);yn=osc_signal(rr,nu,phase,ag,self.t[nd])
        li=np.searchsorted(nd,self.t,side='right')-1;li=np.minimum(li,len(nd)-2);ri=li+1
        l=nd[li];r=nd[ri];s=(self.t-l)/(r-l)
        y=yn[:,li]*(1-s)+yn[:,ri]*s
        M0=ag*np.sum(WJ[None,:]*(rr*rr+nu*nu),axis=1)
        M=M0[:,None]*np.exp(-la[:,None]*self.t[nd[:-1]][None,:])
        err=M[:,li]*(self.t-l)*(r-self.t)/2
        amp=ag[:,None]*np.exp(-la[:,None]*self.t[None,:])
        # Intersect two independently certified envelopes, including numeric round-off allowance.
        low=np.maximum(y-err,-amp)-2e-13;high=np.minimum(y+err,amp)+2e-13
        return two(low,c,d,self.t/31),two(high,c,d,self.t/31)
    def direct(self,t):
        args=osc_args([t]);rr,nu,ph,ag,c,d,la=args;x=osc_signal(rr,nu,ph,ag,self.t)
        return two(x,c,d,self.t/31)[0]
    def off(self,t):
        t=list(t);t[1]=.06;return tuple(t)
    def hide(self,y):return y+.08*np.tile(self.t/31,2)
    def alias(self):
        a=('OSC',.09,.4,0.,.8,1.2,0.,0.)
        b=('OSC',.09,.4+2*np.pi,0.,1.2,.8,0.,0.);return a,b

def sgn(x):return 0 if abs(x)<1e-11 else (1 if x>0 else -1)

def conv_weights(t):
    M,W,s,L,N,z0,A,g,c,d=t;z=np.linspace(-L,L,N)
    w=np.exp(-((z-z0)/W)**2);w=w/w.sum()
    if M=='BI':w=w*np.where(z-z0>=0,1.,-1.)
    return z,w

class Conv:
    name='G2';params=G2_P;Ks=(4,8,16);seed=11902001
    names=('M','W','s','L','N','z0','A','gain','c','d','W_s_sign','delta_sign')
    t=np.linspace(-3.,3.,32)
    def __init__(self):
        self.N=len(self.params);par=self.params
        self.Ns=np.array([p[4] for p in par]);a=np.asarray([p[1:] for p in par],float)
        self.ss=a[:,1];self.ag=a[:,5]*a[:,6];self.cc=a[:,7];self.dd=a[:,8]
        # Correct slots: p=(M,W,s,L,N,z0,A,g,c,d).
        self.z={};self.w={};self.table_index=np.empty(self.N,dtype=int)
        for N in (32,64,128):
            inds=np.flatnonzero(self.Ns==N);self.table_index[inds]=np.arange(len(inds))
            values=[conv_weights(par[j]) for j in inds]
            self.z[N]=np.stack([x[0] for x in values]);self.w[N]=np.stack([x[1] for x in values])
        self.blocks={}
        for K,N in itertools.product(self.Ks,(32,64,128)):
            z,w=self.z[N],self.w[N];B=int(math.ceil(N/K))
            zl=[];zh=[];wp=[];wn=[]
            for i in range(B):
                sl=slice(i*K,min(N,(i+1)*K))
                zl.append(z[:,i*K]);zh.append(z[:,min(N,(i+1)*K)-1]);wp.append(np.maximum(w[:,sl],0).sum(axis=1));wn.append(np.maximum(-w[:,sl],0).sum(axis=1))
            self.blocks[N,K]=(np.stack(zl,axis=1),np.stack(zh,axis=1),np.stack(wp,axis=1),np.stack(wn,axis=1))
        self.fullcost=64+32*self.Ns
        self.fc={};self.is_exact={}
        for K in self.Ks:
            c=64+64+2*32*((self.Ns+K-1)//K)
            self.fc[K]=np.minimum(self.fullcost,c);self.is_exact[K]=self.fc[K]==self.fullcost
        self.strata=[(p[0],p[1],p[2],p[3],p[4]) for p in par]
        ix=np.arange(32);micro=ix[np.abs(self.t)<=1];meso=ix[(np.abs(self.t)>1)&(np.abs(self.t)<=2)];macro=ix[np.abs(self.t)>2]
        self.views={v:np.r_[i,i+32] for v,i in zip(('micro','meso','macro'),(micro,meso,macro))}
        self.views['micro_meso']=np.r_[self.views['micro'],self.views['meso']];self.views['all']=np.arange(64)
    def labels(self,t,delta):return tuple(t)+(int(np.sign(t[1]-t[2])),sgn(delta))
    def model(self,ix,K=None):
        ix=np.asarray(ix,dtype=int);outlo=np.empty((len(ix),64));outhi=np.empty_like(outlo)
        for N in (32,64,128):
            local=np.flatnonzero(self.Ns[ix]==N)
            if not len(local):continue
            ids=ix[local];ti=self.table_index[ids];s=self.ss[ids][:,None,None];ag=self.ag[ids];c=self.cc[ids];d=self.dd[ids]
            q=self.t[None,:,None]
            if K is None or self.is_exact[K][ids[0]]:
                vv=ag[:,None]*np.sum(self.w[N][ti,None,:]*np.exp(-np.abs(q-self.z[N][ti,None,:])/s),axis=2);low=high=vv
            else:
                zl,zh,wp,wn=(v[ti,None,:] for v in self.blocks[N,K])
                dl=np.abs(q-zl);dh=np.abs(q-zh)
                dmax=np.maximum(dl,dh);dmin=np.maximum(0.,np.maximum(zl-q,q-zh))
                kl=np.exp(-dmax/s);ku=np.exp(-dmin/s)
                low=ag[:,None]*np.sum(wp*kl-wn*ku,axis=2)-2e-13;high=ag[:,None]*np.sum(wp*ku-wn*kl,axis=2)+2e-13
            outlo[local]=two(low,c,d,self.t/3);outhi[local]=two(high,c,d,self.t/3)
        return outlo,outhi
    def direct(self,t):
        M,W,s,L,N,z0,A,g,c,d=t;z,w=conv_weights(t);x=(A*g*np.exp(-np.abs(self.t[:,None]-z[None,:])/s).dot(w))[None,:]
        return two(x,np.array([c]),np.array([d]),self.t/3)[0]
    def off(self,t):
        t=list(t);t[2]=.35;return tuple(t)
    def hide(self,y):return y+.12
    def alias(self):
        a=('BI',.6,.5,2.,64,.5,.8,1.2,0.,.015);b=('BI',.6,.5,2.,64,.5,1.2,.8,0.,.015);return a,b

GENERATORS={'G1':Osc,'G2':Conv}
