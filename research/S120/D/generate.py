"""S120-D fractional heat lattice simulation. No TLog target generation."""
from __future__ import annotations
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,json,math
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
SCALES=np.array([16,64,256,1024,4096])
CONDITIONS={f'D{d}_z{z:g}':(d,z) for d in range(1,6) for z in (1.25,1.5,2.)}
BASE='D4_z1.5'
CONTROL_NAMES=('D4_z1.5_wrap8','D4_z1.5_projection2','D4_z1.5_cadence4','D4_z1.5_bins2')

def increments(rng,beta,dt,rate,shape):
    # Independent one-dimensional positive stable subordinators (Kanter).
    if beta==1:
        clock=np.full(shape,dt,float);ok=np.ones(shape,dtype=bool)
    else:
        U=rng.random(shape)*np.pi
        E=rng.exponential(1.,size=shape)
        with np.errstate(divide='ignore',invalid='ignore',over='ignore'):
            log_clock=(np.log(np.sin(beta*U))-np.log(np.sin(U))/beta
                +(1-beta)/beta*(np.log(np.sin((1-beta)*U))-np.log(E))+math.log(dt)/beta)
        ok=np.isfinite(log_clock)&(log_clock<=math.log(1e16))
        clock=np.exp(np.where(ok,log_clock,0.))
    lam=np.where(ok,rate*clock/2,0.)
    x=rng.poisson(lam)-rng.poisson(lam)
    return x.astype(np.int64),ok

def paths(rng,n,d,z,number):
    x,valid=increments(rng,z/2,1.,1/d,(number,n,d))
    good=valid.all(axis=(1,2))
    # Protect int64 cumulative addition. Refuse any bound failure; do not wrap.
    maxs=np.max(np.abs(x),axis=(1,2));good &= maxs<=np.iinfo(np.int64).max//max(1,n)
    x=np.where(good[:,None,None],x,0)
    out=np.concatenate((np.zeros((number,1,d),np.int64),np.cumsum(x,axis=1,dtype=np.int64)),axis=1)
    return out,good

def rows(x):
    return np.ascontiguousarray(x,dtype=np.int64).view(np.dtype((np.void,8*x.shape[-1]))).ravel()
def direct_counts(x,y,step=1):
    a,b=rows(x),rows(y);out=[]
    for n in SCALES:
        v=a[:n+1:step];w=b[:n+1:step];s=int(np.count_nonzero(v==w))
        k1,c1=np.unique(v,return_counts=True);k2,c2=np.unique(w,return_counts=True)
        _,i,j=np.intersect1d(k1,k2,assume_unique=True,return_indices=True)
        o=int(np.dot(c1[i].astype(np.int64),c2[j].astype(np.int64)))
        assert o>=s>=1
        out.append((s,o))
    return np.array(out,np.int64)
def selfcheck():
    rng=np.random.default_rng(1204001);n=0
    for d in range(1,6):
        for _ in range(12):
            x=rng.integers(-10**12,10**12,size=(17,d),dtype=np.int64);y=x[rng.permutation(17)].copy()
            y[:4]=rng.integers(-3,4,size=(4,d));x[0]=y[0]=0
            brute=np.all(x[:,None,:]==y[None,:,:],axis=2)
            a,b=rows(x),rows(y);assert np.array_equal(a[:,None]==b[None,:],brute);n+=1
            k1,c1=np.unique(a,return_counts=True);k2,c2=np.unique(b,return_counts=True);_,i,j=np.intersect1d(k1,k2,return_indices=True,assume_unique=True)
            assert np.dot(c1[i],c2[j])==brute.sum() and (a==b).sum()==np.trace(brute);n+=2
    return n

