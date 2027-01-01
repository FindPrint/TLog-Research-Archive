#!/usr/bin/env python3
import argparse
import itertools as it
import json
import hashlib
import math
import os
from pathlib import Path
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import scipy
from scipy.stats import beta
from collections import Counter

ALPHA=.05
SCENARIOS7=("null_plain","null_strata","effect_strata","hidden_selection")
SCENARIOS8=("nominal","hidden_modality_bias","hidden_shape_drift")
METHODS=("A2","B1","B2","greedy")
RADII=(2,3,5)
SIGNS=np.array([1,-1,1,-1,1,-1])
COLS=("A0","A1","B0","A2","B1","B2")

def _json_default(x):
    if isinstance(x,np.generic): return x.item()
    raise TypeError(type(x).__name__)

def writej(p,x):
    p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False,default=_json_default)+"\n",encoding="utf-8")

def upper(k,n):
    return float(beta.ppf(.95,k+1,n-k)) if k<n else 1.

def assignment_matrices():
    # lexicographic group assignment enumeration, actual assignment index is explicit
    all_rows=list(it.combinations(range(16),8))
    cond_rows=[a+tuple(i+8 for i in b) for a in it.combinations(range(8),6) for b in it.combinations(range(8),2)]
    def mk(rows):
        m=np.zeros((len(rows),16),dtype=np.int8)
        for i,tt in enumerate(rows): m[i,list(tt)]=1
        return m,{row:i for i,row in enumerate(rows)}
    ma,ia=mk(all_rows); mc,ic=mk(cond_rows)
    wa=(2*ma.astype(float)-1)/8
    wc=np.where(mc[:,:8],1/12,-1/4)
    wc=np.concatenate([wc,np.where(mc[:,8:],1/4,-1/12)],axis=1)
    assert len(all_rows)==12870 and len(cond_rows)==784
    assert np.all(ma.sum(axis=1)==8) and (mc[:,:8].sum(1)==6).all() and (mc[:,8:].sum(1)==2).all()
    assert np.allclose(wa.sum(1),0) and np.allclose(wc[:,:8].sum(1),0) and np.allclose(wc[:,8:].sum(1),0)
    return ma,ia,mc,ic,wa,wc,cond_rows

def test_rank(weights,X,ii,counts):
    denom=np.sqrt(np.mean(X*X,axis=0))
    assert np.all(denom>0)
    stats=np.abs(weights @ (X/denom))
    obs=stats[ii]
    maxima=stats.max(1)
    # inclusive tolerance conservative for numerical equality
    ranks=np.sum(stats >= (obs[None,:]-1e-12),axis=0)
    maxr=np.sum(maxima[:,None] >= (obs[None,:]-1e-12),axis=0)
    # independent rank by sorting/search
    sr=np.array([len(stats)-np.searchsorted(np.sort(stats[:,j]),obs[j]-1e-12,side='left') for j in range(6)])
    sm=len(stats)-np.searchsorted(np.sort(maxima),obs-1e-12,side='left')
    assert np.array_equal(ranks,sr) and np.array_equal(maxr,sm) and (maxr>=ranks).all() and (ranks>=1).all()
    counts["rank_checks"]+=18
    m=len(stats)
    raw=ranks/m<=ALPHA
    maximum=maxr/m<=ALPHA
    holm=np.zeros(6,dtype=bool)
    for k,j in enumerate(np.argsort(ranks,kind="stable")):
        if ranks[j]/m<=ALPHA/(6-k): holm[j]=True
        else: break
    assert np.all(~maximum|raw) and np.all(~holm|raw)
    counts["monotonicity_checks"]+=12
    return ranks.tolist(),maxr.tolist(),raw.tolist(),holm.tolist(),maximum.tolist()

