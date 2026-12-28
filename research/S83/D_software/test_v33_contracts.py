"""Independent software-contract probes, not scientific evaluation."""
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import numpy as np
from scipy.integrate import solve_ivp

ROOT=Path(__file__).resolve().parent
CAND=ROOT/"TLog_V3_3_0_Universel_Candidate.py"
PARENT=ROOT.parent/"shared"/"TLog_V3_2_7_Universel_Candidate.py"
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m)
    return m
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def strict_json(text):
    def bad(t): raise ValueError(t)
    return json.loads(text,parse_constant=bad)

def fixture_flow():
    p=[.68,3.62,.39]; b=[1.,1.2,1.8,2.7,4.5]; ell=np.log(b)
    def group(name,D,u0):
        sol=solve_ivp(lambda l,u:p[0]*(p[1]-D)*u-p[2]*u**2,
                      (0,ell[-1]),[u0],t_eval=ell,rtol=2e-12,atol=1e-13)
        assert sol.success
        return {"group":name,"b":b,"D":D,"u":sol.y[0].tolist()}
    train=[group(f"a{j}{i}",D,u) for j,D in enumerate([2.,3.,4.,5.,6.])
            for i,u in enumerate([.08,.25])]
    held=[group(f"h{j}",D,.12+.02*j) for j,D in enumerate([2.6,3.6,4.6,5.6])]
    target=group("target",3.3,.17);target.pop("D")
    target.update(d_geometry=3.18,geometry_estimand="independent intrinsic proxy",geometry_source="fixture independent")
    contract={
        "axis_kind":"length_ratio","axis_unit":"dimensionless","coupling_unit":"arb",
        "coupling_source":"fixture raw instrument","measurement_representation":"raw_positive_coupling",
        "geometry_source":"fixture known external dimension","geometry_independent":True,
        "interaction":"fixture scalar ODE","split_provenance":"disjoint simulations",
        "bounds":{"c":[.1,2.],"dc":[1.,8.],"a":[0.,2.]},
        "max_condition":1e6,"max_holdout_group_log_mae":1e-6,
        "max_holdout_D_mae":1e-5,"min_holdout_inverse_coverage":1.,
    }
    return {"schema":"tlog-flow-calibration-v1","contract":contract,"train":train,"holdout":held,"targets":[target]},p

