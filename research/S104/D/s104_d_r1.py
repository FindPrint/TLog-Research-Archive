#!/usr/bin/env python3
import argparse,json
from collections import Counter
from pathlib import Path
from s104_d import *
def catalog_mixed(c):
    P,Y,L=catalog()
    Y=Y.copy()
    for i,(fam,a,b,p) in enumerate(P):
        if c==0 and fam>=2: Y[i,5]+=3*p
        if c==1 and fam%2: Y[i,3]+=5*p
    return P,Y,L
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args();out=a.output
    out.mkdir(parents=True,exist_ok=False)
    P,_,L=catalog(); Y0=catalog_mixed(0)[1];Y1=catalog_mixed(1)[1];YY=[Y0,Y1]
    # analytic R0 alias checked directly for every candidate and fixed extra
    _,YR0,_=catalog()
    aliases=0
    for col in (3,4,5):
        for j,row in enumerate(YR0):
            matching=np.all(YR0[:,[0,1,2,col]]==row[[0,1,2,col]],axis=1)
            assert len(set(L[matching]))>=2
            aliases+=1
    # exact mixed coordinate identifies family given baseline at known context
    for c,Y in enumerate(YY):
        col=(5,3)[c]
        for j,row in enumerate(Y):
            matching=np.all(Y[:,[0,1,2,col]]==row[[0,1,2,col]],axis=1)
            assert len(set(L[matching]))==1
    rng=np.random.default_rng(10408131);boot=np.random.default_rng(10408132)
    vals=np.array([-5,-3,-2,-1,0,1,2,3,5]);probs=np.array([.0025,.0225,.13,.20,.29,.20,.13,.0225,.0025])
    allrecords=[];summary={};audit=Counter()
    for scenario in ("nominal","hidden_context_flip","hidden_mixed_gain"):
        outcomes={(r,m):[] for r in RADII for m in METHODS}
        chosen={(r,m):[] for r in RADII for m in METHODS}
        contexts=[]
        for world in range(1600):
            c=world%2; declared=1-c if scenario=="hidden_context_flip" else c
            contexts.append(c);trueY=YY[c];Y=YY[declared]
            idx=int(rng.integers(len(Y)));truth=int(L[idx]);err=rng.choice(vals,size=6,p=probs);obs=trueY[idx]+err
            if scenario=="hidden_mixed_gain": obs[(5,3)[c]]+=8
            rec={"scenario":scenario,"world":world,"context_true":c,"context_declared":declared,"true_model":list(P[idx]),"obs":obs.tolist(),"error":err.tolist(),"radii":{}}
            previous={}
            for r in RADII:
                base=mask_fit(Y,obs,[0,1,2],r,audit);greedy,scores=choose(Y,L,base,r,audit)
                row={}
                for meth,col in zip(METHODS,(3,4,5,greedy)):
                    cols=[0,1,2,col];m=mask_fit(Y,obs,cols,r,audit);assert np.all(~m|base)
                    audit["inclusion_checks"]+=len(m)
                    if meth!="greedy" and meth in previous:
                        assert np.all(~previous[meth]|m);audit["interval_monotonic_checks"]+=len(m)
                    if meth!="greedy":previous[meth]=m
                    fam,s=outcome(m,L,truth)
                    if np.all(np.abs(obs[cols]-Y[idx,cols])<=r):
                        assert m[idx] and truth in fam;audit["true_model_bound_checks"]+=1
                    if scenario=="nominal" and r==5:assert truth in fam
                    outcomes[(r,meth)].append(s);chosen[(r,meth)].append(COLS[col])
                    row[meth]=dict(chosen=COLS[col],families=list(fam),model_count=int(m.sum()),outcome=s)
                rec["radii"][str(r)]={"greedy_scores":scores,"results":row}
            allrecords.append(rec)
        rr={};cc=np.array(contexts)
        for r in RADII:
            rr[str(r)]={}
            for m in METHODS:
                cats=np.array(outcomes[(r,m)]); ch=np.array(chosen[(r,m)])
                def submask(mask):
                    csr=Counter(cats[mask]); N=int(mask.sum());nex=sum(csr[s] for s in ("wrong_only","wrong_ambiguous","empty"))
                    return {"n":N,"counts":dict(csr),"true_exclusion":nex/N,"true_excluded_upper95":upper(nex,N),"correct_exclusive":csr["true_only"]/N,"chosen":dict(Counter(ch[mask]))}
                rr[str(r)][m]={"pooled":submask(np.ones(1600,bool)),"context0":submask(cc==0),"context1":submask(cc==1)}
            if scenario=="nominal":
                comp={};gre=np.array(outcomes[(r,"greedy")])=="true_only"
                for m in METHODS[:3]:
                    diff=gre.astype(int)-(np.array(outcomes[(r,m)])=="true_only").astype(int)
                    # strata-specific bootstrap, fixed equal context representation
                    draws0=boot.integers(0,800,size=(3000,800))*2
                    draws1=boot.integers(0,800,size=(3000,800))*2+1
                    draw=(diff[draws0].mean(1)+diff[draws1].mean(1))/2
                    gain=float(diff.mean());ci=np.quantile(draw,[.005,.995]).tolist()
                    comp[m]={"gain":gain,"ci99":ci,"passes":bool(gain>=.05 and ci[0]>0),"context0_gain":float(diff[cc==0].mean()),"context1_gain":float(diff[cc==1].mean())}
                rr[str(r)]["greedy_comparison"]=comp
        summary[scenario]=rr
    gate={"simultaneous_true_exclusion":{m:bool(summary["nominal"]["3"][m]["pooled"]["true_exclusion"]<=.05 and summary["nominal"]["3"][m]["pooled"]["true_excluded_upper95"]<=.05) for m in METHODS},"hard_bound_zero_exclusion":{m:summary["nominal"]["5"][m]["pooled"]["true_exclusion"]==0 for m in METHODS},"greedy_superiority_simultaneous":all(x["passes"] for x in summary["nominal"]["3"]["greedy_comparison"].values())}
    writej(out/"worlds.json",allrecords)
    writej(out/"RESULTS_R1.json",{"c8_r1":summary,"gates":gate,"audit":dict(audit),"exact_R0_alias_checks":aliases,"mixed_exact_identification_checks":216,"seeds":[10408131,10408132]})
    writej(out/"catalogs.json",{"columns":COLS,"parameters":P,"context0":Y0.tolist(),"context1":Y1.tolist()})
if __name__=="__main__":main()
