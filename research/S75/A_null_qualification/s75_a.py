"""S75-A: pre-registered synthetic observation vs null-adequacy factorial.
No native TLog estimator changes; analytic simple detector comparator.
Run: python s75_a.py calibrate; then python s75_a.py held [--suffix replay].
"""
from pathlib import Path
import argparse, csv, hashlib, json, math, sys
import numpy as np

HERE=Path(__file__).resolve().parent
OBS=("good","high_noise","coarse","gap","even_cadence","short")
CONTEXT=("none","calibrated","declared_unknown")
MECH=("step","odd_pulse")
WINDOWS=(32,64,128)
N_CAL=512
N_HELD=192
NS=7501007
ALPHA=.05
DELTA=.75
GAMMA=1.0
# group-level omnibus: max of three predeclared, nested window mean contrasts.
# No dependent windows treated as independent groups.

def write_json(path,obj):
    path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n")

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def make(seed,obs,ctx,mech,y):
    t=np.arange(-64,64)
    sigma=3.0 if obs=="high_noise" else .65
    resolution=4.0 if obs=="coarse" else 0.
    mask=np.ones(t.size,bool)
    if obs=="gap": mask &= (t < -12)|(t >= 12)
    if obs=="even_cadence": mask &= t%2==0
    if obs=="short": mask &= (t>=-4)&(t<4)
    pulse=(t>=0).astype(float)
    if mech=="odd_pulse": pulse *= (t%2!=0)
    # nuisance is a measurement offset, not physical transition
    nuisance=GAMMA*(t>=0) if ctx!="none" else np.zeros(t.size)
    rng=np.random.default_rng(np.random.SeedSequence(seed))
    physical=rng.normal(0,sigma,t.size)+DELTA*y*pulse
    values=physical+nuisance
    if resolution: values=np.round(values/resolution)*resolution
    return t[mask],values[mask],pulse[mask],nuisance[mask],sigma,resolution

