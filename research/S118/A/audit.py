#!/usr/bin/env python3
"""Independent direct calculations; audit high-budget full-view Fast endpoint."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import numpy as np
import math,itertools,json,collections
H=Path(__file__).resolve().parent
P=list(itertools.product(('SINGLE','DUAL'),(0,16,64),('LOCAL','UNIFORM'),range(1,11),(.5,1.,1.5,2.),(.02,.08,.32),(.5,2.),(0.,.06),(0.,.03)))
R=json.loads((H/'results.json').read_text())
T=np.array([1.,1.25,1.5,2.,4.,8.,16.,32.,64.])
EPS=np.r_[np.full(16,.03),np.array([.004,.03,.35,.06,.005,.005,.05,.1,.03,.015,.015])]
checks=0
cache={}
def verify(c):
    global checks
    assert c
    checks+=1
def full(t):
    m,L,A,D,a,la,k,c,d=t
    surv=np.exp(-la*T) if m=='SINGLE' else .7*np.exp(-la*T)+.3*np.exp(-4*la*T)
    if A=='LOCAL':
        if L==0:surv*=T**(-D/a)
        else:
            key=L,a,k
            if key not in cache:
                ev=(2.-2.*np.cos(2*np.pi*np.arange(L)/L))**(a/2)
                cache[key]=np.mean(np.exp(-k*np.outer(T,ev)),axis=1)
            surv*=cache[key]**D
    g=np.log(surv[1:]/surv[0])
    return np.r_[g+c*(T[1:]-1),g+(c+d)*(T[1:]-1)]
def coarse(t):
    m,L,A,D,a,la,k,c,d=t
    base=16+9*(1 if m=='SINGLE' else 2)
    if A=='UNIFORM' or L==0:
        x=full(t);return x,x,base,base,True
    robust=base+9*(L//2+1)
    K=2
    fast=base+9*(K+2)+16
    if fast>=robust:
        x=full(t);return x,x,robust,robust,True
    # Explicit full ring indexing and the independent cosine spectrum formula.
    j=np.arange(L);eig=(2.-2.*np.cos(2*np.pi*j/L))**(a/2)
    ind=np.minimum(j,L-j)<=K
    cut=eig[ind];low=np.exp(-k*np.outer(T,cut)).sum(axis=1)/L
    high=low+float(np.sum(~ind))/L*np.exp(-k*T*min(eig[~ind]))
    r=np.exp(-la*T) if m=='SINGLE' else .7*np.exp(-la*T)+.3*np.exp(-4*la*T)
    l=np.log((r[1:]*low[1:]**D)/(r[0]*high[0]**D))
    u=np.log((r[1:]*high[1:]**D)/(r[0]*low[0]**D))
    add=np.r_[c*(T[1:]-1),(c+d)*(T[1:]-1)]
    return np.tile(l,2)+add,np.tile(u,2)+add,fast,robust,False
def main():
    truthmat=np.stack([full(t) for t in P]);pack=[coarse(t) for t in P]
    lo=np.stack([x[0] for x in pack]);hi=np.stack([x[1] for x in pack]);fc=np.array([x[2] for x in pack]);rc=np.array([x[3] for x in pack]);done=np.array([x[4] for x in pack])
    for j in range(len(P)):
        verify(np.all(lo[j]<=truthmat[j]+1e-11) and np.all(hi[j]>=truthmat[j]-1e-11))
    verify(int(fc.sum())==R['fast_costs']['2'])
    verify(int(rc.sum())==R['full_robust_cost'])
    # Reconstruct reserve selection independently.
    n=len(P);old=set(map(int,np.random.default_rng(11700017).choice(n,320,replace=False)))
    ead=[i for i,t in enumerate(P) if i not in old and t[0]=='SINGLE' and t[2]=='UNIFORM' and t[5]==.32 and t[7]==0 and t[3]<=9]
    old.update(map(int,np.random.default_rng(11700061).choice(ead,48,replace=False)))
    elig=np.array([i for i in range(n) if i not in old])
    rng=np.random.default_rng(11800017);dev=rng.choice(elig,48,replace=False)
    for _ in dev:rng.uniform(-1,1,len(EPS))
    held=rng.choice(np.setdiff1d(elig,dev),132,replace=False)
    agg=collections.defaultdict(collections.Counter)
    for i,(idx,kind) in enumerate(zip(held,['nominal']*96+['alpha_off']*12+['support_off']*12+['hidden_common']*12)):
        t=list(P[idx])
        if kind=='alpha_off':t[4]=1.25
        elif kind=='support_off':t[1]=32;t[2]='LOCAL'
        obs=full(tuple(t))+rng.uniform(-1,1,len(EPS))[:16]*EPS[:16]
        if kind=='hidden_common':obs+=.24*np.tile(T[1:]-1,2)
        exact=np.all((truthmat>=obs-.03-1e-11)&(truthmat<=obs+.03+1e-11),axis=1)
        fast=np.all((lo<=obs+.03+1e-11)&(hi>=obs-.03-1e-11),axis=1)
        verify(np.all(~exact|fast))
        # Complete refinement of every unexcluded, non-exact candidate.
        spend=int(fc.sum()+rc[fast&~done].sum());verify(spend<=R['budgets']['0.75'])
        agg[kind]['spend']+=spend;agg[kind]['exact_count']+=int(exact.sum());agg[kind]['empty']+=int(not exact.any());agg[kind]['worlds']+=1
    for k,v in agg.items():
        rr=R['aggregate'][k]['0.75']['FAST_ROBUST']['all']
        for x,y in [('spend','spent'),('exact_count','sum_set'),('empty','empty'),('worlds','worlds')]:verify(v[x]==rr[y])
        verify(rr['sum_extra_states']==rr['incomplete_nonempty']==0)
    o={'independent_assertions':checks,'checked_states':len(P),'held_worlds':len(held),'all_high_budget_endpoint_costs_and_sets_match':True,'method':'Full ring cosine spectrum; independent partial-index tail, fresh reserve replay, full-view budget proof; no reliance on Fast scheduler order once every surviving state is refined','aggregates':{k:dict(v) for k,v in agg.items()}}
    (H/'audit.json').write_text(json.dumps(o,sort_keys=True,indent=2)+'\n');print(json.dumps(o,indent=2))
if __name__=='__main__':main()