def c7():
    ma,ia,mc,ic,wa,wc,cond_rows=assignment_matrices()
    rng=np.random.default_rng(10407031)
    counts=Counter(); records=[]; report={}
    for scenario in SCENARIOS7:
        decisions={"conditional_raw":[],"conditional_holm":[],"conditional_maxT":[],"unstratified_maxT":[]}
        for world in range(600):
            z=rng.normal(size=16); E=rng.normal(size=(16,6))
            if scenario=="hidden_selection":
                row=tuple(sorted(np.argsort(z[:8])[-6:].tolist()+[i+8 for i in np.argsort(z[8:])[-2:]]))
                idx=ic[row]
            else:
                idx=int(rng.integers(len(cond_rows))); row=cond_rows[idx]
            y=z[:,None]*SIGNS+0.7*E
            if scenario!="null_plain": y[8:]+=3*SIGNS
            if scenario=="effect_strata": y[list(row),:2]+=np.array([2.,-2.])
            centered=y-y.mean(0)
            strata=y.copy()
            strata[:8]-=strata[:8].mean(0); strata[8:]-=strata[8:].mean(0)
            r,m,d,h,t=test_rank(wc,strata,idx,counts)
            ur,um,ud,uh,ut=test_rank(wa,centered,ia[row],counts)
            for k,v in zip(decisions,[d,h,t,ut]): decisions[k].append(v)
            records.append(dict(scenario=scenario,world=world,assignment=list(row),ranks_conditional=r,max_ranks_conditional=m,ranks_unstratified=ur,max_ranks_unstratified=um,decisions={k:v[-1] for k,v in decisions.items()}))
        out={}
        for k,arr in decisions.items():
            arr=np.asarray(arr,bool); anyre=arr.any(1)
            n=int(anyre.sum()); null_fields=arr[:,2:] if scenario=="effect_strata" else arr
            out[k]=dict(groups_any=n,rate=n/600,upper95=upper(n,600),fields_rejected=arr.sum(axis=0).tolist(),groups_any_true_endpoint=int(arr[:,:2].any(1).sum()) if scenario=="effect_strata" else None,groups_any_null_field=int(null_fields.any(1).sum()))
        report[scenario]=out
    gate={s:{"rate":report[s]["conditional_maxT"]["rate"]<=.05,"upper95":bool(report[s]["conditional_maxT"]["upper95"]<=.075)} for s in SCENARIOS7[:2]}
    gate["direct_effect_any_detection"]=report["effect_strata"]["conditional_maxT"]["rate"]>=.50
    return report,gate,records,dict(counts)

def catalog():
    P=[]; Y=[]; L=[]
    for fam,a,b,p in it.product(range(4),(-4,0,4),(-4,0,4),(2,4,6)):
        P.append((fam,a,b,p)); L.append(fam)
        A=[a+p*(t if fam<2 else t*t) for t in (0,1,2)]
        B=[b+(p if fam%2==0 else -p)*t for t in (0,1,2)]
        Y.append([A[0],A[1],B[0],A[2],B[1],B[2]])
    Y=np.array(Y,int); L=np.array(L,int)
    assert len(Y)==108
    return P,Y,L

def mask_fit(Y,obs,cols,r,audit):
    mask=np.all(np.abs(Y[:,cols]-obs[cols])<=r,axis=1)
    # alternate independent integer bit-set intersection: individual candidate
    # supports encoded as bit values over observations; no all() reduction
    v=0
    for k,col in enumerate(cols):
        # each bit registers one failed interval, accumulating per candidate
        fail=(Y[:,col]<int(obs[col])-r)|(Y[:,col]>int(obs[col])+r)
        if k==0: bad=fail.astype(np.uint8)
        else: bad+=fail.astype(np.uint8)
    assert np.array_equal(mask,bad==0)
    audit["candidate_interval_comparisons"]+=len(Y)*len(cols)
    return mask

def choose(Y,L,mask,r,audit):
    if not mask.any(): return 3,[0,0,0]
    y=Y[mask]; l=L[mask]; scores=[]
    for col in (3,4,5):
        z=np.arange(int(y[:,col].min()-r),int(y[:,col].max()+r+1))
        possible=np.abs(y[:,col,None]-z[None,:])<=r
        families=np.stack([np.any(possible[l==f],axis=0) for f in range(4)])
        m=int(families.sum(0).max())
        # independently evaluate maxima using interval event boundaries: a
        # count changes only at lower or +1 upper integer boundaries.
        ev=sorted(set((y[:,col]-r).tolist()+(y[:,col]+r+1).tolist()))
        alt=max((len(set(l[(y[:,col]-r<=q)&(q<=y[:,col]+r)].tolist())) for q in ev),default=0)
        assert m==alt
        audit["minimax_comparisons"]+=len(z)*len(y)
        scores.append(m)
    return 3+int(np.argmin(scores)),scores

def outcome(mask,L,truth):
    fam=tuple(sorted(set(L[mask].tolist())))
    if not fam: result="empty"
    elif truth in fam: result="true_only" if len(fam)==1 else "ambiguous"
    else: result="wrong_only" if len(fam)==1 else "wrong_ambiguous"
    return fam,result

