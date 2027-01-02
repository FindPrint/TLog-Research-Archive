"""Independent graph topology, return and direct tuple-count checks; no reuse generator."""
from __future__ import annotations
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,collections,hashlib,itertools,json
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix,diags
SCALES=[16,64,256,1024,4096]
INITIAL={**{f'gasket_m{m}_k{k}':(f'gasket_m{m}',k,'corner','symmetric') for m in (4,6) for k in (1,2,3,4)},
  'gasket_m3_k3':('gasket_m3',3,'corner','symmetric'),'gasket_m6_k3_common_uniform':('gasket_m6',3,'common_uniform','symmetric'),
  'gasket_m4_k2_stationary_independent':('gasket_m4',2,'independent_uniform','symmetric'),'cycle128_k4':('cycle128',4,'corner','symmetric'),
  'gasket_m4_k1_normalized':('gasket_m4',1,'corner','normalized')}
EXT={f'gasket_m{m}_k{k}':(f'gasket_m{m}',k,'corner','symmetric') for m in (7,8) for k in (1,2,3,4)}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def inspect_graph(g,gn):
    coords=g[gn+'_coords'];edges=g[gn+'_edges'];deg=g[gn+'_deg'];V=len(coords)
    if gn.startswith('gasket'):
        m=int(gn.split('m')[-1]);assert V==(3**(m+1)+3)//2 and len(edges)==3**(m+1) and (deg==2).sum()==3
    else:assert V==len(edges)==128 and np.all(deg==2)
    adj=[[] for _ in range(V)]
    for x,y in edges:adj[x].append(y);adj[y].append(x)
    assert all(len(a)==d for a,d in zip(adj,deg))
    dist=[-1]*V;dist[0]=0;q=collections.deque([0])
    while q:
        i=q.popleft()
        for j in adj[i]:
            if dist[j]<0:dist[j]=dist[i]+1;q.append(j)
    assert np.array_equal(dist,g[gn+'_dist0'])
    return adj
