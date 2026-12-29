#!/usr/bin/env python3
"""Targeted independent S84-D CLI contracts. Synthetic fixtures; no physical inference."""
from __future__ import annotations
import argparse, ast, copy, hashlib, json, math, os, pathlib, subprocess, sys
from fractions import Fraction
EXPECTED = "84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3"
P=pathlib.Path
def sha(p): return hashlib.sha256(P(p).read_bytes()).hexdigest()
def dump(p,obj): P(p).write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n")
def strict(s):
    def no_constant(token): raise ValueError(token)
    return json.loads(s,parse_constant=no_constant)
def run(monolith, output_dir):
    monolith=P(monolith).resolve(); out=P(output_dir).resolve(); out.mkdir()
    if sha(monolith)!=EXPECTED: raise ValueError("Unexpected frozen candidate")
    env=dict(os.environ, OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",NUMEXPR_NUM_THREADS="1",PYTHONHASHSEED="0",PYTHONDONTWRITEBYTECODE="1")
    checks={}; results={}; calls=0
    def test(name, cond):
        if name in checks: raise RuntimeError("duplicate test")
        checks[name] = bool(cond)
    def request(name, route, value=None, raw=None, switches=(), expect_error=False, output=None, suffix=".json"):
        nonlocal calls
        p=out/(name+suffix)
        if raw is None: dump(p,value)
        else: p.write_text(raw)
        before=sha(p)
        args=[sys.executable,str(monolith),route,"--input",str(p),*switches]
        if output is not None: args+=["--output",str(output(p) if callable(output) else output)]
        q=subprocess.run(args,env=env,capture_output=True,text=True,timeout=90); calls+=1
        test(name+"_input_immutable",sha(p)==before)
        if expect_error:
            test(name+"_refused", q.returncode!=0 and not q.stdout.strip() and "error:" in q.stderr)
            results[name]={"expected_refusal":True,"returncode":q.returncode,"refused":q.returncode!=0}
            return None
        if q.returncode!=0: raise RuntimeError(name+": "+q.stderr)
        payload=q.stdout if output is None else P(output(p) if callable(output) else output).read_text()
        obj=strict(payload)
        test(name+"_strict_json", isinstance(obj,dict))
        test(name+"_physical_not_certified",obj.get("physical_qualification")=="NOT_ESTABLISHED")
        test(name+"_file_hash", obj.get("raw_file_sha256")==before)
        results[name]={"status":obj.get("status")}
        return obj
    def req(x,t,**kw):
        a=dict(schema="tlog-detrend-v1",values=list(x),axis=list(t),method="causal_rolling_affine",axis_kind="index",axis_unit="sample",value_unit="V",order="ordered",min_support=3,window=6,expected_step=1)
        a.update(kw);return a
    def exact_prediction(t,x,i,start):
        X=list(map(Fraction,t[start:i])); Y=list(map(Fraction,x[start:i])); n=len(X)
        xm=sum(X)/n; ym=sum(Y)/n
        s=sum((u-xm)*(v-ym) for u,v in zip(X,Y))/sum((u-xm)**2 for u in X)
        return ym+s*(Fraction(t[i])-xm)
    # Differing slope, large signed source epoch, decimal axis and true gaps.
    x=[(i%5)**2-2*i+(4 if i>=13 else 0) for i in range(25)]
    epoch=10**19; t=[str(epoch+i) for i in range(len(x))]
    base=req(x,t)
    a=request("regular_exact","--detrend",base)
    test("exact_decimal_axis",a["axis"]["coordinates_relative_to_exact_origin"]==list(range(len(x))))
    test("strict_past_bounds_all",a["fit_source_indices_half_open"]==[None]*3+[[max(0,i-6),i] for i in range(3,len(x))])
    for i in range(3,len(x)):
        z=exact_prediction(list(range(len(x))),x,i,max(0,i-6))
        test("rational_ols_"+str(i),abs(a["trend"][i]-float(z))<1e-11 and abs(a["residual"][i]-float(Fraction(x[i])-z))<1e-11)
    # Append a suffix with a very different signal; causal old rows identical.
    b=request("suffix","--detrend",req(x+[1000000,-1000000,None],t+[str(epoch+25+j) for j in range(3)]))
    keys=("trend","residual","available_mask","fit_source_indices_half_open","row_status","trend_anchor","trend_offset_from_anchor")
    test("past_prefix_exact",all(a[k]==b[k][:len(x)] for k in keys))
    # Changing current sample must affect residual but not trend.
    xx=x.copy();xx[13]+=371
    c=request("current_mutation","--detrend",req(xx,t))
    test("current_excluded_from_fit",a["trend"][13]==c["trend"][13] and abs(c["residual"][13]-a["residual"][13]-371)<1e-11)
    # Gaps and duplicate/reversal axes: never reuse prior contiguous run.
    xx=x.copy();xx[8]=None;tt=list(range(len(xx)));tt[15:]=[v+2 for v in tt[15:]]
    g=request("gaps","--detrend",req(xx,tt,battery=True))
    for i,bnd in enumerate(g["fit_source_indices_half_open"]):
        if bnd:
            st,stop=bnd
            test("gap_support_"+str(i),stop==i and all(y is not None for y in xx[st:i]) and all(tt[j]-tt[j-1]==1 for j in range(st+1,i+1)))
    test("gap_reset_missing",g["fit_source_indices_half_open"][8:12]==[None]*4)
    test("gap_reset_clock",g["fit_source_indices_half_open"][15:18]==[None]*3)
    test("battery_disconnected_refusal",g["battery"]["status"]=="REFUSED_DISCONTIGUOUS_COMMON_SUPPORT")
    tt=list(range(25));tt[6]=tt[5]
    dup=request("duplicate_axis","--detrend",req(x,tt))
    test("duplicate_refused_and_reset",dup["fit_source_indices_half_open"][6:10]==[None]*4)
    # Retrospective suffix sensitivity is declared rather than hidden.
    rr=req(x,t,method="retrospective_affine");rr.pop("window")
    r0=request("retro","--detrend",rr)
    rr2=copy.deepcopy(rr);rr2["axis"]+=[str(epoch+25)];rr2["values"]+=[1000000]
    r1=request("retro_suffix","--detrend",rr2)
    test("retro_not_predictive",r0["fit_support_policy"]=="RETROSPECTIVE_FULL_SUPPORT_NEVER_PROSPECTIVE" and r0["prediction_validated"] is False and r0["trend"]!=r1["trend"][:len(x)])
    rr["values"][8]=None;rg=request("retro_gap","--detrend",rr)
    test("retro_gap_refusal",rg["n_available"]==0)
    # Equal output slots do not guarantee equal fitting history; contract only promises external support.
    obs=[0.,.2,.4,3.,4.,8.,9.,10.,11.]
    nul=[None]+obs[1:]
    nr=request("null_same_mask","--detrend",req(obs,list(range(len(obs))),resolution=1.,window=8,null_series=[nul]))
    nulentry=nr["null_replays"][0];nm=nulentry["result"]
    test("same_mask_not_same_history_witness",nulentry["same_common_slot_mask"] and nr["available_mask"]==nm["available_mask"] and nr["fit_source_indices_half_open"]!=nm["fit_source_indices_half_open"])
    test("explicit_external_only_no_pvalue",nulentry["comparison_qualification"]=="SAME_TRANSFORM_AND_NONEMPTY_EXTERNAL_SUPPORT_ONLY" and nr["null_testing"]=="NOT_CALIBRATED_NO_P_VALUE")
    results["same_external_fit_history"]={"observed_fit":nr["fit_source_indices_half_open"],"null_fit":nm["fit_source_indices_half_open"],"mask":nr["available_mask"],"qualification":nulentry["comparison_qualification"]}
    # Contract refusal and output protection through CLI.
    request("time_no_clock","--detrend",req(x,t,axis_kind="time"),expect_error=True)
    request("unordered_axis","--detrend",req(x,t,order="unordered"),expect_error=True)
    request("unknown_field","--detrend",req(x,t,unknown=1),expect_error=True)
    request("json_override","--detrend",base,switches=("--window","4"),expect_error=True)
    request("duplicate_key","--detrend",raw='{"schema":"tlog-detrend-v1","schema":"bad"}',expect_error=True)
    request("nan_rejected","--detrend",raw='{"payload":NaN}',expect_error=True)
    request("lossy_integer","--detrend",req([2**53+1]+x[1:], t),expect_error=True)
    request("same_input_output","--detrend",base,output=lambda p:p,expect_error=True)
    existing=out/"sentinel.json";existing.write_text("DO NOT OVERWRITE")
    request("existing_output","--detrend",base,output=existing,expect_error=True)
    test("existing_output_preserved",existing.read_text()=="DO NOT OVERWRITE")
    alias=out/"alias.json";alias.symlink_to(existing)
    request("aliased_output","--detrend",base,output=alias,expect_error=True)
    test("alias_target_preserved",existing.read_text()=="DO NOT OVERWRITE")
    goodout=out/"fresh_output_result.json"
    write=request("fresh_output","--detrend",base,output=goodout)
    test("fresh_output_exact_as_stdout",write==a)
    # Independent declared scalar law, with noninteger dc unrelated to 4.
    p=(.69,3.55,.28); grid=[1.,1.3,1.7,2.5,4.2,5.]
    def flow(g,D,u0,scales=grid):
        k=p[0]*(p[1]-D)
        u=[]
        for b in scales:
            l=math.log(b); phi=l if k==0 else (1-math.exp(-k*l))/k
            u.append(1/(math.exp(-k*l)/u0+p[2]*phi))
        return {"group":g,"D":D,"b":list(scales),"u":u}
    contract=dict(axis_kind="length_ratio",axis_unit="dimensionless",coupling_unit="declared U",coupling_source="synthetic coupling instrument",measurement_representation="raw_positive_coupling",geometry_source="synthetic separately declared D",geometry_independent=True,interaction="stipulated scalar law",split_provenance="distinct synthetic trajectories",bounds={"c":[.1,2.],"dc":[1.,8.],"a":[0.,2.]},max_condition=1e6,max_holdout_group_log_mae=1e-6,max_holdout_D_mae=1e-5,min_holdout_inverse_coverage=1.)
    held=[flow("H"+str(j),D,u) for j,(D,u) in enumerate([(2.3,.13),(3.7,.18),(4.7,.21)])]
    target=flow("TARGET",3.2,.17);target.pop("D");target.update(d_geometry=3.8,geometry_estimand="separately stipulated proxy",geometry_source="independent fixture")
    q=dict(schema="tlog-flow-calibration-v1",contract=contract,train=[flow(f"T{i}-{j}",D,u) for i,D in enumerate((2.,3.,4.,5.)) for j,u in enumerate((.1,.25))],holdout=held,targets=[target])
    f=request("flow_known","--calibrate-flow",q)
    test("flow_fit_known_parameters",f["status"]=="AVAILABLE_CONDITIONAL_PREDICTIVE_CALIBRATION" and max(abs(f["fit"]["params"][k]-v)for k,v in zip(("c","dc","a"),p))<1e-6)
    test("target_D_separate",abs(f["targets"][0]["D_dyn"]-3.2)<1e-5 and f["targets"][0]["d_geometry"]==3.8 and f["physical_dimension_certified"] is False)
    test("reference4_unchanged",f["formula_original"]=="T_log=(d-4)*ln(n); unchanged")
    q2=copy.deepcopy(q);q2["targets"][0]["d_geometry"]=9.1
    f2=request("flow_target_geometry_mutation","--calibrate-flow",q2)
    test("geometry_not_used_in_inverse",f2["fit"]==f["fit"] and f2["targets"][0]["D_dyn"]==f["targets"][0]["D_dyn"])
    q3=copy.deepcopy(q)
    for row in q3["holdout"]:row["u"]=[v*(1+.2*j) for j,v in enumerate(row["u"])]
    h=request("flow_held_mutation","--calibrate-flow",q3)
    test("fit_immutable_held",h["fit"]==f["fit"] and h["status"]=="REFUSED_HOLDOUT" and h["targets"][0]["D_dyn"] is None)
    # Competing true curve outside support: refuse.
    q4=copy.deepcopy(q);q4["targets"][0]["u"]=[v*5 for v in q4["targets"][0]["u"]]
    fs=request("flow_out_of_support","--calibrate-flow",q4)
    test("outside_u0_refused",fs["targets"][0]["D_dyn"] is None and fs["targets"][0]["support_status"]=="REFUSED_OUTSIDE_TRAIN_INITIAL_COUPLING")
    q6=copy.deepcopy(q);q6["train"]=[r for r in q6["train"] if r["D"] in [2.,3.]]
    fm=request("flow_missing_levels","--calibrate-flow",q6)
    test("insufficient_external_levels_refused",fm["fit"] is None and fm["status"]=="NON_IDENTIFIABLE_INSUFFICIENT_EXTERNAL_GROUPS")
    for name,mut in [
      ("flow_residual",lambda z:z["contract"].update(measurement_representation="residual")),
      ("flow_no_independent",lambda z:z["contract"].update(geometry_independent=False)),
      ("flow_duplicate_curve",lambda z:z["holdout"].append(dict(z["train"][0],group="different id"))),
      ("flow_duplicate_identity",lambda z:z["holdout"][0].update(group=z["train"][0]["group"])),
      ("flow_unsorted",lambda z:z["holdout"][0].update(b=[1.,1.7,1.3,2.5,4.2,5.])),
      ("flow_relabel_axis",lambda z:z["contract"].update(axis_kind="time")),
    ]:
        z=copy.deepcopy(q);mut(z);request(name,"--calibrate-flow",z,expect_error=True)
    # Static source structure: sections, route table, no duplicate top-level names.
    tree=ast.parse(monolith.read_text())
    names=[n.name for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))]
    test("unique_top_definitions",len(names)==len(set(names)))
    tables={n.target.id for n in tree.body if isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name)}
    test("explicit_static_routes",{"V30_ROUTES","V30_EXTENSION_SELFTESTS"}<=tables)
    test("frozen_integrity",sha(monolith)==EXPECTED)
    report=dict(scope="software-only synthetic contracts, no physical certification",tested_candidate_sha256=EXPECTED,cli_calls=calls,checks=checks,all_passed=all(checks.values()),passed=sum(checks.values()),total=len(checks),results=results,flow_known_fit=f["fit"],flow_known_target=f["targets"][0])
    dump(out/"audit.json",report)
    print(json.dumps({"passed":report["passed"],"total":report["total"],"failed":[k for k,v in checks.items() if not v],"calls":calls}))
    if not report["all_passed"]:raise SystemExit(1)
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--monolith",required=True);a.add_argument("--out",required=True);args=a.parse_args();run(args.monolith,args.out)
