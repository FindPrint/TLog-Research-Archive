"""Expérience S81-A : contrat de qualification universel, synthétique."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
import importlib.util
import sys

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parent / "root" / "TLog_V3_2_6_Universel_Candidate.py"
ENGINE_SHA = "0165f55e785885c918767c5fb1de9d397d46f2832e40a0f13d13eb947437b636"
WINDOWS = [.35,.65,1.]
HORIZONS = [.25,.5,.85]
SCENARIOS = ["clean","axis","unit","support","mechanism","reference","detectable_bias","hidden_bias"]
UNITS = {"m":1., "cm":.01, "mm":.001}
spec = importlib.util.spec_from_file_location("tlog_s81", ENGINE)
assert hashlib.sha256(ENGINE.read_bytes()).hexdigest() == ENGINE_SHA
engine = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = engine
spec.loader.exec_module(engine)


def contract(meta, x, q, ref, standard):
    """Ne lit ni la famille ni le scénario ni le signe futur."""
    reasons = []
    x, q, ref, standard = map(np.asarray, (x,q,ref,standard))
    axis = meta.get("axis", {})
    if axis.get("quantity") not in {"physical_length"} or axis.get("unit") not in UNITS:
        reasons.append("AXIS_UNQUALIFIED")
    # Literal benchmark supports declared length only; others require adapters.
    if meta.get("response_unit") != meta.get("reference_unit"):
        reasons.append("INCOMMENSURABLE_RESPONSE")
    if not (meta.get("n_nominal") == 24 and meta.get("n_retained") == len(x) == len(q) == len(ref) == 24
            and all(np.all(np.isfinite(a)&(a>0)) for a in (x,q,ref))
            and np.all(np.diff(x)>0)):
        reasons.append("SUPPORT_UNQUALIFIED")
    if meta.get("n_effective") is not None:
        reasons.append("EFFECTIVE_COUNT_UNJUSTIFIED")
    if not isinstance(meta.get("m_embedding"), int) or meta.get("dimension_role") != "spatial_declared":
        reasons.append("DIMENSION_ROLE_UNQUALIFIED")
    if meta.get("mechanism") not in {"declared_power_reference", "empirical_reference"} or not meta.get("mechanism_source"):
        reasons.append("MECHANISM_UNQUALIFIED")
    if meta.get("reference_source") not in {"independent_standard", "independent_empirical"}:
        reasons.append("REFERENCE_UNQUALIFIED")
    if len(standard)!=3 or not np.all(np.isfinite(standard)) or np.max(np.abs(standard))>.08:
        reasons.append("CALIBRATION_FAILED")
    return sorted(reasons)


def draw(split, i, null=False):
    seeds = {"dev":918113,"cal":918223,"held":918337}
    rng=np.random.default_rng(seeds[split]+i*10007+(4000007 if null else 0))
    idx=i%2 if split!="held" else i%4
    sign=rng.choice([-1.,1.])
    a=rng.uniform(.12,.65)*sign
    c=rng.uniform(-.34,.34)
    b=rng.uniform(1.8,5.2)
    origin=rng.uniform(.1,3.)
    base=rng.normal()
    def rel(t):
        if null: return np.zeros_like(t)
        if split!="held":
            return a*t+(c*t*t if idx else 0.)
        return a*t + [lambda x:c*np.tanh(2*(x-.9)),
                      lambda x:c*np.sin(4*x)*np.exp(-.3*x),
                      lambda x:c*(1-np.exp(-3*x)),
                      lambda x:c*x**3][idx](t)
    y=[int(rel(np.array([1+h]))[0]>rel(np.array([1.]))[0]) for h in HORIZONS]
    return rng,rel,b,origin,base,y


def records(split, count, null=False):
    for i in range(count):
        rng,rel,b,origin,base,y=draw(split,i,null)
        for wi,w in enumerate(WINDOWS):
            t=np.linspace(1-w,1,24)
            logx=np.log(origin)+t
            q0=base+b*t+rel(t)+rng.normal(0,.06,24)
            r0=base+b*t+rng.normal(0,.03,24)
            cal=rng.normal(0,.015,3)
            for scenario in (["clean"] if split!="held" else SCENARIOS):
                q=q0.copy(); r=r0.copy(); x=np.exp(logx); standard=cal.copy()
                meta={"axis":{"quantity":"physical_length","unit":"m"},"response_unit":"relative_signal","reference_unit":"relative_signal","n_nominal":24,"n_retained":24,"n_effective":None,
                      "spatial_D":3 if i%2 else 2,"fractal_d":None,"m_embedding":2,"dimension_role":"spatial_declared",
                      "mechanism":"declared_power_reference" if i%2 else "empirical_reference","mechanism_source":"independent_mechanism_specification",
                      "reference_source":"independent_standard" if i%2 else "independent_empirical","null":"NO_RELATIVE_SCALE_RESPONSE"}
                if scenario=="axis":
                    meta["axis"]["quantity"]="row_number"; x=np.arange(1,25)
                elif scenario=="unit": meta["reference_unit"]="incompatible_signal"; r+=.12*t
                elif scenario=="support": meta["n_retained"]=23; q+=.38*t
                elif scenario=="mechanism": meta["mechanism_source"]=""; q+=.45*t
                elif scenario=="reference": meta["reference_source"]="unverified"; r+=.45*t
                elif scenario in ("detectable_bias","hidden_bias"):
                    shift=.75*(-1 if i%2 else 1)
                    q+=shift*t
                    if scenario=="detectable_bias": standard+=shift
                reasons=contract(meta,x,np.exp(q),np.exp(r),standard)
                desc=engine.scale_tension(x,np.exp(q),np.exp(r))
                lr=np.log(x)
                z=q-r
                slope=np.polyfit(lr,z,1)[0]
                # Same numeric features on both sides; only qualification differs.
                features=[slope,float(desc["cumulative"])/(lr[-1]-lr[0]),
                          float(np.mean(desc["local"][:8])),float(np.mean(desc["local"][-8:])),
                          float(np.std(z)),float(np.polyfit(lr-lr.mean(),z,2)[0])]
                yield {"group":i,"w":wi,"scenario":scenario,"reasons":reasons,"features":features,"y":y,"null_stat":abs(slope)}


def dump(path, obj): Path(path).write_text(json.dumps(obj,sort_keys=True,indent=2)+"\n")
def load(path): return json.loads(Path(path).read_text())


def fit(path):
    dev=list(records("dev",96)); null=list(records("cal",32,True)); cal=list(records("cal",64))
    fit={"models":{},"null_cutoffs":{},"counts":{"dev":96,"cal":64,"null_cal":32},"engine_sha":ENGINE_SHA}
    for wi in range(3):
        rows=[r for r in dev if r["w"]==wi]
        cut=np.sort([r["null_stat"] for r in null if r["w"]==wi])
        # Finite conformal rank: ceil((B+1)*.95)=32, controlled by exchangeability only.
        fit["null_cutoffs"][str(wi)]=float(cut[-1])
        for hi in range(3):
            model=LogisticRegression(max_iter=2000,C=1.,random_state=4).fit([r["features"] for r in rows],[r["y"][hi] for r in rows])
            fit["models"][f"{wi}-{hi}"]={"coef":model.coef_[0].tolist(),"intercept":float(model.intercept_[0])}
    dump(path,fit)


def wilson(k,n):
    z=1.95996398454; p=k/n
    return (p+z*z/(2*n)+z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)))/(1+z*z/n)


def evaluate(fitpath,out):
    fit=load(fitpath); rows=list(records("held",128)); nrows=list(records("held",64,True))
    results={}; rng=np.random.default_rng(919999)
    for wi in range(3):
        view=[r for r in rows if r["w"]==wi]
        accepted=np.array([not r["reasons"] for r in view])
        clean=np.array([r["scenario"]=="clean" for r in view]); hidden=np.array([r["scenario"]=="hidden_bias" for r in view])
        cut=fit["null_cutoffs"][str(wi)]
        nclean=[r for r in nrows if r["w"]==wi and r["scenario"]=="clean"]
        fpr=sum(r["null_stat"]>cut for r in nclean)
        for hi in range(3):
            m=fit["models"][f"{wi}-{hi}"]
            logits=np.array([r["features"] for r in view])@np.array(m["coef"])+m["intercept"]
            y=np.array([r["y"][hi] for r in view]); errors=(logits>=0)!=y
            k=int(accepted.sum()); top=np.argsort(-abs(logits),kind="stable")[:k]
            confidence=np.zeros(len(view),bool); confidence[top]=True
            qerr=float(errors[accepted].mean()); cerr=float(errors[confidence].mean())
            # Paired cluster bootstrap; fixed decisions and masks; actual coverage reported.
            eq=(errors*accepted).reshape(-1,8); ec=(errors*confidence).reshape(-1,8)
            aq=accepted.reshape(-1,8); ac=confidence.reshape(-1,8)
            samples=rng.integers(0,128,size=(3000,128))
            delta=ec[samples].sum(axis=(1,2))/ac[samples].sum(axis=(1,2))-eq[samples].sum(axis=(1,2))/aq[samples].sum(axis=(1,2))
            results[f"{wi}-{hi}"]={"accepted":k,"total":len(view),"qualified_risk":qerr,"confidence_risk":cerr,"all_risk":float(errors.mean()),"clean_risk":float(errors[clean].mean()),"hidden_risk":float(errors[hidden].mean()),"gain":cerr-qerr,"ci":[float(v) for v in np.quantile(delta,[.025,.975])],
             "scenarios":{s:{"accepted":sum(not r["reasons"] for r in view if r["scenario"]==s),"errors":int(errors[[r["scenario"]==s for r in view]].sum())} for s in SCENARIOS},
             "null_false_alerts":int(fpr),"null_groups":64,"null_wilson_upper":wilson(fpr,64)}
    primary=results["2-1"]
    gates={"clean":primary["scenarios"]["clean"]["accepted"]==128,"invalid":sum(primary["scenarios"][s]["accepted"] for s in SCENARIOS[1:7])<=.05*768,"risk":primary["gain"]>=.05 and primary["ci"][0]>0,"null":primary["null_false_alerts"]/64<=.05 and primary["null_wilson_upper"]<=.15}
    d=np.arange(1.,9.); n=np.arange(2.,10.); g=np.log(n)
    gauge=max(float(np.max(abs((d-r)*g+(r-4)*g-(d-4)*g))) for r in [1,2,3,5,8])
    dump(out,{"primary":"2-1","results":results,"gates":gates,"gauge_max_error":gauge,"engine_sha":ENGINE_SHA})


if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("phase",choices=["fit","held"]);p.add_argument("--fit",default="fit.json");p.add_argument("--out",default="results.json");a=p.parse_args()
    if a.phase=="fit":fit(a.fit)
    else:evaluate(a.fit,a.out)
