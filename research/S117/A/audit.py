#!/usr/bin/env python3
"""Independent reconstruction of exact finite sets and selected inverse/acquisition checks."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
from pathlib import Path
import json,math,itertools,collections
import numpy as np
H=Path(__file__).resolve().parent
RESULT=json.loads((H/'results.json').read_text())
P=list(itertools.product(('SINGLE','DUAL'),(0,16,64),('LOCAL','UNIFORM'),range(1,11),(.5,1.,1.5,2.),(.02,.08,.32),(.5,2.),(0.,.06),(0.,.03)))
N=len(P);T=np.array([1.,1.25,1.5,2.,4.,8.,16.,32.,64.])
EPS=np.r_[np.full(16,.03),[.004,.03,.35,.06,.005,.005,.05,.1,.03,.015,.015]]
def direct(t):
    M,L,A,D,a,l,k,c,d=t
    # Independent direct survival, normalised at first t.
    if M=='SINGLE':survival=np.exp(-l*T)
    elif M=='DUAL':survival=.7*np.exp(-l*T)+.3*np.exp(-4*l*T)
    else:survival=.6*np.exp(-l*T)+.3*np.exp(-4*l*T)+.1*np.exp(-9*l*T)
    if A=='LOCAL':
        if L==0: z=T**(-D/a);survival=survival*z
        else:
            eigvals=(2.-2.*np.cos(2*np.pi*np.arange(L)/L))**(a/2)
            q=np.mean(np.exp(-k*np.outer(T,eigvals)),axis=1);survival=survival*q**D
    if M=='SINGLE':r8=math.exp(-l*7.)
    elif M=='DUAL':r8=(.7*math.exp(-8*l)+.3*math.exp(-32*l))/(.7*math.exp(-l)+.3*math.exp(-4*l))
    else:r8=(.6*math.exp(-8*l)+.3*math.exp(-32*l)+.1*math.exp(-72*l))/(.6*math.exp(-l)+.3*math.exp(-4*l)+.1*math.exp(-9*l))
    r=np.log(survival[1:]/survival[0])
    return np.r_[r+c*(T[1:]-1),r+(c+d)*(T[1:]-1),[l,math.log(k),D,a,c,d,-1. if L==0 else math.log(L),float(A=='UNIFORM'),math.log(r8),l+k*.5**a,l+k*2**a]]
def label(t):
    D,a=t[3:5]
    return t+tuple((D>r)-(D<r) for r in (2,4,6))+tuple((D>a*(p+1))-(D<a*(p+1)) for p in (0,1,2))
def main():
    mat=np.stack([direct(t) for t in P]);labs=[label(t) for t in P]
    checks=0;mcchecks=0;planning_checks=0;worst_cases=0
    levels=RESULT['levels'];qs=RESULT['questions'];kinds=('nominal','lambda_off','alpha_off','support_off','mechanism_off','hidden_bias')
    agg={k:{lv:{'sum_candidates':0,'exact_empty':0,'question':{q:collections.Counter() for q in qs}} for lv in levels} for k in kinds}
    rng=np.random.default_rng(11700017);ix=rng.choice(N,320,replace=False)
    worlds=[];ptr=0
    for k,n in zip(kinds,(144,32,32,32,32,48)):
        for j in ix[ptr:ptr+n]:
            t=list(P[j])
            if k=='lambda_off':t[5]=.05
            elif k=='alpha_off':t[4]=1.25
            elif k=='mechanism_off':t[0]='TRIPLE'
            elif k=='support_off':t[1]=32;t[2]='LOCAL'
            t=tuple(t);y=direct(t)+rng.uniform(-1,1,len(EPS))*EPS
            if k=='hidden_bias': y[0:8]+=.1*(T[1:]-1)
            worlds.append((k,t,y,int(j)))
        ptr+=n
    mc=np.random.default_rng(11700031)
    # Independently aggregate exact MC B256 all-level questions using Python set projections.
    mcs={k:{'empty':0,'D_false_singleton':0,'R4_wrong_singleton':0,'truth_state_missed':0} for k in kinds}
    planD=collections.Counter()
    for i,(k,t,y,idx) in enumerate(worlds):
        # Alternative interval calculation: inequalities, not absolute differences.
        fits=(mat>=y-EPS-1e-11)&(mat<=y+EPS+1e-11)
        truth=label(t)
        lev={}
        for lv,features in levels.items():
            inds=np.flatnonzero(np.logical_and.reduce(fits[:,features],axis=1));lev[lv]=inds
            a=agg[k][lv];a['sum_candidates']+=len(inds);a['exact_empty']+=int(len(inds)==0)
            projected=[set(labs[j][q] for j in inds) for q in range(len(qs))]
            for j,q in enumerate(qs):
                v=projected[j];a['question'][q]['sum_cardinality']+=len(v);a['question'][q]['singleton']+=int(len(v)==1);a['question'][q]['wrong_singleton']+=int(len(v)==1 and truth[j] not in v)
            if k=='nominal':assert idx in inds;checks+=1
        ex=set(lev['all'].tolist());dix=qs.index('D');rix=qs.index('R4')
        true_d={labs[j][dix] for j in ex};true_r={labs[j][rix] for j in ex}
        for rep in range(12):
            samp=mc.choice(N,1024,replace=False)
            z=ex.intersection(samp[:256].tolist())
            mcs[k]['empty']+=int(not z and bool(ex))
            ds={labs[j][dix] for j in z};rs={labs[j][rix] for j in z}
            mcs[k]['D_false_singleton']+=int(len(ds)==1 and len(true_d)>1)
            mcs[k]['R4_wrong_singleton']+=int(len(rs)==1 and truth[rix] not in rs)
            if k in ('nominal','hidden_bias') and idx in ex:mcs[k]['truth_state_missed']+=int(idx not in z)
        # Independent brute force acquisition D: every lower endpoint, then count.
        if k=='nominal':
            cur=lev['micro_meso']
            assert len(cur)>0
            labd=np.array([labs[j][dix] for j in cur])
            scores=[]
            for f in range(11):
                z=mat[cur,16+f]
                v=np.sort(np.unique(z))
                # All possible bounded observation windows can slide to first model-prediction edge.
                opts=(z[None,:]>=v[:,None]-1e-12)&(z[None,:]<=v[:,None]+2*EPS[16+f]+2e-11)
                maxn=int(opts.sum(axis=1).max())
                projection=np.stack([np.any(opts[:,labd==d],axis=1) for d in sorted(set(labd.tolist()))],axis=1)
                maxq=int(projection.sum(axis=1).max())
                scores.append((maxq,maxn,f))
                worst_cases+=1
            selected=min(scores)[2]
            new=cur[fits[cur,16+selected]]
            planD['decided']+=int(len({labs[j][dix] for j in new})==1)
            planD['sum_final_questions']+=len({labs[j][dix] for j in new})
            planD['true_state_present_after']+=int(idx in new)
            planD['selection_'+RESULT['features'][selected]]+=1
            planning_checks+=1
    for k in kinds:
        for lv in levels:
            old=RESULT['stats'][k][lv];a=agg[k][lv]
            for name in ('sum_candidates','exact_empty'):
                assert old[name]==a[name],(k,lv,name);checks+=1
            for q in qs:
                for name in ('sum_cardinality','singleton','wrong_singleton'):
                    assert old['question'][q][name]==a['question'][q][name],(k,lv,q,name,old['question'][q][name],a['question'][q][name]);checks+=1
        m=RESULT['stats'][k]['all']['mc']['256'];own=mcs[k]
        assert own['empty']==m['empty_when_exact_nonempty'];mcchecks+=1
        assert own['D_false_singleton']==m['question']['D']['mc_false_singleton'];mcchecks+=1
        # Count unknown actual R4? Always known D, so directly comparable.
        assert own['R4_wrong_singleton']==m['question']['R4']['wrong_singleton'];mcchecks+=1
        assert own['truth_state_missed']==m['truth_state_missed'];mcchecks+=1
    old=RESULT['plans']['nominal']['D']['exact']
    for x in ('decided','sum_final_questions','true_state_present_after'):
        assert old[x]==planD[x],(x,planD,old);planning_checks+=1
    for f in RESULT['features']:
        assert old['selection_hist'][f]==planD['selection_'+f],(f,planD,old);planning_checks+=1
    out={'exact_assertions':checks,'mc_assertions':mcchecks,'planning_assertions':planning_checks,'brute_force_acquisition_scores':worst_cases,'conditional_plan_D':dict(planD),'method':'Independent direct finite spectral/continuum model, separate inequalities and set projections, brute-force acquisition windows; all matching'}
    (H/'audit.json').write_text(json.dumps(out,sort_keys=True,allow_nan=False,separators=(',',':'))+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
