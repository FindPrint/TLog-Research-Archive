"""S119-E direct occupation intersections of independent physical-time simulated walks."""
from __future__ import annotations
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,json,math
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np

SCALES=np.array([32,128,512,2048,8192])
CONDITIONS={**{f'D{d}':np.full(d,1/d) for d in range(1,7)},'D5_aniso':np.array([.2495]*4+[.002])}
NAMES=(*CONDITIONS,'D5_projection3','D5_cadence4')
def positions(rng,n,rates,paths):
    # Two independent Poisson counters per coordinate for positive and negative jumps.
    p=rng.poisson(rates[None,None,:]/2,size=(paths,n,len(rates))).astype(np.int16)
    m=rng.poisson(rates[None,None,:]/2,size=(paths,n,len(rates))).astype(np.int16)
    raw=np.cumsum(p-m,axis=1,dtype=np.int32)
    return np.concatenate((np.zeros((paths,1,len(rates)),np.int32),raw),axis=1)
def encode(x):
    # Exact base-1024 positional encoding. Refuse out-of-range instead of wrapping.
    if np.any(x< -512) or np.any(x>511):return None
    weights=np.left_shift(np.int64(1),10*np.arange(x.shape[-1],dtype=np.int64))
    return np.sum((x.astype(np.int64)+512)*weights,axis=-1,dtype=np.int64)
def counts(x,y,step=1):
    a=encode(x);b=encode(y)
    if a is None or b is None:return None
    out=[]
    for n in SCALES:
        v=a[:n+1:step];w=b[:n+1:step]
        sync=int(np.count_nonzero(v==w))
        keys1,c1=np.unique(v,return_counts=True);keys2,c2=np.unique(w,return_counts=True)
        _,i,j=np.intersect1d(keys1,keys2,assume_unique=True,return_indices=True)
        overlap=int(np.dot(c1[i].astype(np.int64),c2[j].astype(np.int64)))
        assert sync>=1 and overlap>=sync
        out.append((sync,overlap))
    return np.asarray(out,np.int64)
def selfcheck():
    rng=np.random.default_rng(1196001);n=0
    for d in range(1,7):
        for _ in range(12):
            a=rng.integers(-4,5,size=(33,d),dtype=np.int32);b=rng.integers(-4,5,size=(33,d),dtype=np.int32);a[0]=b[0]=0
            x=encode(a);y=encode(b);assert x is not None and y is not None
            brute=np.all(a[:,None,:]==b[None,:,:],axis=2)
            assert np.array_equal(x[:,None]==y[None,:],brute);n+=1
            aa,c=np.unique(x,return_counts=True);bb,e=np.unique(y,return_counts=True);_,i,j=np.intersect1d(aa,bb,return_indices=True,assume_unique=True)
            assert np.dot(c[i],e[j])==brute.sum();n+=1
            assert (x==y).sum()==np.trace(brute);n+=1
    return n
def pair_job(job):
    name,split,k,seed=job;rates=CONDITIONS[name];n=16 if split=='DEV' else 32
    rng=np.random.default_rng(seed)
    out={name:[]}
    if name=='D5':out.update({'D5_projection3':[],'D5_cadence4':[]})
    refused=[]
    for _ in range(n):
        x,y=positions(rng,int(SCALES[-1]),rates,2)
        raw=counts(x,y)
        if raw is None:
            for v in out:out[v].append(np.full((5,2),-1,np.int64))
            refused.append(_);continue
        out[name].append(raw)
        if name=='D5':
            proj=counts(x[:,:3],y[:,:3]);cad=counts(x,y,step=4)
            assert proj is not None and cad is not None
            # Under projection collision equality can only broaden at each matched endpoint.
            assert np.all(proj>=raw)
            # Cadence subsampling only deletes observations.
            assert np.all(cad<=raw)
            out['D5_projection3'].append(proj);out['D5_cadence4'].append(cad)
    return name,split,k,{v:np.asarray(ls) for v,ls in out.items()},refused
def independent_transport(seed):
    parent=np.random.SeedSequence(seed).spawn(2*len(CONDITIONS))
    endpoint={};trajectories={}
    for i,(name,rates) in enumerate(CONDITIONS.items()):
        rng=np.random.default_rng(parent[2*i]);v=np.zeros((4096,len(rates)),dtype=np.int64);out=[]
        t0=0
        for t in SCALES:
            v+=rng.poisson((t-t0)*rates[None,:]/2,size=v.shape)-rng.poisson((t-t0)*rates[None,:]/2,size=v.shape)
            out.append(v.copy());t0=t
        endpoint[name]=np.stack(out)
        trajectories[name]=positions(np.random.default_rng(parent[2*i+1]),511,rates,8)
        if name=='D5':
            endpoint['D5_projection3']=endpoint[name][:,:,:3].copy()
            endpoint['D5_cadence4']=endpoint[name].copy()
            trajectories['D5_projection3']=trajectories[name][:,:,:3].copy()
    return endpoint,trajectories
def main():
    p=argparse.ArgumentParser();p.add_argument('--protocol',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--transport',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True);p.add_argument('--workers',type=int,default=3);a=p.parse_args()
    d=json.loads(a.protocol.read_text());assert d['sampling']['DEV_pairs']==256 and d['sampling']['HELD_pairs']==512
    seed=np.random.SeedSequence(d['sampling']['seed'])
    jobs=[(name,sp,k,ss) for (name,sp,k),ss in zip(((name,sp,k) for name in CONDITIONS for sp in ('DEV','HELD') for k in range(16)),seed.spawn(len(CONDITIONS)*2*16))]
    allout={};refused={};tests=selfcheck()
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        for name,sp,k,sub,ref in ex.map(pair_job,jobs):
            for v,x in sub.items():allout.setdefault(v+'_'+sp,[]).append(x)
            if ref:refused[f'{name}:{sp}:{k}']=ref
            if k==15:print(name,sp,flush=True)
    arrays={k:np.stack(v) for k,v in allout.items()}
    np.savez_compressed(a.out,**arrays)
    e,t=independent_transport(d['sampling']['transport_seed'])
    np.savez_compressed(a.transport,**{f'endpoint_{k}':v for k,v in e.items()},**{f'trajectory_{k}':v for k,v in t.items()})
    a.receipt.write_text(json.dumps({'protocol_sha256':hashlib.sha256(a.protocol.read_bytes()).hexdigest(),'pair_data_sha256':hashlib.sha256(a.out.read_bytes()).hexdigest(),'transport_data_sha256':hashlib.sha256(a.transport.read_bytes()).hexdigest(),
      'physical_conditions':{k:v.tolist() for k,v in CONDITIONS.items()},'views':list(NAMES),'pair_data_axes':['independent_block','pair within block','physical_endpoint','observable_S_sync_or_O_async'],'pair_data_shapes':{k:list(v.shape) for k,v in arrays.items()},
      'pair_simulations':len(CONDITIONS)*(256+512),'refused_pairs':refused,'exact_encoding_selfchecks':tests,'projection_and_cadence_views_are_paired_not_new_worlds':True,
      'transport_endpoints_cohort_per_condition':4096,'transport_path_29_exploratory_per_condition':8,'physical_time_modelled_not_measured':True},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