def worker(job):
    name,split,k,seed=job;d,z=CONDITIONS[name];N=8 if split=='DEV' else 16
    rng=np.random.default_rng(seed);v={name:[]};bad=0
    if name==BASE:v.update({n:[] for n in CONTROL_NAMES})
    for j in range(N):
        pp,good=paths(rng,int(SCALES[-1]),d,z,2)
        if not good.all():
            bad+=1
            for n in v:v[n].append(np.full((5,2),-1,np.int64))
            continue
        a,b=pp;orig=direct_counts(a,b);v[name].append(orig)
        if name==BASE:
            wrap=direct_counts(a%8,b%8);proj=direct_counts(a[:,:2],b[:,:2])
            cadence=direct_counts(a,b,step=4);bins=direct_counts(a//2,b//2)
            assert np.all(wrap>=orig) and np.all(proj>=orig) and np.all(bins>=orig) and np.all(cadence<=orig)
            for n,x in zip(CONTROL_NAMES,(wrap,proj,cadence,bins)):v[n].append(x)
    return name,split,k,{n:np.asarray(x) for n,x in v.items()},bad

def transport(seed):
    ss=np.random.SeedSequence(seed).spawn(2*len(CONDITIONS));ep={};tr={};invalid={}
    for k,(name,(d,z)) in enumerate(CONDITIONS.items()):
        rng=np.random.default_rng(ss[2*k]);pos=np.zeros((2048,d),np.int64);valid=np.ones(2048,bool);t0=0;out=[];masks=[]
        for t in SCALES:
            inc,good=increments(rng,z/2,int(t)-t0,1/d,pos.shape)
            valid &= good.all(axis=1)
            # Per-step increments from bounded clocks; no implicit int64 wrap.
            safe=np.max(np.abs(inc),axis=1)<np.iinfo(np.int64).max//16
            valid &= safe
            pos+=np.where(valid[:,None],inc,0);out.append(pos.copy());masks.append(valid.copy());t0=t
        ep[name]=np.stack(out);invalid[name]=np.stack(masks)
        x,good=paths(np.random.default_rng(ss[2*k+1]),511,d,z,4)
        tr[name]=x;invalid['trajectory_'+name]=good
        if name==BASE:
            ep[CONTROL_NAMES[0]]=ep[name]%8;ep[CONTROL_NAMES[1]]=ep[name][:,:,:2].copy()
            ep[CONTROL_NAMES[2]]=ep[name].copy();ep[CONTROL_NAMES[3]]=ep[name]//2
            for v in CONTROL_NAMES:invalid[v]=invalid[name].copy()
            tr[CONTROL_NAMES[1]]=x[:,:,:2].copy();invalid['trajectory_'+CONTROL_NAMES[1]]=good.copy()
    return ep,tr,invalid

def main():
    p=argparse.ArgumentParser();p.add_argument('--protocol',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--transport',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True);p.add_argument('--workers',type=int,default=3);a=p.parse_args()
    cfg=json.loads(a.protocol.read_text());assert cfg['sampling']['DEV_pairs']==128 and cfg['sampling']['HELD_pairs']==256
    seeds=np.random.SeedSequence(cfg['sampling']['seed']).spawn(len(CONDITIONS)*2*16)
    jobs=[(name,sp,k,s) for (name,sp,k),s in zip(((name,sp,k) for name in CONDITIONS for sp in ('DEV','HELD') for k in range(16)),seeds)]
    allout={};refused={};n=selfcheck()
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        for name,sp,k,sub,bad in ex.map(worker,jobs):
            for v,x in sub.items():allout.setdefault(v+'_'+sp,[]).append(x)
            if bad:refused[f'{name}:{sp}:{k}']=bad
            if k==15:print(name,sp,flush=True)
    arr={k:np.stack(v) for k,v in allout.items()};np.savez_compressed(a.out,**arr)
    ep,tr,mask=transport(cfg['sampling']['transport_seed'])
    np.savez_compressed(a.transport,**{f'endpoint_{k}':v for k,v in ep.items()},**{f'path_{k}':v for k,v in tr.items()},**{f'valid_{k}':v for k,v in mask.items()})
    a.receipt.write_text(json.dumps({'protocol_sha256':hashlib.sha256(a.protocol.read_bytes()).hexdigest(),'pair_sha256':hashlib.sha256(a.out.read_bytes()).hexdigest(),'transport_sha256':hashlib.sha256(a.transport.read_bytes()).hexdigest(),
      'conditions':{k:list(v) for k,v in CONDITIONS.items()},'paired_controls':list(CONTROL_NAMES),'pair_simulations':len(CONDITIONS)*384,'refused_pair_blocks':refused,
      'pair_axes':['independent_block','pair','physical_endpoint','sync_or_async'],'pair_shapes':{k:list(v.shape) for k,v in arr.items()},'exact_row_checks':n,
      'endpoint_cohort_per_condition':2048,'refused_transport_endpoints':{k:int(v.size-v.sum()) for k,v in mask.items()},
      'physical_time_modelled_not_real_measured':True},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
