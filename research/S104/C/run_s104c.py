#!/usr/bin/env python3
"""S104-C frozen analytic/simulation witness; no source edits, no real individual data."""
from __future__ import annotations
import argparse
import hashlib
import importlib.util
import json
import math
import pathlib
import sys
from collections import Counter
import numpy as np
from scipy.special import i0e

HERE = pathlib.Path(__file__).resolve().parent
PROTOCOL_SHA = "7f00b0e5469e8f7f5ff87ccc32e3282ee2214665c6d0a41a809121124ca86c57"

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read_protocol():
    path = HERE / "protocol.json"
    if sha(path) != PROTOCOL_SHA:
        raise RuntimeError("Protocol modified")
    return json.loads(path.read_text())

def get_module(path, expected_sha):
    if sha(path) != expected_sha:
        raise RuntimeError("Wrong monolith")
    spec = importlib.util.spec_from_file_location("s104c_v345", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod

def geom_estimates(mod, x):
    out = {}
    for n in (256, 768):
        p = x[:n]
        vals = {
            "LB_native": mod.levina_bickel_cloud_detail(p, k=10),
            "TwoNN_native": mod.two_nn_points_detail(p),
            "LB_F3": mod.s47_f3_levina_bickel_detail(
                p, k=10, theiler=0, max_points=420
            )
        }
        ans = mod.f3_twonn_dimension(p, theiler=0, max_points=420)
        vals["TwoNN_F3"] = {
            "value": float(ans) if np.isfinite(ans) else None,
            "status":"AVAILABLE_DESCRIPTIVE" if np.isfinite(ans) else "NON_ESTIMABLE"
        }
        for key, value in vals.items():
            out[f"{key}_{n}"] = {"value": value["value"], "status":value["status"]}
    return out

def make_geometry(rng, d, family):
    raw = rng.uniform(-1.,1.,size=(768,d))
    if family == "anisotropic":
        raw *= np.geomspace(0.7,1.5,d)
    if family == "mixed":
        # Injective smooth graph, exact support dimension D, no temporal ordering.
        extra = np.array([
            np.mean(raw**2, axis=1), np.mean(np.sin(2*raw),axis=1),
            np.mean(np.cos(raw),axis=1)]).T
        raw = np.column_stack((raw, 0.7*extra))
    return raw

def choose_rates(rng, d, family):
    if family == "train":
        lam1 = np.ones(d)
    else:
        lam1 = rng.uniform(0.65,1.35,size=d)
    lam2 = rng.uniform(0.15,0.35,size=d) if family == "mixed" else np.zeros(d)
    plus = lam1/2
    minus = lam1/2
    if family == "drift":
        # First-coordinate drift is a declared challenge; not admissible nominal.
        plus[0] += .035
        minus[0] -= .035
    return plus, minus, lam2/2

def observed_counts(rng, rates, ts, draws):
    plus,minus,two = rates
    out = []
    for t in ts:
        row=[]
        for a,b,c in zip(plus,minus,two):
            x=rng.poisson(a*t,size=draws)-rng.poisson(b*t,size=draws)
            if c:
                x+=2*(rng.poisson(c*t,size=draws)-rng.poisson(c*t,size=draws))
            row.append(int(np.count_nonzero(x==0)))
        out.append(row)
    return np.asarray(out,dtype=np.int64)

def fourier_return(rates, ts, ngrid=16384):
    # Discrete Fourier quadrature on full period; real part of characteristic fn.
    theta = 2*np.pi*np.arange(ngrid)/ngrid
    plus,minus,two = rates
    re = (plus+minus)[:,None]*(np.cos(theta)-1.)+2*two[:,None]*(np.cos(2*theta)-1.)
    im = (plus-minus)[:,None]*np.sin(theta)
    return np.array([np.mean(np.exp(t*re)*np.cos(t*im),axis=1) for t in ts])

def log_slope(logy,x):
    xc=x-x.mean()
    return float(np.dot(xc, logy-logy.mean()) / np.dot(xc,xc))

def flow(logp, ts):
    x = .5*np.log(ts)
    return {str(q):log_slope(math.log(2)+(q+1)*np.log(ts)+logp,x) for q in range(3)}

def canonical(obj):
    return json.dumps(obj,sort_keys=True,ensure_ascii=False,indent=2,allow_nan=False)+"\n"

def experiment(mod,p,kind):
    ts = np.array(p["time_grid"],float)
    draws=p["return_endpoint_draws_per_axis_scale"]
    if kind == "train":
        ds=p["train"]["dimensions"]; families=["train"]; reps=p["train"]["replicates_per_dimension"]
    elif kind == "held":
        ds=p["held"]["dimensions"]; families=["anisotropic","mixed"]; reps=p["held"]["replicates_per_dimension_family"]
    else:
        ds=p["challenge"]["dimensions"]; families=["drift"]; reps=p["challenge"]["replicates_per_dimension"]
    configs=[(fam,d,r) for fam in families for d in ds for r in range(reps)]
    seeds=np.random.SeedSequence(p[f"seed_{kind}"]).spawn(len(configs))
    results=[]
    audit=Counter()
    for (fam,d,rep),seed in zip(configs,seeds):
        # Separate independent streams: geometry, rates, physical observations.
        sr,sg,sw=seed.spawn(3)
        rates=choose_rates(np.random.default_rng(sr),d,fam)
        x=make_geometry(np.random.default_rng(sg),d,fam)
        estimates=geom_estimates(mod,x)
        counts=observed_counts(np.random.default_rng(sw),rates,ts,draws)
        exact=fourier_return(rates,ts)
        exact2=fourier_return(rates,ts,ngrid=32768)
        assert np.max(np.abs(exact-exact2)) < 1e-11
        audit["fourier_grid_agreement"]+=exact.size
        if fam!="mixed" and fam!="drift":
            exact_bessel=i0e(ts[:,None]*(rates[0]+rates[1]))
            assert np.max(np.abs(exact-exact_bessel)) < 1e-11
            audit["fourier_independent_bessel"]+=exact.size
        assert np.all((counts>=0)&(counts<=draws))
        audit["count_bounds"]+=counts.size
        assert np.all(exact>0)
        audit["positive_oracle"]+=exact.size
        oracle=flow(np.log(exact).sum(axis=1),ts)
        if np.any(counts==0):
            observed=None
            status="NON_ESTIMABLE_ZERO_RETURN_COUNT"
        else:
            logp=np.log(counts/draws).sum(axis=1)
            observed=flow(logp,ts)
            status="AVAILABLE" if fam!="drift" else "OUTSIDE_NOMINAL_DRIFT_DECLARED"
            for q in (1,2):
                assert abs(observed[str(q)]-observed["0"]-2*q)<1e-12
                audit["paired_q_shift"]+=1
            # An unrecognized scale-dependent response gain exactly aliases q+1.
            hidden_gain=logp+np.log(ts)
            assert abs(flow(hidden_gain,ts)["0"]-observed["1"])<1e-12
            audit["hidden_gain_alias"]+=1
            # n changes geometry only, physical returns are fixed and independently seeded.
            assert counts.shape==(len(ts),d)
            audit["response_geometry_n_separation"]+=1
        results.append({
          "id":f"{kind}-{fam}-D{d:02}-{rep:02}","split":kind,"family":fam,"D":d,
          "rates":[v.tolist() for v in rates],"return_counts":counts.tolist(),
          "oracle_return_prob":exact.tolist(),"oracle_slope":oracle,
          "measurement_slope":observed,"status":status,"dimension_estimates":estimates
        })
    return results,dict(audit)

def data_for(rows, estimator, q):
    ids=[]; xs=[]; ys=[]; ds=[]; oracle=[]
    for row in rows:
        y=row["measurement_slope"]
        if y is None: continue
        d=row["D"]
        x=d if estimator=="known_D" else row["dimension_estimates"][estimator]["value"]
        if x is None: continue
        ids.append(row["id"]);xs.append(x);ys.append(y[str(q)]);ds.append(d);oracle.append(row["oracle_slope"][str(q)])
    return ids,np.array(xs),np.array(ys),np.array(ds),np.array(oracle)

def fit_train(rows, estimator, q):
    ids,x,y,d,oracle=data_for(rows,estimator,q)
    if len(x)<10 or np.ptp(x)==0: return None
    ref=float(np.mean(x+y))
    co=np.linalg.lstsq(np.column_stack((np.ones(len(x)),x)),y,rcond=None)[0]
    return {"n":len(x),"ref_fixed_slope":ref,"affine":[float(z) for z in co],
            "affine_ref":float(-co[0]/co[1]) if co[1]!=0 else None}

def bootstrap_diff(e_baseline,e_new,rng,nboot):
    diff=e_baseline-e_new
    inds=rng.integers(0,len(diff),size=(nboot,len(diff)))
    means=diff[inds].mean(axis=1)
    return {"delta":float(diff.mean()),"ci95":[float(v) for v in np.quantile(means,[.025,.975])],
            "n":len(diff)}

def summarize(p,rows):
    train=[r for r in rows if r["split"]=="train"]
    held=[r for r in rows if r["split"]=="held"]
    drift=[r for r in rows if r["split"]=="challenge"]
    estimators=["known_D"]+list(train[0]["dimension_estimates"])
    fits={e:{str(q):fit_train(train,e,q) for q in range(3)} for e in estimators}
    tables={}
    abs_errors={}
    for fam in ["anisotropic","mixed","all_held","drift"]:
        subset=drift if fam=="drift" else held if fam=="all_held" else [r for r in held if r["family"]==fam]
        tables[fam]={}
        for e in estimators:
            tables[fam][e]={}
            for q in range(3):
                ids,x,y,d,oracle=data_for(subset,e,q)
                if not len(x):
                    tables[fam][e][str(q)]={"n":0,"total":len(subset)}
                    continue
                preds={f"R{r}":r-x for r in p["fixed_refs"]}
                f=fits[e][str(q)]
                if f:
                    preds["fit_ref"]=f["ref_fixed_slope"]-x
                    a,b=f["affine"]
                    preds["fit_affine"]=a+b*x
                preds["physical_D_q_specific"]=2*(q+1)-d
                preds["finite_fourier_oracle"]=oracle
                errs={k:np.abs(v-y) for k,v in preds.items()}
                abs_errors[(fam,e,q)]=errs
                tables[fam][e][str(q)]={"n":len(x),"total":len(subset),
                    "dimension_mae":float(np.mean(np.abs(x-d))),
                    "slope_mae":{k:float(v.mean()) for k,v in errs.items()},
                    "observed_slope_mean":float(y.mean())}
    rng=np.random.default_rng(p["seed_bootstrap"])
    comparisons={}
    def compare(name,fam,e,q,old,new):
        a=abs_errors[(fam,e,q)]
        stat=bootstrap_diff(a[old],a[new],rng,p["bootstrap_replicates"])
        stat["passes_margin_CI"] = stat["delta"]>.25 and stat["ci95"][0]>0
        comparisons[name]=stat
        return stat["passes_margin_CI"]
    g1=[];g2=[];g3=[];g4=[]
    for fam in ("anisotropic","mixed"):
        for r in p["fixed_refs"]:
            if r!=4:
                g1.append(compare(f"G1_{fam}_q1_R{r}_vs_R4",fam,"known_D",1,f"R{r}","R4"))
        for q,ref in ((0,2),(2,6)):
            g2.append(compare(f"G2_{fam}_q{q}_R4_vs_R{ref}",fam,"known_D",q,"R4",f"R{ref}"))
            g3.append(compare(f"G3_{fam}_q{q}_R4_vs_fit",fam,"LB_native_768",q,"R4","fit_ref"))
        for q in range(3):
            t=tables[fam]["LB_native_768"][str(q)]
            g4.append(t["n"]/t["total"]>=.9 and t["slope_mae"]["fit_affine"]<=t["slope_mae"]["physical_D_q_specific"])
    # Descriptive alias and threshold observations: q are paired by construction.
    threshold={}
    for fam in ("anisotropic","mixed"):
        threshold[fam]={}
        subset=[r for r in held if r["family"]==fam and r["measurement_slope"] is not None]
        for q in range(3):
            ref=2*(q+1)
            x=[r for r in subset if r["D"]==ref]
            threshold[fam][str(q)]={"D":ref,"n":len(x),
                "mean_abs_slope":float(np.mean([abs(r["measurement_slope"][str(q)]) for r in x])),
                "slopes":[r["measurement_slope"][str(q)] for r in x]}
    dimension_n=[]
    for r in held:
        for name in ("LB_native","TwoNN_native","LB_F3","TwoNN_F3"):
            a=r["dimension_estimates"][f"{name}_256"]["value"];b=r["dimension_estimates"][f"{name}_768"]["value"]
            if a is not None and b is not None:
                dimension_n.append((name,abs(a-b),(a>4)!=(b>4)))
    nsummary={name:{"pairs":len([p for p in dimension_n if p[0]==name]),
                    "mean_abs_difference":float(np.mean([p[1] for p in dimension_n if p[0]==name])),
                    "sign4_flips":sum(p[2] for p in dimension_n if p[0]==name)}
              for name in ("LB_native","TwoNN_native","LB_F3","TwoNN_F3")}
    return {"fits_train":fits,"tables":tables,"comparisons":comparisons,
            "gates":{"G1_q1_R4":all(g1),"G2_other_thresholds":all(g2),
                     "G3_calibration_out_of_q1":all(g3),"G4_estimator_beats_physical":all(g4),
                     "G5_controls":"see audit"},
            "near_threshold_observed":threshold,"geometry_n_sensitivity":nsummary,
            "status_counts":dict(Counter(r["status"] for r in rows))}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--monolith",type=pathlib.Path,default=HERE.parent/"frozen/TLog_V3_4_5_Universel_Candidate.py")
    parser.add_argument("--output",type=pathlib.Path,default=HERE/"results.json")
    parser.add_argument("--only",choices=("all","train","held","challenge"),default="all")
    args=parser.parse_args()
    p=read_protocol();mod=get_module(args.monolith,p["frozen_monolith_sha256"])
    groups=[]; audits={}
    for name in ("train","held","challenge"):
        if args.only not in ("all",name): continue
        result,audit=experiment(mod,p,name)
        groups.extend(result);audits[name]=audit
        print(f"{name}: {len(result)} groups, {audit}",flush=True)
    out={"protocol_sha":PROTOCOL_SHA,"monolith_sha":p["frozen_monolith_sha256"],
         "audit":audits,"groups":groups,
         "environment":{"numpy":np.__version__,"python":".".join(map(str,sys.version_info[:3]))}}
    if args.only=="all":
        out["summary"]=summarize(p,groups)
    with args.output.open("x",encoding="utf-8") as f:
        f.write(canonical(out))
if __name__=="__main__":
    main()