def make_table(adj,normalized=False):
    return np.array([[i]*4+sorted(N)*(4//len(N)) if normalized else sorted(N)+[i]*(8-len(N)) for i,N in enumerate(adj)],dtype=np.int64)
def first_pair(rng,adj,k,N,law,normalized):
    V=len(adj)
    if law=='corner':s=np.zeros((N,2,k),np.int64)
    elif law=='common_uniform':
        a=rng.integers(V,size=(N,k),dtype=np.int64);s=np.repeat(a[:,None,:],2,axis=1)
    else:s=rng.integers(V,size=(N,2,k),dtype=np.int64)
    f=s[0].copy();T=make_table(adj,normalized);p=np.empty((2,4097,k),np.int64);p[:,0]=f
    for t in range(1,4097):
        # All RNG slots consumed exactly, only first pair propagated.
        u=rng.integers(8,size=(N,2,k))[0];f=T[f,u];p[:,t]=f
    return p
def tuple_count(x,y,n,deg=None):
    a=list(map(tuple,x[:n+1]));b=list(map(tuple,y[:n+1]));c=collections.Counter(a);d=collections.Counter(b)
    raw=(sum(u==v for u,v in zip(a,b)),sum(c[q]*d.get(q,0) for q in c))
    if deg is None:return raw,None
    weight=lambda q:deg[a[0][0]]/deg[q[0]]
    return raw,(sum(weight(u) for u,v in zip(a,b) if u==v),sum(c[q]*d.get(q,0)*weight(q) for q in c))
def sparse_return(adj,normalized=False):
    V=len(adj);deg=np.array([len(n) for n in adj]);row=[];col=[];val=[]
    for i,ls in enumerate(adj):
        for j in ls:row.append(j);col.append(i);val.append(.5/deg[i] if normalized else .125)
    P=coo_matrix((val,(row,col)),shape=(V,V)).tocsr()+diags(np.full(V,.5) if normalized else 1-deg/8)
    p=np.zeros(V);p[0]=1.;q=[1.];S=[];O=[];rawS=0.;weightedS=0.;cum=np.zeros(V);w=deg[0]/deg
    snapshots={}
    for t in range(8193):
        if t:p=P@p;q.append(float(p[0]))
        if t<=4096:
            rawS+=np.dot(p,p);weightedS+=np.dot(p*p,w);cum+=p
            if t in SCALES:snapshots[t]=[rawS,np.dot(cum,cum),weightedS,np.dot(cum*cum,w)]
    assert abs(p.sum()-1)<1e-10
    return np.array(q),snapshots
def expected(P):
    ans=[]
    for n in SCALES:
        t=np.arange(2*n+1);ans.append((float(P[2*np.arange(n+1)].sum()),float(sum((min(i+1,2*n-i+1)*P[i] for i in t)))))
    return np.asarray(ans)
def part(graphpath,pairpath,transportpath,respath,conditions,seed):
    g=np.load(graphpath,allow_pickle=False);z=np.load(pairpath,allow_pickle=False);T=np.load(transportpath,allow_pickle=False);r=json.loads(respath.read_text())
    assert r['graph_sha256']==sha(graphpath) and r['pair_sha256']==sha(pairpath) and r['transport_sha256']==sha(transportpath)
    graphs=sorted({x[0] for x in conditions.values()});adj={n:inspect_graph(g,n) for n in graphs};P={n:sparse_return(a)[0] for n,a in adj.items()}
    checks=3+3*len(graphs);diffs=[]
    for name,(gn,k,law,mode) in conditions.items():
        info=r['conditions'][name];V=len(adj[gn]);start=T['start_'+name];ep=T['endpoint_'+name]
        assert info['independent_endpoint']['return_counts']==np.all(ep==start[None,...],axis=2).sum(axis=1).tolist();checks+=1
        if mode=='normalized':
            pp,ss=sparse_return(adj[gn],True);raw=np.asarray([ss[n][:2] for n in SCALES]);we=np.asarray([ss[n][2:] for n in SCALES])
            for n,x in [(name,raw),(name+'_weighted',we)]:
                y=np.array(r['conditions'][n]['expected_meeting']);err=float(np.max(abs(x-y)/np.maximum(1.,y)));assert err<1e-10;diffs.append(err);checks+=10
            target=expected(pp)
            assert np.allclose(target,we,rtol=1e-11,atol=1e-10);checks+=10
        elif law=='independent_uniform':
            n=np.array(SCALES)+1;x=np.column_stack((n/V**k,n.astype(float)**2/V**k))
            assert np.allclose(x,info['expected_meeting']);checks+=10
        elif law=='common_uniform':
            # Independent trace spectrum using eigvalsh only, not eigenvectors or analysis cache.
            d=g[gn+'_deg'];A=np.eye(V)-np.diag(d)/8
            for i,j in g[gn+'_edges']:A[i,j]=A[j,i]=.125
            eig=np.clip(np.linalg.eigvalsh(A),0,1);p=np.array([np.mean(eig**t) for t in range(8193)])
            x=expected(p**k);err=float(np.max(abs(x-info['expected_meeting'])/np.maximum(1,np.array(info['expected_meeting']))));assert err<1e-10;diffs.append(err);checks+=10
        else:
            x=expected(P[gn]**k);y=np.asarray(info['expected_meeting']);err=float(np.max(abs(x-y)/np.maximum(1,y)));assert err<1e-10;diffs.append(err);checks+=10
    ss=np.random.SeedSequence(seed).spawn(len(conditions)*2*16);views=0
    for (name,sp,k),s in zip(((n,sp,k) for n in conditions for sp in ('DEV','HELD') for k in range(16)),ss):
        # Two independently selected block positions per split, fixed before audit.
        if k not in (0,15):continue
        gn,factors,law,mode=conditions[name];x,y=first_pair(np.random.default_rng(s),adj[gn],factors,8 if sp=='DEV' else 16,law,mode=='normalized')
        raw=[];weighted=[]
        for n in SCALES:
            a,b=tuple_count(x,y,n,g[gn+'_deg'] if mode=='normalized' else None);raw.append(a)
            if b is not None:weighted.append(b)
        assert np.array_equal(raw,z[f'{name}_{sp}'][k,0]);checks+=10;views+=1
        if weighted:
            assert np.array_equal(weighted,z[f'{name}_weighted_{sp}'][k,0]);checks+=10;views+=1
    return {'checks':checks,'direct_tuple_views':views,'direct_count_comparisons':10*views,'max_independent_kernel_relative_error':max(diffs)}
def main():
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args();r=a.root
    q=part(r/'private/graphs.npz',r/'private/pairs.npz',r/'private/transport.npz',r/'public/results.json',INITIAL,1214107)
    e=part(r/'private/graphs_extension.npz',r/'private/pairs_extension.npz',r/'private/transport_extension.npz',r/'public/results_extension.json',EXT,1214407)
    m=json.loads((r/'private/measurements.json').read_text());ix={(v['condition'],v['independent_path']):v['views'] for v in m};slots=0
    for k,n in itertools.product(range(4),(256,512)):
        x=ix['gasket_m6_k3',k][f'first_factor_X:{n}'];y=ix['gasket_m6_k3_projection1',k][f'first_factor_X:{n}'];assert x==y
        for f in x['fields']:assert x['fields'][f]==y['fields'][f];slots+=1
    out={'initial':q,'extension':e,'all_assertions':q['checks']+e['checks']+slots+8,'projection_slots_equal':slots,
      'initial_results_sha256':sha(r/'public/results.json'),'extension_results_sha256':sha(r/'public/results_extension.json')}
    a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(out['all_assertions'])
if __name__=='__main__':main()
