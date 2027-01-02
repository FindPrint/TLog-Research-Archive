"""S121-A finite gasket/cycle graph product walks and exact occupancy counts."""
from __future__ import annotations
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,collections,hashlib,json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np

SCALES=np.array([16,64,256,1024,4096],np.int64)
CONDITIONS={**{f'gasket_m{m}_k{k}':(f'gasket_m{m}',k,'corner','symmetric') for m in (4,6) for k in (1,2,3,4)},
  'gasket_m3_k3':('gasket_m3',3,'corner','symmetric'),
  'gasket_m6_k3_common_uniform':('gasket_m6',3,'common_uniform','symmetric'),
  'gasket_m4_k2_stationary_independent':('gasket_m4',2,'independent_uniform','symmetric'),
  'cycle128_k4':('cycle128',4,'corner','symmetric'),
  'gasket_m4_k1_normalized':('gasket_m4',1,'corner','normalized')}
GRAPH=None
def gasket(m):
    edges={tuple(sorted((a,b))) for a,b in (((0,0),(1,0)),((0,0),(0,1)),((1,0),(0,1)))}
    for k in range(m):
        n=2**k
        edges={tuple(sorted(((a[0]+dx,a[1]+dy),(b[0]+dx,b[1]+dy)))) for a,b in edges for dx,dy in ((0,0),(n,0),(0,n))}
    coords=sorted({a for pair in edges for a in pair});ix={v:k for k,v in enumerate(coords)}
    ed=sorted((ix[a],ix[b]) for a,b in edges)
    assert len(coords)==(3**(m+1)+3)//2
    return np.asarray(coords,np.int64),np.asarray(ed,np.int64)
