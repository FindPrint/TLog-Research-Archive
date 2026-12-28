"""Independent structural/numerical audits using frozen DEV fit and saved outputs.
No HELD refit; generator reconstruction only, plus prospective DEV perturbation test.
"""
import hashlib, pathlib, json,itertools, math, collections
import numpy as np
import s76b as b
p=pathlib.Path(__file__).resolve().parent
checks=0
def check(v,msg):
    global checks
    if not v:raise AssertionError(msg)
    checks+=1
for name in ["PRE_DEV.sha256","FIT_FROZEN.sha256","AUX_PRE_HELD.sha256"]:
    for row in (p/name).read_text().splitlines():
        h,f=row.split(maxsplit=1);check(hashlib.sha256((p/f).read_bytes()).hexdigest()==h,f)
fit=b.load("fit.json");dev=b.load("DEV.json");ref=b.load("REF.json");held=b.load("HELD.json")
namespaces=b.P["namespaces"];check(len(set(namespaces.values()))==3,"unique namespaces")
for s,rows in [("DEV",dev),("REF",ref),("HELD",held)]:
    check(len(rows)==b.P["groups"][s],s)
    check(len({r["gid"] for r in rows})==len(rows),s)
    if s!="REF":check(len({tuple(r["bits"]) for r in rows})==64,"full factorial")
    for rec in rows:
        gen=b.generate(s,rec["gid"]);check(b.clean(gen["y"][:256])==rec["observed"],"prefix regeneration")
        check(b.clean(gen["targets"])==rec["targets"],"targets")
        check(gen["quality"]==rec["quality"],"quality")
        if s!="REF":
            q=rec["truth"];bits=np.array(rec["bits"])
            check(b.clean(gen["truth"])==q,"oracle regeneration")
            check(abs(q["return_ratio_C1_12"]-q["return_ratio_C1_analytic"])<1e-11,"C1 exact paired perturbation")
            check(abs(q["return_ratio_C4_12"]-q["return_ratio_C4_analytic"])<1e-11,"C4 exact paired perturbation")
            check(q["return_ratio_C1_analytic"]==((1. if bits[0] else .84)**12),"C1 analytic truth")
            check(q["return_ratio_C4_analytic"]==((.965 if bits[3] else .53)**12),"C4 analytic truth")
            check(q["event_slot"]==(rec["event"] if bits[2] else None),"event scheduling")
            check(q["latent_phase_at_cutoff"]==int(bits[5]),"pre-switch phase")
            check(q["response_C2"]<1 if bits[1] else q["response_C2"]==1,"saturation probe")
            check(q["mode_count"]==(3 if bits[4] else 1),"mode oracle")
            for hi,h in enumerate(b.H):
                # Independent analytic regime schedule and derivative interval.
                slots=np.arange(256,256+h)
                transition=(slots>=rec["event"])&bool(bits[2])
                expanding=np.logical_xor(bool(bits[5]),transition)
                frac=float(expanding.mean());tgt=list(bits)
                tgt[2]=int(transition[-1]);tgt[5]=int(expanding[-1])
                check(rec["targets"][hi]==tgt,"future phase and actual switch")
                check(abs(q["future_expanding_fraction"][hi]-frac)<1e-14,"future expanding fraction")
                p0=q["skew_tent_p"];lo=-math.log(max(p0,1-p0));hi0=-math.log(min(p0,1-p0))
                x=q["future_mean_log_tangent"][hi];low=(1-frac)*math.log(.62)+frac*lo;high=(1-frac)*math.log(.62)+frac*hi0
                check(low-1e-12<=x<=high+1e-12,"exact tangent interval")
        elif rec["phi"]==0.:
            d=rec["iid_permutation_diagnostic"];check(len(d["null"])==199 and d["p"]==(1+sum(v>=d["observed"] for v in d["null"]))/200,"IID rank formula")
        for w,view in zip(b.W,rec["views"]):
            check(w==view["w"] and view["cutoff"]==256,"window supports")
            q=view["qualified"];check(set(q["fields"])==set(b.NAMES) and len(q["fields"])==29 and not q["classes_aggregated"],"29 separate")
            check(q["n_raw"]==w and q["physical_qualification"]=="NOT_ESTABLISHED","descriptive")
            for k,field in q["fields"].items():
                if rec["quality"]=="gapped":
                    check(field["value"] is None and field["status"]=="REFUSED_PREFLIGHT","gap not compacted")
                elif field["value"] is None:
                    check(field["status"] in ("NON_ESTIMABLE","REFUSED_PREFLIGHT"),"missing status")
                elif field["kind"]=="numeric":
                    check(math.isfinite(field["value"]) and field["status"] in ("AVAILABLE_POINT","AVAILABLE_ZERO"),"point status")
                else:
                    check(field["status"]=="AVAILABLE_CATEGORY","category status")
            check(view["quality_pass"]==(q["status"]=="AVAILABLE_DESCRIPTIVE" and rec["quality"]!="noisy"),"gate explicit")
            check(view["quality_name"]==rec["quality"],"C7 support metadata")
