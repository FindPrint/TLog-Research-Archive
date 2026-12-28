"""S77-C: complementary excitation and sensing in linear response."""
import argparse,csv,json,math
from pathlib import Path
from statistics import NormalDist
import numpy as np

N=512; T=16; DELTA=.5; SIGMA=.2
SE=SIGMA/(math.sqrt(2)*DELTA); SEED=77041021
Z=NormalDist().inv_cdf(.975)
NORM=NormalDist()
LABELS=("S","U","T")
MODELS={"S":np.diag([.85,.85]),"U":np.diag([.85,1.06]),"T":np.array([[.85,.8],[0.,.85]])}
VIEWS={"REP": ((0,0),(0,0)),"DIR": ((0,0),(1,0)),"OBS": ((0,0),(0,1)),
       "JOINT": ((1,0),(1,1)),"MISDECLARED": ((1,0),(1,0))}
def template(a,plan):
    return np.array([[np.linalg.matrix_power(a,t)[sensor,direction] for t in range(1,T+1)] for direction,sensor in plan])
def wilson(k,n):
    if not n:return None
    p=k/n;den=1+Z*Z/n;ctr=(p+Z*Z/(2*n))/den;rad=Z*math.sqrt(p*(1-p)/n+Z*Z/(4*n*n))/den
    return [max(0.,ctr-rad),min(1.,ctr+rad)]
def design(mode):
    plan=VIEWS["JOINT"] if mode=="MISDECLARED" else VIEWS[mode]
    mu={k:template(a,plan) for k,a in MODELS.items()}
    d={i+j:float(np.linalg.norm(mu[i]-mu[j])/SE) for i,j in (("S","U"),("S","T"),("U","T"))}
    return mu,d,min(d.values())>=4
def run(out):
    out.mkdir(parents=True,exist_ok=True)
    rows=[]; ds={mode:design(mode) for mode in VIEWS}
    for g in range(N):
        rng=np.random.default_rng([SEED,g])
        err=rng.normal(0,SIGMA,size=(2,2,T))
        noise=(err[:,0,:]-err[:,1,:])/(2*DELTA)
        for truth,a in MODELS.items():
            for mode,plan in VIEWS.items():
                actual=template(a,plan)
                data=actual+noise
                mu,dist,qualified=ds[mode]
                p={};z={};reject={}
                for alt in ("U","T"):
                    v=mu[alt]-mu["S"];length=float(np.linalg.norm(v))
                    z[alt]=None if length==0 else float(np.sum((data-mu["S"])*v)/(SE*length))
                    p[alt]=None if z[alt] is None else 1-NORM.cdf(z[alt])
                    reject[alt]=None if z[alt] is None else int(z[alt]>=Z)
                # Raw ML without qualification, ties explicitly not estimable.
                losses={k:float(np.sum((data-x)**2)/SE**2) for k,x in mu.items()}
                best=min(losses.values());winners=[k for k,l in losses.items() if l==best]
                raw=winners[0] if len(winners)==1 else "TIED"
                # Choose alternate only if its own named null rejected.
                decision=None if not qualified else raw if raw!="TIED" and (raw=="S" or reject[raw]) else "UNDECIDED"
                rows.append(dict(gid=g,truth=truth,mode=mode,budget=4*T,impulses=4,qualified=int(qualified),raw_ml=raw,decision=decision,
                                 p_U=p["U"],p_T=p["T"],z_U=z["U"],z_T=z["T"],reject_U=reject["U"],reject_T=reject["T"],
                                 observed=json.dumps(data.tolist(),separators=(",",":")),exact_response=json.dumps(actual.tolist(),separators=(",",":"))))
    metrics={}
    for truth in LABELS:
        for mode in VIEWS:
            q=[r for r in rows if r["truth"]==truth and r["mode"]==mode]
            qual=sum(r["qualified"] for r in q);correct=sum(r["decision"]==truth for r in q)
            union=sum(bool(r["reject_U"] or r["reject_T"]) for r in q)
            m=dict(n=len(q),qualified=qual,refused=len(q)-qual,correct=correct,correct_ci=wilson(correct,N),
                   raw_union=union,raw_union_ci=wilson(union,N))
            for alt in ("U","T"):
                k=sum(r["reject_"+alt]==1 for r in q);able=sum(r["reject_"+alt] is not None for r in q)
                m.update({f"reject_{alt}":k,f"estimable_{alt}":able,f"reject_{alt}_ci":wilson(k,able)})
            m["decisions"]={k:sum(r["decision"]==v for r in q) for k,v in [(x,x) for x in LABELS]+[("undecided","UNDECIDED"),("refused",None)]}
            metrics[truth+"/"+mode]=m
    dyn={k:dict(radius=float(max(abs(np.linalg.eigvals(a)))),norms=[float(np.linalg.norm(np.linalg.matrix_power(a,t),2)) for t in range(1,65)]) for k,a in MODELS.items()}
    d={k:x[1] for k,x in ds.items()}
    gate={
      "G1_alias_full_distance":d["REP"]=={"SU":0.,"ST":0.,"UT":0.} and d["OBS"]=={"SU":0.,"ST":0.,"UT":0.} and d["DIR"]["SU"]==0. and min(d["JOINT"].values())>=4,
      "G2_named_null_joint":all(metrics[t+"/JOINT"]["qualified"]==N for t in LABELS) and metrics["S/JOINT"]["raw_union_ci"][1]<=.10 and all(metrics[t+"/JOINT"]["reject_"+t+"_ci"][0]>=.80 for t in ("U","T")),
      "G3_joint_classification":all(metrics[t+"/JOINT"]["correct_ci"][0]>=.90 for t in LABELS),
      "G4_partial_design_refused":all(metrics[t+"/"+v]["refused"]==N for t in LABELS for v in ("REP","DIR","OBS")),
      "G5_miscalibration_counterexample":metrics["U/MISDECLARED"]["correct"]/N<=.2,
      "G6_transient_vs_stability":dyn["T"]["radius"]<1<max(dyn["T"]["norms"]) and dyn["U"]["radius"]>1 and dyn["S"]["radius"]<1 and all(x<1 for x in dyn["S"]["norms"])
    }
    # Verify paired exact aliases in the generated sample, not just template distances.
    for g in range(N):
        q={(r["truth"],r["mode"]):r for r in rows[g*15:(g+1)*15]}
        for mode in ("REP","OBS"):
            assert len({q[(t,mode)]["observed"] for t in LABELS})==1
        assert q[("S","DIR")]["observed"]==q[("U","DIR")]["observed"]
    result=dict(groups=N,views=len(rows),SE=SE,alpha=.05,declared_distance=d,dynamics=dyn,
                gate=gate,n_pass=int(sum(gate.values())),metrics=metrics,
                interpretation="synthetic known linear response; structural/diagnostic counterexamples not efficacy")
    with (out/"decisions.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    with (out/"summary.json").open("w") as f:json.dump(result,f,indent=2,sort_keys=True,allow_nan=False);f.write("\n")
    print(json.dumps({"gate":gate,"distance":d},sort_keys=True))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);run(p.parse_args().output)