def graph_data():
    g={}
    for m in (3,4,6):g[f'gasket_m{m}']=gasket(m)
    L=128;g['cycle128']=(np.arange(L,dtype=np.int64)[:,None],np.array(sorted({tuple(sorted((i,(i+1)%L))) for i in range(L)}),np.int64))
    out={}
    for n,(coords,edges) in g.items():
        V=len(coords);nbr=[[] for _ in range(V)]
        for i,j in edges:nbr[i].append(j);nbr[j].append(i)
        deg=np.array([len(v) for v in nbr],np.int64);assert np.all((deg==2)|(deg==4))
        tables={}
        for mode in ('symmetric','normalized'):
            arr=np.empty((V,8),np.int64)
            for i,N in enumerate(nbr):
                N=sorted(N)
                if mode=='symmetric':arr[i]=N+[i]*(8-len(N))
                else:arr[i]=[i]*4+N*(4//len(N))
            tables[mode]=arr
        dist=np.full(V,-1,np.int64);dist[0]=0;queue=collections.deque([0])
        while queue:
            i=queue.popleft()
            for j in nbr[i]:
                if dist[j]<0:dist[j]=dist[i]+1;queue.append(j)
        assert np.all(dist>=0)
        out[n]={'coords':coords,'edges':edges,'deg':deg,'dist0':dist,'tables':tables}
    return out
def init():
    global GRAPH
    GRAPH=graph_data()
def initial(rng,N,k,V,law):
    if law=='corner':return np.zeros((N,2,k),np.int64)
    if law=='common_uniform':
        s=rng.integers(V,size=(N,k),dtype=np.int64);return np.repeat(s[:,None,:],2,axis=1)
    return rng.integers(V,size=(N,2,k),dtype=np.int64)
def paths(rng,config,N,n=4096):
    name,k,law,mode=config;g=GRAPH[name];V=len(g['coords']);table=g['tables'][mode]
    s=initial(rng,N,k,V,law);out=np.empty((N,2,n+1,k),np.int32);out[:,:,0,:]=s
    for t in range(1,n+1):
        s=table[s,rng.integers(8,size=s.shape)]
        out[:,:,t,:]=s
    return out
def encode(x,V):
    k=x.shape[-1];assert np.all(x>=0) and np.all(x<V) and V**k<2**63
    weights=np.array([V**i for i in range(k)],np.int64)
    return x.astype(np.int64)@weights
def counts(x,y,V,degree=None):
    a,b=encode(x,V),encode(y,V);out=[]
    weighted=[] if degree is not None else None
    for n in SCALES:
        u,v=a[:n+1],b[:n+1];same=u==v;s=int(same.sum())
        f,c=np.unique(u,return_counts=True);g,d=np.unique(v,return_counts=True);_,i,j=np.intersect1d(f,g,return_indices=True,assume_unique=True)
        o=int(np.dot(c[i].astype(np.int64),d[j].astype(np.int64)));assert o>=s
        out.append((s,o))
        if degree is not None:
            assert x.shape[-1]==1 and x[0,0]==y[0,0]
            factor=degree[x[0,0]]/degree
            ws=float(np.sum(factor[u[same]]));wo=float(np.dot(c[i].astype(float)*d[j],factor[f[i]]));weighted.append((ws,wo))
    return np.asarray(out,float),np.asarray(weighted,float) if degree is not None else None
def worker(job):
    name,split,k,ss=job;config=CONDITIONS[name];N=8 if split=='DEV' else 16;g=GRAPH[config[0]];V=len(g['coords'])
    pp=paths(np.random.default_rng(ss),config,N);raw=[];weighted=[]
    for x,y in pp:
        a,b=counts(x,y,V,g['deg'] if config[3]=='normalized' else None);raw.append(a)
        if b is not None:weighted.append(b)
    out={name:np.stack(raw)}
    if weighted:out[name+'_weighted']=np.stack(weighted)
    return name,split,k,out
def endpoints(seed):
    ss=np.random.SeedSequence(seed).spawn(len(CONDITIONS));out={}
    for (name,(gn,k,law,mode)),s in zip(CONDITIONS.items(),ss):
        rng=np.random.default_rng(s);g=GRAPH[gn];V=len(g['coords']);table=g['tables'][mode]
        start=np.zeros((2048,k),np.int64) if law=='corner' else rng.integers(V,size=(2048,k))
        x=start.copy();states=[];t0=0
        for t in SCALES:
            for _ in range(t-t0):x=table[x,rng.integers(8,size=x.shape)]
            states.append(x.copy());t0=t
        out['endpoint_'+name]=np.stack(states)
        out['start_'+name]=start
    return out
def separate_29(seed):
    names=[n for n,c in CONDITIONS.items() if c[2]=='corner' and c[3]=='symmetric']
    ss=np.random.SeedSequence(seed).spawn(len(names));out={}
    for name,seed in zip(names,ss):
        g,k,law,mode=CONDITIONS[name];T=GRAPH[g]['tables'][mode];rng=np.random.default_rng(seed);x=np.zeros((4,k),np.int64);p=np.empty((4,512,k),np.int32);p[:,0]=x
        for t in range(1,512):x=T[x,rng.integers(8,size=x.shape)];p[:,t]=x
        out['path_'+name]=p
        if name=='gasket_m6_k3':out['path_'+name+'_projection1']=p[:,:,:1].copy()
    return out
def selfcheck():
    rng=np.random.default_rng(1214007);checks=0
    for V in (42,123,1095,128):
        for k in (1,2,3,4):
            x=rng.integers(V,size=(33,k),dtype=np.int64);y=x[rng.permutation(33)].copy()
            a=encode(x,V);b=encode(y,V);brute=np.all(x[:,None,:]==y[None,:,:],axis=2)
            assert np.array_equal(a[:,None]==b[None,:],brute);checks+=1
    return checks
def main():
    p=argparse.ArgumentParser();p.add_argument('--protocol',type=Path,required=True);p.add_argument('--pairs',type=Path,required=True);p.add_argument('--graphs',type=Path,required=True);p.add_argument('--transport',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True);p.add_argument('--workers',type=int,default=3);a=p.parse_args()
    cfg=json.loads(a.protocol.read_text());assert cfg['sampling']['DEV_pairs']==128 and cfg['sampling']['HELD_pairs']==256
    init();checks=selfcheck();np.savez_compressed(a.graphs,**{f'{n}_{k}':v for n,g in GRAPH.items() for k,v in g.items() if k!='tables'})
    ss=np.random.SeedSequence(cfg['sampling']['seed']).spawn(len(CONDITIONS)*2*16)
    jobs=[(n,sp,k,s) for (n,sp,k),s in zip(((n,sp,k) for n in CONDITIONS for sp in ('DEV','HELD') for k in range(16)),ss)]
    allout={}
    with ProcessPoolExecutor(max_workers=a.workers,initializer=init) as ex:
        for name,sp,k,out in ex.map(worker,jobs):
            for v,x in out.items():allout.setdefault(v+'_'+sp,[]).append(x)
            if k==15:print(name,sp,flush=True)
    arrays={k:np.stack(v) for k,v in allout.items()};np.savez_compressed(a.pairs,**arrays)
    E=endpoints(cfg['sampling']['independent_endpoints_seed']);T=separate_29(cfg['sampling']['independent_29_seed'])
    np.savez_compressed(a.transport,**E,**T)
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    a.receipt.write_text(json.dumps({'protocol_sha256':sha(a.protocol),'graph_sha256':sha(a.graphs),'pair_sha256':sha(a.pairs),'transport_sha256':sha(a.transport),
      'conditions':{k:list(v) for k,v in CONDITIONS.items()},'graphs':{k:{'vertices':len(g['coords']),'edges':len(g['edges']),'degree2':int((g['deg']==2).sum()),'degree4':int((g['deg']==4).sum())} for k,g in GRAPH.items()},
      'pair_shapes':{k:list(v.shape) for k,v in arrays.items()},'independent_pairs':len(CONDITIONS)*384,'weighted_view_not_independent':True,
      'encoding_checks':checks,'endpoint_walkers_per_condition':2048,'29_paths_per_condition':4,'time_is_model_index':True},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