def scope(t,w):
    ix=(t>=-w//2)&(t<w//2)
    return ix&(t<0),ix&(t>=0)

def score(t,values,sigma):
    scores=[]
    for w in WINDOWS:
        a,b=scope(t,w)
        if not a.any() or not b.any(): scores.append(None); continue
        se=sigma*math.sqrt(1/a.sum()+1/b.sum())
        scores.append(abs(float(values[b].mean()-values[a].mean()))/se)
    finite=[v for v in scores if v is not None]
    return max(finite) if finite else None,scores

def observation(t,pulse,sigma,resolution):
    # Physical target: an effect of at least DELTA in known, declared
    # intervention shape. This suitability test does not inspect observed y.
    issues=[]
    a,b=scope(t,max(WINDOWS))
    if min(a.sum(),b.sum())<8: issues.append("support_short")
    if not a.any() or not b.any() or t[b].min()-t[a].max()>4:
        issues.append("boundary_gap")
    if resolution > DELTA/4: issues.append("resolution_coarse")
    snr=[]
    for w in WINDOWS:
        a,b=scope(t,w)
        if not a.any() or not b.any(): continue
        effect=DELTA*abs(float(pulse[b].mean()-pulse[a].mean()))
        snr.append(effect/(sigma*math.sqrt(1/a.sum()+1/b.sum())))
    if not snr or max(snr)==0: issues.append("zero_sensitivity")
    elif max(snr)<2.5: issues.append("design_snr_below_2_5")
    return not issues,issues,max(snr) if snr else 0.

def c7_contract(ctx,model):
    # The declared causal/physical attribution target is direct physical change.
    # If the statistical model ignores a declared measurement offset, it does
    # not answer that target. An unknown-but-declared offset cannot be adjusted.
    if ctx=="none": return True,"compatible_no_declared_offset"
    if ctx=="calibrated" and model=="adjusted": return True,"compatible_calibrated_offset"
    return False,"known_omitted_offset" if ctx=="calibrated" else "offset_unidentified"

def statistic(data,ctx,model):
    t,v,_,u,sig,_=data
    # A missing calibration is explicitly not imputed. 'adjusted' then computes
    # the same *descriptive raw* statistic with an inadmissible physical claim.
    return score(t,v-u if ctx=="calibrated" and model=="adjusted" else v,sig)

def key(obs,ctx):
    return obs+"/"+("calibrated" if ctx=="calibrated" else "none")

def calibrate(out):
    cal={}
    for i,obs in enumerate(OBS):
        for j,ctx in enumerate(("none","calibrated")):
            # null has no physical signal, so mechanism irrelevant
            vals=[statistic(make((NS,0,i,j,r),obs,ctx,"step",0),ctx,"adjusted")[0]
                  for r in range(N_CAL)]
            cal[key(obs,ctx)]=sorted(vals)
    write_json(out/"calibration.json",cal)

def pvalue(s,arr):
    return (1+N_CAL-int(np.searchsorted(arr,s,side="left")))/(N_CAL+1)

def wilson(k,n):
    if not n:return [None,None]
    p=k/n; z=1.959963984540054
    c=(p+z*z/(2*n))/(1+z*z/n)
    h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return [max(0.,c-h),min(1.,c+h)]

def tab(rows,policy):
    n=len(rows); dec=[r for r in rows if r[policy]!="REFUSE"]
    alerts=sum(r[policy]=="REJECT" for r in rows)
    errors=sum((r[policy]=="REJECT")!=bool(r["target"]) for r in dec)
    return dict(n=n,decided=len(dec),coverage=len(dec)/n if n else None,
                alerts=alerts,rate=alerts/n if n else None,
                rate_ci95=wilson(alerts,n),selective_risk=errors/len(dec) if dec else None,
                errors=errors)

def held(out,cal):
    rows=[]
    for i,obs in enumerate(OBS):
        for j,ctx in enumerate(CONTEXT):
            for k,mech in enumerate(MECH):
                for y in (0,1):
                    for rep in range(N_HELD):
                        seed=(NS,1,i,j,k,y,rep)
                        data=make(seed,obs,ctx,mech,y)
                        t,v,pulse,u,sigma,res=data
                        q8,issues,snr=observation(t,pulse,sigma,res)
                        # Both candidate taxonomies receive exact identical raw
                        # data, declared context, calibration & support metadata.
                        arrsha=hashlib.sha256(t.astype("<i8").tobytes()+v.astype("<f8").tobytes()).hexdigest()
                        for model in ("raw","adjusted"):
                            q7,reason=c7_contract(ctx,model)
                            s,ss=statistic(data,ctx,model)
                            # For raw statistic, the named reference ignores
                            # offsets. This is intentional misspecification for
                            # the direct physical target, not a valid FPR.
                            ckey=key(obs,ctx if model=="adjusted" else "none")
                            p=pvalue(s,cal[ckey])
                            dec="REJECT" if p<=ALPHA else "NON_REJECT"
                            fused=dec if q7 and q8 else "REFUSE"
                            typed=dec if q8 and q7 else "REFUSE"
                            status=("QUALIFIED_"+dec if q7 and q8 else
                                    "INADEQUATE_BOTH" if not q7 and not q8 else
                                    "INADEQUATE_NULL" if not q7 else "INADEQUATE_OBSERVATION")
                            rows.append(dict(obs=obs,context=ctx,mechanism=mech,target=y,rep=rep,
                                seed=":".join(map(str,seed)),input_sha256=arrsha,model=model,
                                n=len(t),sigma=sigma,resolution=res,planned_snr=snr,score=s,
                                scores=json.dumps(ss,separators=(",",":")),p=p,c7_ok=q7,c8_ok=q8,
                                c7_reason=reason,c8_issues=";".join(issues),
                                c7_only=dec,h7_fused=fused,h8_typed=typed,h8_status=status))
    fields=list(rows[0])
    with (out/"decisions.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
    # H7 and H8 identical decision-level rules deliberately; distinct typed reasons.
    assert all(r["h7_fused"]==r["h8_typed"] for r in rows)
    assert all(len({r["input_sha256"] for r in rows[i:i+2]})==1 for i in range(0,len(rows),2))
    strata=[]
    for obs in OBS:
        for ctx in CONTEXT:
            for mech in MECH:
                for y in (0,1):
                    for model in ("raw","adjusted"):
                        cell=[r for r in rows if (r["obs"],r["context"],r["mechanism"],r["target"],r["model"])==(obs,ctx,mech,y,model)]
                        assert len(cell)==N_HELD
                        strata.append(dict(obs=obs,context=ctx,mechanism=mech,target=y,model=model,
                            c7_ok=cell[0]["c7_ok"],c8_ok=cell[0]["c8_ok"],
                            c8_issues=cell[0]["c8_issues"],**{p:tab(cell,p) for p in ("c7_only","h7_fused","h8_typed")}))
    # Non-duplicated primary independent groups: adjusted model only.
    primary=[r for r in rows if r["model"]=="adjusted"]
    qual=[r for r in primary if r["c7_ok"] and r["c8_ok"]]
    clean0=[r for r in qual if not r["target"] and r["obs"]=="good"]
    clean1=[r for r in qual if r["target"] and r["obs"]=="good"]
    eligible0=[r for r in qual if not r["target"]]
    eligible1=[r for r in qual if r["target"]]
    unqualified=[r for r in rows if not (r["c7_ok"] and r["c8_ok"])]
    # strata gate (predeclared) assessed across independent groups within each
    # primary H0 eligible cell, not pooled candidate nulls or windows.
    h0cells=[s for s in strata if s["model"]=="adjusted" and s["target"]==0 and s["c7_ok"] and s["c8_ok"]]
    gates={
      "all_eligible_H0_point_rate_le_0_05_and_Wilson_upper_le_0_10":
        all(s["h8_typed"]["rate"]<=.05 and s["h8_typed"]["rate_ci95"][1]<=.10 for s in h0cells),
      "clean_alternative_power_ge_0_70":tab(clean1,"h8_typed")["rate"]>=.70,
      "all_ineligible_physical_claims_refused":all(r["h8_typed"]=="REFUSE" for r in unqualified),
      "typed_and_fused_decisions_equal":all(r["h8_typed"]==r["h7_fused"] for r in rows),
    }
    # Exact observational counterexample pairs, fresh separate witness seeds:
    # phase-locked even cadence sees no odd-pulse effect; a declared unknown
    # offset and identically sized physical step are alternative mechanisms
    # yielding the same raw readings when the context is unavailable.
    alias=[]
    for r in range(64):
        s=(NS,2,r)
        a=make(s,"even_cadence","none","odd_pulse",0)
        b=make(s,"even_cadence","none","odd_pulse",1)
        assert np.array_equal(a[0],b[0]) and np.array_equal(a[1],b[1])
        alias.append(hashlib.sha256(a[1].astype("<f8").tobytes()).hexdigest())
    write_json(out/"summary.json",dict(independent_groups=len(primary),decision_rows=len(rows),
        alias_pairs=len(alias),alias_hashes=alias,
        primary_null_eligible=tab(eligible0,"h8_typed"),
        primary_alt_eligible=tab(eligible1,"h8_typed"),
        clean0=tab(clean0,"h8_typed"),clean1=tab(clean1,"h8_typed"),
        primary_all={p:tab(primary,p) for p in ("c7_only","h7_fused","h8_typed")},
        ineligible_decisions=len(unqualified),gates=gates,strata=strata))
    print("GROUPS",len(primary),"ROWS",len(rows),"GATES",gates)

def main():
    ap=argparse.ArgumentParser();ap.add_argument("phase",choices=("calibrate","held"))
    ap.add_argument("--suffix",default="")
    args=ap.parse_args()
    if args.phase=="calibrate": calibrate(HERE);return
    freeze=json.loads((HERE/"freeze.json").read_text())
    for n,h in freeze["hashes"].items():
        if sha(HERE/n)!=h: raise ValueError("freeze mismatch "+n)
    out=HERE/("held"+args.suffix);out.mkdir(exist_ok=False)
    held(out,json.loads((HERE/"calibration.json").read_text()))
if __name__=="__main__": main()