def c8():
    P,Y,L=catalog(); rng=np.random.default_rng(10408031); boot=np.random.default_rng(10408032)
    vals=np.array([-5,-3,-2,-1,0,1,2,3,5]); probs=np.array([.0025,.0225,.13,.20,.29,.20,.13,.0225,.0025])
    assert math.isclose(probs.sum(),1)
    records=[]; result={}; audit=Counter()
    for scenario in SCENARIOS8:
        outcomes={(r,m):[] for r in RADII for m in METHODS}
        selected={(r,m):Counter() for r in RADII for m in METHODS}
        for world in range(1200):
            idx=int(rng.integers(len(Y))); truth=int(L[idx]); errors=rng.choice(vals,size=6,p=probs)
            obs=Y[idx]+errors
            if scenario=="hidden_modality_bias": obs[4:]+=8
            if scenario=="hidden_shape_drift": obs[3]+=7; obs[5]-=7
            rec=dict(scenario=scenario,world=world,truth_model=list(P[idx]),obs=obs.tolist(),errors=errors.tolist(),radii={})
            previous={}
            for r in RADII:
                base=mask_fit(Y,obs,[0,1,2],r,audit)
                greedy,scores=choose(Y,L,base,r,audit)
                row={}
                for meth,col in zip(METHODS,(3,4,5,greedy)):
                    m=mask_fit(Y,obs,[0,1,2,col],r,audit)
                    assert np.all(~m|base) # adding observation cannot increase candidate set
                    audit["inclusion_checks"]+=len(m)
                    if meth!="greedy" and meth in previous:
                        assert np.all(~previous[meth]|m) # wider bounds cannot shrink set at fixed acquisition
                        audit["interval_monotonic_checks"]+=len(m)
                    if meth!="greedy": previous[meth]=m
                    fam,s=outcome(m,L,truth)
                    if scenario=="nominal" and r==5: assert truth in fam
                    # whenever true selected observations obey declared radius, no exclusion
                    if np.all(np.abs(obs[[0,1,2,col]]-Y[idx,[0,1,2,col]])<=r):
                        assert m[idx] and truth in fam; audit["true_model_bound_checks"]+=1
                    outcomes[(r,meth)].append(s); selected[(r,meth)][COLS[col]]+=1
                    row[meth]=dict(chosen=COLS[col],families=list(fam),model_count=int(m.sum()),outcome=s)
                rec["radii"][str(r)]={"greedy_scores":scores,"results":row}
            records.append(rec)
        rr={}
        for r in RADII:
            rr[str(r)]={}
            for meth in METHODS:
                ctr=Counter(outcomes[(r,meth)])
                nex=sum(ctr[s] for s in ("wrong_only","wrong_ambiguous","empty"))
                rr[str(r)][meth]={"count":dict(sorted(ctr.items())),"true_excluded":nex,"true_excluded_rate":nex/1200,"true_excluded_upper95":upper(nex,1200),"correct_exclusive_rate":ctr["true_only"]/1200,"chosen":dict(selected[(r,meth)])}
            if scenario=="nominal":
                gre=np.array(outcomes[(r,"greedy")])=="true_only"
                comp={}
                for m in METHODS[:3]:
                    fix=np.array(outcomes[(r,m)])=="true_only"
                    diff=gre.astype(int)-fix.astype(int)
                    draws=boot.integers(0,1200,size=(3000,1200))
                    d=diff[draws].mean(1)
                    gain=float(diff.mean()); ci=np.quantile(d,[.005,.995]).tolist()
                    comp[m]={"gain":gain,"ci99":ci,"passes":bool(gain>=.05 and ci[0]>0)}
                rr[str(r)]["greedy_comparison"]=comp
        result[scenario]=rr
    gate={"simultaneous_true_exclusion":{m:bool(result["nominal"]["3"][m]["true_excluded_rate"]<=.05 and result["nominal"]["3"][m]["true_excluded_upper95"]<=.05) for m in METHODS},"hard_bound_zero_exclusion":{m:result["nominal"]["5"][m]["true_excluded"]==0 for m in METHODS},"greedy_superiority_simultaneous":all(x["passes"] for x in result["nominal"]["3"]["greedy_comparison"].values())}
    return result,gate,records,dict(audit),P,Y.tolist()

def main():
    ps=argparse.ArgumentParser(); ps.add_argument("--output",type=Path,required=True); args=ps.parse_args(); out=args.output; out.mkdir(parents=True,exist_ok=False)
    c7report,c7g,c7r,c7a=c7(); writej(out/"c7_worlds.json",c7r)
    c8report,c8g,c8r,c8a,P,Y=c8(); writej(out/"c8_worlds.json",c8r); writej(out/"candidate_catalog.json",{"columns":COLS,"parameters":P,"predictions":Y})
    writej(out/"RESULTS.json",dict(c7=c7report,c7_gates=c7g,c7_audit=c7a,c8=c8report,c8_gates=c8g,c8_audit=c8a,environment={"numpy":np.__version__,"scipy":scipy.__version__},seeds=[10407031,10408031,10408032]))
if __name__=="__main__": main()