def main():
    t=load(CAND,"candidate33_contract");old=load(PARENT,"parent327_contract")
    tests={}
    manifest=t.v25_manifest()
    tests["seal_and_theory_registry"]=all(manifest[k] for k in ("sections_verified","theory_verified","registry_verified"))
    rng=np.random.default_rng(830702); x=np.arange(96.); y=12+.07*x+np.sin(x*.5)+rng.normal(0,.02,len(x))
    opts=dict(axis_kind="time",axis_unit="s",value_unit="V",order="ordered",
              min_support=8,expected_step=1,clock_provenance="software fixture")
    a={}
    for method in ("causal_prefix_affine","causal_rolling_affine"):
        kw=dict(opts,method=method,window=12 if method.endswith("rolling_affine") else None)
        full=t.detrend_series(y,x,**kw)
        a[method]=full
        fields=["trend","residual","trend_anchor","trend_offset_from_anchor","available_mask","row_status","fit_source_indices_half_open"]
        for cutoff in (1,8,9,32,47,80):
            r=t.detrend_series(y[:cutoff],x[:cutoff],**kw)
            tests[f"{method}_prefix_{cutoff}"]=all(r[k]==full[k][:cutoff] for k in fields)
        suffix=t.detrend_series(np.r_[y,np.inf,1,2],np.r_[x,96,96,99],**kw)
        tests[f"{method}_invalid_suffix_invariance"]=all(full[k]==suffix[k][:len(y)] for k in fields)
        changed=y.copy();changed[40]+=300
        other=t.detrend_series(changed,x,**kw)
        tests[f"{method}_current_target_not_in_fit"]=full["trend"][:41]==other["trend"][:41]
        seconds=t.detrend_series(y*1000,x*.001,**dict(kw,axis_unit="ks",value_unit="mV",expected_step=.001))
        mask=np.array(full["available_mask"])
        tests[f"{method}_unit_equivalence"]=np.allclose(np.array(seconds["residual"],float)[mask]/1000,
                                                         np.array(full["residual"],float)[mask],atol=1e-12)
        offset=t.detrend_series(y+1e12,[str(10**20+i) for i in range(len(x))],**kw)
        tests[f"{method}_large_offsets"]=np.allclose(np.array(offset["residual"],float)[mask],
                                                   np.array(full["residual"],float)[mask],atol=5e-4)
    b=a["causal_rolling_affine"]
    tests["all_prior_windows_capped"]=all(v is None or (v[1]==i and v[1]-v[0]<=12) for i,v in enumerate(b["fit_source_indices_half_open"]))
    step=np.r_[np.zeros(48),np.ones(48)*10]
    ss=t.detrend_series(step,x,**dict(opts,method="causal_rolling_affine",window=12))
    tests["real_persistent_step_erased_by_adaptation"]=ss["residual"][48]==10 and ss["residual"][-1]==0 and ss["raw"][-1]==10
    yy=y.copy(); yy[40]=np.nan
    gg=t.detrend_series(yy,x,**dict(opts,method="causal_rolling_affine",window=12,battery=True))
    tests["no_gap_compaction_or_selective_battery"]=gg["n_original"]==96 and gg["battery"]["status"]=="REFUSED_DISCONTIGUOUS_COMMON_SUPPORT" and not any(gg["available_mask"][40:49])
    zz=y.copy();zx=x.copy();zx[40]=zx[39]
    du=t.detrend_series(zz,zx,**dict(opts,method="causal_prefix_affine"))
    tests["duplicate_resets_prior_history"]=du["row_status"][40]=="REFUSED_INVALID_AXIS_STEP" and not any(du["available_mask"][40:49])
    retro=t.detrend_series(yy,x,**dict(opts,method="retrospective_affine"))
    tests["retrospective_gap_refused"]=not any(retro["available_mask"])
    for backend in ("native","f3"):
        r=t.detrend_series(y,x,**dict(opts,method="causal_rolling_affine",window=12,battery=True,backend=backend))
        battery=r["battery"];lo,hi=battery["common_source_slice"]
        tests[f"{backend}_common_29_source_rows"]=lo==8 and hi==96 and all(
            v["n_raw"]==88 and len(v["fields"])==29 for v in battery["representations"].values())
        tests[f"{backend}_raw_battery_exact_parent"]=battery["representations"]["raw"]==old.s57_qualified_battery(y[lo:hi],
            backend=backend, order="ordered_time",dt=1,clock_provenance="software fixture")
    c=t.detrend_series(np.ones(len(x)),x,**dict(opts,method="retrospective_affine",battery=True))
    tests["constant_zero_residual_not_fake_battery"]=c["residual"]==[0.]*len(x) and all(
        field["value"] is None for rep in c["battery"]["representations"].values() for field in rep["fields"].values())
    req={"schema":"tlog-detrend-v1","values":y.tolist(),"axis":x.tolist(),
         **opts,"method":"causal_rolling_affine","window":12,
         "null_series":[y[::-1].tolist(),yy.tolist()]}
    n=t.detrend_request(req)
    tests["null_same_and_mismatched_support"]=n["null_testing"]=="NOT_CALIBRATED_NO_P_VALUE" and n["null_replays"][0]["same_common_slot_mask"] and not n["null_replays"][1]["same_common_slot_mask"]
    for fixture in [y, rng.normal(size=128), np.sin(np.linspace(0,10,96))]:
        key=str(len(tests))
        tests["old_native_exact_"+key]=t.clean_json(t.estimator_battery(fixture))==old.clean_json(old.estimator_battery(fixture))
        tests["old_f3_exact_"+key]=t.clean_json(t.f3_compute_29_estimators(fixture))==old.clean_json(old.f3_compute_29_estimators(fixture))
    f,p=fixture_flow()
    fc=t.calibrate_scalar_flow(f)
    tests["flow_solve_ivp_independent_numeric"]=fc["status"]=="AVAILABLE_CONDITIONAL_PREDICTIVE_CALIBRATION" and max(abs(fc["fit"]["params"][k]-v) for k,v in zip(("c","dc","a"),p))<1e-5
    tests["flow_target_inverse_independent_geometry"]=abs(fc["targets"][0]["D_dyn"]-3.3)<1e-5 and fc["targets"][0]["d_geometry"]==3.18
    bad=dict(f,holdout=[dict(r,u=[float(v*(1+.12*i)) for i,v in enumerate(r["u"])]) for r in f["holdout"]])
    badres=t.calibrate_scalar_flow(bad)
    tests["flow_holdout_failure_does_not_refit"]=badres["fit"]==fc["fit"] and badres["status"]=="REFUSED_HOLDOUT" and badres["targets"][0]["D_dyn"] is None
    outside=dict(f,targets=[dict(f["targets"][0],b=[1.,2.,3.,5.,9.])])
    oo=t.calibrate_scalar_flow(outside)
    tests["flow_outside_scale_refused"]=oo["fit"]==fc["fit"] and oo["targets"][0]["D_dyn"] is None
    notenough=dict(f,train=f["train"][:4]+[dict(f["train"][0],group="new1",u=(np.array(f["train"][0]["u"])*1.01).tolist()),
                      dict(f["train"][2],group="new2",u=(np.array(f["train"][2]["u"])*1.01).tolist())])
    tests["flow_only_two_levels_refused"]=t.calibrate_scalar_flow(notenough)["status"]=="NON_IDENTIFIABLE_INSUFFICIENT_EXTERNAL_DIMENSION_LEVELS"
    for name,change in [
        ("invalid_coupling",dict(f,train=[dict(f["train"][0],u=[0.]*5)]+f["train"][1:])),
        ("residual_as_coupling",dict(f,contract=dict(f["contract"],measurement_representation="residual"))),
        ("missing_geometry",dict(f,contract={k:v for k,v in f["contract"].items() if k!="geometry_source"})),
        ("duplicate_group",dict(f,holdout=[f["train"][0]]+f["holdout"])),
    ]:
        try: t.calibrate_scalar_flow(change)
        except ValueError: tests["flow_refuses_"+name]=True
        else: tests["flow_refuses_"+name]=False
    with tempfile.TemporaryDirectory() as td:
        d=Path(td); source=d/CAND.name; source.write_bytes(CAND.read_bytes()); sh=digest(source)
        (d/"request.json").write_text(json.dumps({k:v for k,v in req.items() if k!="null_series"},allow_nan=False))
        (d/"calibration.json").write_text(json.dumps(f,allow_nan=False))
        (d/"series.csv").write_text("t,x\n"+"".join(f"{i},{v:.17g}\n" for i,v in enumerate(y)))
        (d/"duplicate.json").write_text('{"schema":"tlog-detrend-v1","schema":"tlog-detrend-v1"}')
        (d/"underflow.json").write_text('{"schema":"tlog-detrend-v1","values":[1e-999]}')
        (d/"overflow.json").write_text('{"schema":"tlog-detrend-v1","values":[1e999]}')
        env=dict(os.environ,OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1")
        def call(args):
            p=subprocess.run([sys.executable,str(source),*args],cwd=d,capture_output=True,text=True,env=env,timeout=180)
            return p
        def good(name,args):
            p=call(args)
            tests[name]=p.returncode==0
            if p.stdout:
                try: strict_json(p.stdout)
                except ValueError:tests[name]=False
            return p
        def fail(name,args):
            p=call(args);tests[name]=p.returncode==2 and not p.stdout and "Traceback" not in p.stderr
        intro=good("CLI_detrend_json",["--detrend","--input","request.json"])
        rr=strict_json(intro.stdout)
        tests["CLI_output_raw_same"]=rr["raw"]==y.tolist()
        good("CLI_flow_json",["--calibrate-flow","--input","calibration.json"])
        cc=["--detrend","--input","series.csv","--column","x","--axis-column","t",
            "--axis-kind","time","--axis-unit","s","--value-unit","V","--order","ordered",
            "--clock-provenance","fixture","--method","causal_rolling_affine","--window","12","--min-support","8","--expected-step","1"]
        good("CLI_detrend_csv",cc)
        good("CLI_exclusive_output",["--detrend","--input","request.json","--output","new.json"])
        frozen=digest(d/"new.json")
        fail("CLI_refuse_existing_output",["--detrend","--input","request.json","--output","new.json"])
        tests["CLI_existing_output_intact"]=digest(d/"new.json")==frozen
        inp=digest(d/"request.json")
        fail("CLI_refuse_input_alias",["--detrend","--input","request.json","--output","request.json"])
        os.link(d/"request.json",d/"hardlink.json")
        fail("CLI_refuse_hardlink_alias",["--detrend","--input","request.json","--output","hardlink.json"])
        (d/"sym.json").symlink_to(d/"request.json")
        fail("CLI_refuse_symlink_alias",["--detrend","--input","request.json","--output","sym.json"])
        fail("CLI_refuse_source_alias",["--detrend","--input","request.json","--output",source.name])
        tests["CLI_input_and_source_intact"]=digest(d/"request.json")==inp and digest(source)==sh
        fail("CLI_no_json_parameter_override",["--detrend","--input","request.json","--window","20"])
        for fixture in ("duplicate","underflow","overflow"):
            fail("CLI_strict_json_"+fixture,["--detrend","--input",fixture+".json"])
        fail("CLI_calibration_missing",["--calibrate-flow","--input","missing.json"])
        # Verify theory byte parity and legacy F1/F2 CLI parity except version/durations.
        parent=d/PARENT.name;parent.write_bytes(PARENT.read_bytes())
        for route in ("--theory","--theory-original"):
            pp=subprocess.run([sys.executable,str(parent),route],cwd=d,capture_output=True,env=env,timeout=180)
            qq=subprocess.run([sys.executable,str(source),route],cwd=d,capture_output=True,env=env,timeout=180)
            tests[f"CLI_{route}_same"]=pp.returncode==qq.returncode==0 and pp.stdout==qq.stdout
        np.save(d/"data.npy",y)
        for mode,extra in [("voie1",[]),("voie2",["--bootstrap","3","--iaaft","3","--no-stress"])]:
            cmd=["--mode",mode,*extra,"--input","data.npy","--axis-kind","index","--seed","7"]
            vals=[]
            for engine in (parent,source):
                process=subprocess.run([sys.executable,str(engine),*cmd],cwd=d,capture_output=True,text=True,env=env,timeout=180)
                assert process.returncode==0,process.stderr
                vals.append(strict_json(process.stdout))
            diff=[k for k in set(vals[0])|set(vals[1]) if vals[0].get(k)!=vals[1].get(k)]
            tests["CLI_parity_"+mode]=set(diff)<={"version","duree_s","elapsed_s"}
        process=subprocess.run([sys.executable,"-c",f'import runpy;runpy.run_path({str(source)!r},run_name="not_main")'],
                               cwd=d,capture_output=True,env=env,timeout=60)
        tests["silent_import"]=process.returncode==0 and not process.stdout and not process.stderr
    out={"candidate_sha256":digest(CAND),"passed":sum(bool(v) for v in tests.values()),
         "total":len(tests),"all_passed":all(tests.values()),"tests":{k:bool(v) for k,v in tests.items()},
         "scope":"software contracts only; no validation of physical model"}
    (ROOT/"focused_contracts.json").write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    print(out["passed"],"/",out["total"],"failures",[k for k,v in tests.items() if not v])
    assert out["all_passed"]

if __name__=="__main__":main()