# Deliberately alter only unseen suffix of an ordinary DEV trajectory; exact output must survive.
old=b.generate
def perturb(s,g):
    r=old(s,g);r["y"][256:]=1e10;return r
idx=0
ordinary=b.bank_one(("DEV",idx))
b.generate=perturb
changed=b.bank_one(("DEV",idx))
b.generate=old
check(ordinary==changed,"prospective suffix invariance")
# Native support ranges and model predictions from saved fit; audit the normal equations
preds=b.load("predictions.json")
max_kkt=0.;max_prediction_diff=0.;fit_count=0;prediction_count=0
clipped={};unavailable={}
for wi,w in enumerate(b.W):
    f=fit["windows"][str(w)]
    dr=[b.feature_row(r["views"][wi],f["spec"]) for r in dev]
    hr=[b.feature_row(r["views"][wi],f["spec"]) for r in held]
    check(all(x[1]==f["keys"] for x in dr+hr),"feature order exact")
    r_idx=dr[0][3]
    for r,feat in zip(dev+held,dr+hr):
        if r["quality"]!="clean":
            check(all(feat[0][i] is None for i in r_idx),"C7 support restricted to clean")
        else:
            check(all(feat[0][i] is None or (0<feat[0][i]<1) for i in r_idx),"C7 finite rank range")
    X=b.transform([x[0] for x in dr],f["pp"])
    Z=b.transform([x[0] for x in hr],f["pp"])
    clipped[str(w)]={"DEV":int(np.sum(abs(X)==12)),"HELD":int(np.sum(abs(Z)==12))}
    unavailable[str(w)]={name:int(sum(r["views"][wi]["qualified"]["fields"][name]["value"] is None for r in held)) for name in b.NAMES}
    Y=np.array([r["targets"] for r in dev]).reshape(len(dev),-1)
    for name,model in f["fits"].items():
        idx=model["idx"];ws=np.array(model["weights"]);coef=np.array(model["coef"]);bias=np.array(model["intercept"])
        xx=X[:,idx]*ws;res=xx@coef+bias-Y
        grad=xx.T@res+b.P["ridge_lambda"]*coef
        eps=max(float(np.max(np.abs(grad))),float(np.max(np.abs(res.sum(axis=0)))))
        max_kkt=max(max_kkt,eps);check(eps<1e-8,"ridge stationarity")
        # Explicit dot product per row vs saved vectorized predictions. Tolerance only used for independent arithmetic order.
        zz=Z[:,idx]*ws;want=np.array(preds[str(w)][name]).reshape(len(held),-1)
        calc=np.asarray([np.clip(np.sum(row[:,None]*coef,axis=0)+bias,1e-6,1-1e-6) for row in zz])
        delta=float(np.max(abs(calc-want)));max_prediction_diff=max(max_prediction_diff,delta)
        check(delta<1e-12,"held prediction from saved fit")
        fit_count+=1;prediction_count+=calc.size
# Ensure the literal H7 grouping and all pseudo partitions have precisely same raw columns and weight energy.
for w in b.W:
    m=fit["windows"][str(w)]["fits"];raw=m["RAW29"]
    for k,v in m.items():
        if k=="H7_GROUP" or k.startswith("PSEUDO_"):
            check(sorted(v["idx"])==sorted(raw["idx"]),"same columns")
            check(abs(sum(x*x for x in v["weights"])-len(raw["idx"]))<1e-10,"same total weight energy")
result=dict(checks=checks,fit_count=fit_count,prediction_count=prediction_count,max_kkt=max_kkt,max_explicit_dot_delta=max_prediction_diff,clipped_cells=clipped,unavailable_held=unavailable,suffix_invariance=True,held_refit=False)
(p/"audit.json").write_text(json.dumps(result,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n")
print(json.dumps({k:v for k,v in result.items() if k not in ("clipped_cells","unavailable_held")}))
