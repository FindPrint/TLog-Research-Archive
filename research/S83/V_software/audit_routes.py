#!/usr/bin/env python3
"""S83 independent API, causality and metrology tests on deterministic new fixtures."""
from __future__ import annotations
import argparse,copy,hashlib,importlib.util,json,math,os,pathlib,re,shutil,subprocess,sys,tempfile
import numpy as np
from audit_common import strict_json,digest


def make_detrend():
    n=45
    axis=(np.arange(n)*0.25).tolist()
    values=(7+1.3*np.asarray(axis)+np.sin(np.arange(n)*0.37)).tolist()
    return {"schema":"tlog-detrend-v1","values":values,"axis":axis,
            "method":"causal_rolling_affine","axis_kind":"time","axis_unit":"s",
            "value_unit":"m","order":"ordered","min_support":5,"window":9,
            "expected_step":0.25,"gap_limit":0.3,"clock_provenance":"synthetic exact 4 Hz tick",
            "battery":False,"backend":"native"}


def u_closed(b,u0,D,c=.7,dc=3.4,a=.35):
    rate=c*(dc-D); ell=math.log(b)
    e=math.exp(-rate*ell)
    h=-math.expm1(-rate*ell)/rate if rate else ell
    return 1/(e/u0+a*h)


def make_calibrate():
    contract={"axis_kind":"length_ratio","axis_unit":"dimensionless",
              "coupling_unit":"dimensionless","coupling_source":"synthetic independently generated positive coupling",
              "measurement_representation":"raw_positive_coupling",
              "geometry_source":"synthetic declared geometry dimension",
              "geometry_independent":True,"interaction":"synthetic scalar quartic flow",
              "split_provenance":"independent deterministic groups with different scales",
              "bounds":{"c":[0.1,2.0],"dc":[1.0,6.0],"a":[0.01,1.5]},
              "max_condition":1e6,"max_holdout_group_log_mae":.015,"max_holdout_D_mae":.08,
              "min_holdout_inverse_coverage":.8}
    def groups(prefix,dims,us,bs):
        return [{"group":f"{prefix}{i:02}_{j:02}","D":d,"b":list(bs),"u":[u_closed(b,u,d) for b in bs]}
            for i,d in enumerate(dims) for j,u in enumerate(us)]
    # .57 avoids a fixed point u0=c*(dc-D)/a at D=3.1, unlike initial .60.
    return {"schema":"tlog-flow-calibration-v1","contract":contract,
            "train":groups("t",[2.1,3.1,4.0,5.1],[.08,.28,.57],[1.,1.5,2.5,5.,9.]),
            "holdout":groups("h",[2.55,3.4,4.55],[.15,.4],[1.,1.25,1.9,3.7,7.]),
            "targets":[{"group":"z1","b":[1.,1.4,2.3,5.4],"u":[u_closed(b,.32,3.7) for b in [1.,1.4,2.3,5.4]],"d_geometry":3.71,"geometry_estimand":"declared synthetic cloud intrinsic dimension","geometry_source":"independent synthetic reference"}]}


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--candidate',required=True,type=pathlib.Path)
    ap.add_argument('--output',required=True,type=pathlib.Path)
    a=ap.parse_args()
    candidate=a.candidate.resolve()
    report={"candidate_sha256":digest(candidate),"checks":{},"details":{}}
    checks=report["checks"]; details=report["details"]
    def ok(k,b): checks[k]=bool(b)
    with tempfile.TemporaryDirectory(prefix="s83_routes_") as temp:
        t=pathlib.Path(temp)
        c=t/candidate.name; shutil.copyfile(candidate,c)
        env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1","PYTHONNOUSERSITE":"1","OMP_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1"}
        cmdno=0
        def run(route,req=None,extra=(),source=None):
            nonlocal cmdno
            cmdno+=1
            if source is None:
                source=t/f"data_{cmdno}.json"; source.write_text(json.dumps(req,allow_nan=False))
            r=subprocess.run([sys.executable,str(c),route,"--input",str(source),*map(str,extra)],cwd=t,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env,timeout=120)
            try: v=strict_json(r.stdout) if r.stdout.strip() else None
            except Exception as e: v=None; details[f"parse_error_{cmdno}"]=str(e)
            return r,v
        def record(prefix,res):
            r,v=res
            details[prefix]={"rc":r.returncode,"stderr":r.stderr[-1200:],"json":v}
            return r,v
        def refuse(prefix,res):
            r,v=record(prefix,res)
            # Explanatory qualified states are acceptable as valid JSON.
            if r.returncode:
                valid="Traceback" not in r.stderr and (r.stderr.strip() or v is not None)
            else:
                valid=explicit_refusal(v)
            ok(prefix,valid)
        q=make_detrend()
        # actual schema normalization is implemented after reviewing the output
        for meth in ["retrospective_affine","causal_prefix_affine","causal_rolling_affine"]:
            z=copy.deepcopy(q);z["method"]=meth
            if meth!="causal_rolling_affine": z.pop("window")
            r,v=record("detrend_"+meth,run("--detrend",z))
            ok("detrend_json_"+meth,r.returncode==0 and isinstance(v,dict))
        # Independent centered least-squares on declared source bounds.
        for meth in ["retrospective_affine","causal_prefix_affine","causal_rolling_affine"]:
            v=details["detrend_"+meth]["json"]
            if not isinstance(v,dict): continue
            x=np.asarray(q["axis"]); y=np.asarray(q["values"]); n=len(x)
            expected=[]
            reconstruction=[]
            past_only=True
            for i,(mask,bounds) in enumerate(zip(v["available_mask"],v["fit_source_indices_half_open"])):
                if not mask: expected.append(None); continue
                lo,hi=bounds
                if meth == "retrospective_affine": past_only &= (lo==0 and hi==n)
                else:
                    past_only &= (hi==i and lo==(max(0,i-9) if meth=="causal_rolling_affine" else 0))
                xx=x[lo:hi]; yy=y[lo:hi]
                xxm=xx.mean(); yym=yy.mean()
                slope=np.dot(xx-xxm,yy-yym)/np.dot(xx-xxm,xx-xxm)
                pred=yym+slope*(x[i]-xxm)
                expected.append(float(pred))
                reconstruction.append(abs((y[i]-v["trend_anchor"][i])-(v["trend_offset_from_anchor"][i]+v["residual"][i])))
            ok("detrend_bounds_"+meth,past_only and v["n_available"]==(n if meth=="retrospective_affine" else n-q["min_support"]))
            err=max([abs(a-b) for a,b in zip(v["trend"],expected) if b is not None],default=float("inf"))
            ok("detrend_independent_fit_"+meth,err<2e-12)
            ok("detrend_anchored_reconstruction_"+meth,max(reconstruction,default=float("inf"))<1e-12)
            ok("detrend_no_claim_"+meth,v["physical_qualification"]=="NOT_ESTABLISHED" and v["causal_inference"]=="NOT_ESTABLISHED" and v["prediction_validated"] is False)
            if meth == "retrospective_affine":
                ok("detrend_retrospective_label",v["fit_support_policy"]=="RETROSPECTIVE_FULL_SUPPORT_NEVER_PROSPECTIVE")
            else:
                # Same values through cut, extremely different future values and positions.
                cut=18
                short=copy.deepcopy(q);short["method"]=meth
                if meth!="causal_rolling_affine":short.pop("window")
                appended=copy.deepcopy(short)
                short["values"]=short["values"][:cut];short["axis"]=short["axis"][:cut]
                appended["values"][cut:]=[1e12+i for i in range(n-cut)]
                appended["axis"][cut:]=[1e8+i*.25 for i in range(n-cut)]
                ra,va=run("--detrend",short);rb,vb=run("--detrend",appended)
                fields=["raw","trend","trend_anchor","trend_offset_from_anchor","residual","available_mask","fit_source_indices_half_open","row_status"]
                ok("detrend_prefix_exact_"+meth,ra.returncode==rb.returncode==0 and all(va[k]==vb[k][:cut] for k in fields))
                shifted=copy.deepcopy(appended);shifted["values"][cut]=None
                rc,vc=run("--detrend",shifted)
                ok("detrend_prefix_missing_suffix_"+meth,rc.returncode==0 and all(va[k]==vc[k][:cut] for k in fields))
        affine=copy.deepcopy(q);affine["values"]=[9+2*x for x in q["axis"]]
        ra,va=run("--detrend",affine)
        ok("detrend_affine_exact_residual",ra.returncode==0 and max(abs(x) for x in va["residual"] if x is not None)<1e-12)
        # Exact integer/string coordinates >2**53 must not collapse due float conversion.
        largeaxis=copy.deepcopy(affine);largeaxis["axis"]=[2**53+i for i in range(len(q["axis"]))];largeaxis["expected_step"]=1;largeaxis["gap_limit"]=1.1
        ra,va=run("--detrend",largeaxis)
        ok("detrend_exact_integer_axis",ra.returncode==0 and va["axis"]["coordinates_relative_to_exact_origin"]==list(range(len(q["axis"]))))
        # Null same policy and same external mask, one missing-null control.
        zn=copy.deepcopy(q);nn=[math.cos(i*.21) for i in range(len(q["values"]))];badnull=nn.copy();badnull[11]=None;zn["null_series"]=[nn,badnull]
        rn,vn=run("--detrend",zn)
        if rn.returncode==0:
            reports=vn["null_replays"]
            ok("detrend_null_policy",len(reports)==2 and all(x["same_transform_policy"] for x in reports) and reports[0]["same_common_slot_mask"] and not reports[1]["same_common_slot_mask"] and vn["null_testing"]=="NOT_CALIBRATED_NO_P_VALUE")
        else:ok("detrend_null_policy",False)
        zb=copy.deepcopy(q);zb["battery"]=True
        rb,vb=run("--detrend",zb)
        b=vb.get("battery") if isinstance(vb,dict) else None
        ok("detrend_battery_same_external_slice",rb.returncode==0 and isinstance(b,dict) and b.get("common_source_slice")==[q["min_support"],len(q["values"])] and b.get("common_count")==len(q["values"])-q["min_support"] and len(b.get("representations",{}))==3)
        zcsv=copy.deepcopy(q);csv=t/"good.csv"; csv.write_text("t,x\n"+"".join(f"{ax:.17g},{x:.17g}\n" for ax,x in zip(zcsv["axis"],zcsv["values"])))
        args=["--column","x","--axis-column","t","--axis-kind","time","--axis-unit","s","--value-unit","m","--order","ordered","--method",q["method"],"--min-support",q["min_support"],"--window",q["window"],"--expected-step",q["expected_step"],"--gap-limit",q["gap_limit"],"--clock-provenance",q["clock_provenance"]]
        rc,vc=run("--detrend",source=csv,extra=args)
        rj,vj=run("--detrend",q)
        ok("detrend_csv_json_parity",rc.returncode==0 and rj.returncode==0 and all(vc[k]==vj[k] for k in ["raw","trend","residual","fit_source_indices_half_open","available_mask"]))
        qcal=make_calibrate()
        r,v=record("calibrate_positive",run("--calibrate-flow",qcal))
        ok("calibrate_json",r.returncode==0 and isinstance(v,dict))
        if isinstance(v,dict):
            ok("calibrate_positive_status",v["status"]=="AVAILABLE_CONDITIONAL_PREDICTIVE_CALIBRATION")
            fit=v.get("fit") or {}; params=fit.get("params") or {}
            ok("calibrate_independent_coefficients",len(params)==3 and max(abs(params[k]-truth) for k,truth in {"c":.7,"dc":3.4,"a":.35}.items())<1e-6)
            h=v["holdout"];tar=v["targets"][0]
            ok("calibrate_held_forward_inverse",h["max_group_log_mae"]<1e-7 and h["inverse_coverage"]==1 and h["inverse_D_mae"]<1e-5)
            ok("calibrate_target_dimension_separate",tar["D_dyn"] is not None and abs(tar["D_dyn"]-3.7)<1e-5 and tar["d_geometry"]==3.71 and tar["D_declared"] is None)
            ok("calibrate_no_physical_claim",v["physical_qualification"]=="NOT_ESTABLISHED" and v["universal_physical_law_established"] is False and v["physical_dimension_certified"] is False and "unchanged" in v["formula_original"])
            bad=copy.deepcopy(qcal)
            bad["holdout"][0]["u"]=[y*(1+.25*j) for j,y in enumerate(bad["holdout"][0]["u"])]
            rr,ww=record("calibrate_bad_holdout",run("--calibrate-flow",bad))
            ok("calibrate_bad_holdout_no_refit",rr.returncode==0 and ww["status"]=="REFUSED_HOLDOUT" and ww["fit"]==fit and ww["targets"][0]["D_dyn"] is None)
            tg=copy.deepcopy(qcal);tg["targets"][0]["d_geometry"]=17.1
            rr,ww=record("calibrate_changed_target_geometry",run("--calibrate-flow",tg))
            ok("calibrate_geometry_not_used_to_fit_or_invert",rr.returncode==0 and ww["fit"]==fit and ww["holdout"]==h and ww["targets"][0]["D_dyn"]==tar["D_dyn"] and ww["targets"][0]["d_geometry"]==17.1)
            ex=copy.deepcopy(qcal)
            target=ex["targets"][0];target["b"][-1]=12.;target["u"][-1]=u_closed(12.,.32,3.7)
            rr,ww=record("calibrate_extrapolated_target",run("--calibrate-flow",ex))
            ok("calibrate_extrapolation_refused",rr.returncode==0 and ww["fit"]==fit and ww["targets"][0]["D_dyn"] is None and "OUTSIDE" in ww["targets"][0]["support_status"])
            # Equivariance under dimensionless rescaling of coupling; adjust units and a bounds.
            sc=copy.deepcopy(qcal)
            sc["contract"]["coupling_unit"]="synthetic doubled numerical coupling unit"
            sc["contract"]["bounds"]["a"]=[x/2 for x in sc["contract"]["bounds"]["a"]]
            for split in ("train","holdout","targets"):
                for row in sc[split]: row["u"]=[x*2 for x in row["u"]]
            rr,ww=record("calibrate_coupling_rescale",run("--calibrate-flow",sc))
            ok("calibrate_equivariance",rr.returncode==0 and ww["status"]=="AVAILABLE_CONDITIONAL_PREDICTIVE_CALIBRATION" and abs(ww["fit"]["params"]["dc"]-params["dc"])<1e-6 and abs(ww["fit"]["params"]["c"]-params["c"])<1e-6 and abs(ww["fit"]["params"]["a"]*2-params["a"])<1e-6 and abs(ww["targets"][0]["D_dyn"]-tar["D_dyn"])<1e-5)
            # Caller declaration is not proof of independence. Same file/source
            # might contain two distinct measurements; record behavior without
            # imposing automatic equivalence or automatic physical validity.
            same=copy.deepcopy(qcal);same["contract"]["geometry_source"]=same["contract"]["coupling_source"]
            rr,ww=record("calibrate_same_text_source",run("--calibrate-flow",same))
            ok("calibrate_same_text_source_no_physical_certification",(rr.returncode!=0 and "Traceback" not in rr.stderr) or (isinstance(ww,dict) and not ww.get("physical_dimension_certified",True) and ww.get("independence")=="DECLARED_ONLY_NOT_VERIFIED"))

        # Adversaries independent of the exact details of result formats.
        for name,fn in [
           ("duplicate_axis",lambda q:q["axis"].__setitem__(13,q["axis"][12])),
           ("decreasing_axis",lambda q:q["axis"].__setitem__(13,q["axis"][12]-.01)),
           ("axis_gap",lambda q:q["axis"].__setitem__(slice(15,None),[v+100 for v in q["axis"][15:]])),
           ("measure_gap",lambda q:q["values"].__setitem__(11,None)),
           ("unknown_method",lambda q:q.__setitem__("method","future_smooth")),
           ("missing_unit",lambda q:q.pop("axis_unit")),
           ("lossy_integer_raw",lambda q:q["values"].__setitem__(11,2**53+1)),
           ("unknown_field",lambda q:q.__setitem__("guess_parameter",17)),
           ("invalid_null_length",lambda q:q.__setitem__("null_series",[[1.,2.]])),
        ]:
            z=copy.deepcopy(q);fn(z)
            if name in {"duplicate_axis","decreasing_axis","axis_gap","measure_gap"}:
                r,v=record("detrend_"+name,run("--detrend",z))
                if r.returncode:
                    outcome="Traceback" not in r.stderr
                elif isinstance(v,dict):
                    idx=13 if name in {"duplicate_axis","decreasing_axis"} else 15 if name=="axis_gap" else 11
                    outcome=(len(v["raw"])==len(q["values"]) and v["trend"][idx] is None and
                             not v["available_mask"][idx] and v["n_original"]==len(q["values"]) and
                             all(v["fit_source_indices_half_open"][i] is None or v["fit_source_indices_half_open"][i][0]>=idx for i in range(idx,len(q["values"]))))
                else: outcome=False
                ok("detrend_"+name,outcome)
            else: refuse("detrend_"+name,run("--detrend",z))
        for name,fn in [
           ("single_D",lambda z:[x.__setitem__("D",3.4) for x in z["train"]]),
           ("overlap_group",lambda z:z["holdout"][0].__setitem__("group",z["train"][0]["group"])),
           ("nonpositive_u",lambda z:z["train"][0]["u"].__setitem__(2,0)),
           ("missing_u",lambda z:z["train"][0]["u"].__setitem__(2,None)),
           ("duplicate_scale",lambda z:z["train"][0]["b"].__setitem__(2,z["train"][0]["b"][1])),
           ("decreasing_scale",lambda z:z["train"][0]["b"].__setitem__(2,1.01)),
           ("geometry_not_independent",lambda z:z["contract"].__setitem__("geometry_independent",False)),
           ("smoothed_coupling",lambda z:z["contract"].__setitem__("measurement_representation","smoothed_positive")),
           ("no_axis_unit",lambda z:z["contract"].pop("axis_unit")),
           ("no_interaction",lambda z:z["contract"].pop("interaction")),
           ("unknown_field",lambda z:z["contract"].__setitem__("guess_parameter",17)),
        ]:
            z=copy.deepcopy(qcal);fn(z)
            refuse("calibrate_"+name,run("--calibrate-flow",z))
        # Alias and strict parsers both new routes.
        for route,req in [("--detrend",q),("--calibrate-flow",qcal)]:
            name=route[2:]
            src=t/(name+"_src.json");src.write_text(json.dumps(req)); s=digest(src); ch=digest(c)
            hard=t/(name+"_hard.json");os.link(src,hard)
            sy=t/(name+"_symlink.json");sy.symlink_to(src)
            for key,out in [("same",src),("hard",hard),("symlink",sy),("source",c)]:
                r,v=run(route,source=src,extra=["--output",out])
                ok(name+"_alias_"+key,r.returncode!=0 and "Traceback" not in r.stderr and s==digest(src) and ch==digest(c))
            # Existing output refuses overwrite; new output is complete JSON.
            out=t/(name+"_output.json"); out.write_text("prior data")
            r,v=run(route,source=src,extra=["--output",out])
            ok(name+"_existing_output_untouched",r.returncode!=0 and out.read_text()=="prior data" and "Traceback" not in r.stderr)
            fresh=t/(name+"_fresh.json")
            r,v=run(route,source=src,extra=["--output",fresh])
            ok(name+"_atomic_new_output",r.returncode==0 and fresh.is_file() and isinstance(strict_json(fresh.read_text()),dict) and r.stdout=="")
            rawreq=json.dumps(req)
            if route=="--detrend":
                rawunder=rawreq.replace('"values": [7.0', '"values": [1e-400', 1)
                rawover=rawreq.replace('"values": [7.0', '"values": [1e999', 1)
            else:
                rawunder=rawreq.replace('"u": [0.08', '"u": [1e-400', 1)
                rawover=rawreq.replace('"u": [0.08', '"u": [1e999', 1)
            for suffix,rawnum in [("numeric_underflow_valid_schema",rawunder),("numeric_overflow_valid_schema",rawover)]:
                sf=t/(name+"_"+suffix+".json");sf.write_text(rawnum)
                r,v=run(route,source=sf)
                ok(name+"_"+suffix,rawnum!=rawreq and r.returncode!=0 and "Traceback" not in r.stderr)
            for key,raw in [("duplicates",'{"schema":"x","schema":"y"}'),("NaN",'{"values":[NaN]}'),("truncated",'{"schema":'),("underflow",'{"values":[1e-400]}'),("overflow",'{"values":[1e999]}')]:
                sf=t/(name+"_"+key+".json");sf.write_text(raw)
                r,v=run(route,source=sf);ok(name+"_strict_"+key,r.returncode!=0 and "Traceback" not in r.stderr)
        # Unsupported or malformed CSV input for detrend, explicit route parameters.
        for key,raw in [("bad","t,x\n0,abc\n1,2\n"),("gap","t,x\n0,1\n1,\n2,3\n")]:
            sf=t/(key+'.csv');sf.write_text(raw)
            r,v=run("--detrend",source=sf, extra=["--column","x","--axis-column","t","--axis-kind","time","--axis-unit","s","--value-unit","m","--order","ordered","--method","retrospective_affine","--min-support","3","--expected-step","1","--clock-provenance","synthetic tick"])
            if r.returncode: ok("csv_invalid_"+key,"Traceback" not in r.stderr)
            else: ok("csv_invalid_"+key,explicit_refusal(v))
            details["csv_invalid_"+key]={"rc":r.returncode,"stderr":r.stderr[-800:],"json":v}
    report["passed"]=sum(checks.values());report["total"]=len(checks);report["all_passed"]=all(checks.values())
    a.output.write_text(json.dumps(report,indent=2,ensure_ascii=False,sort_keys=True)+"\n")
    print(json.dumps({k:report[k] for k in ["passed","total","all_passed"]}))
    return int(not report["all_passed"])


def explicit_refusal(v):
    if not isinstance(v,dict): return False
    s=str(v.get("status","")).upper()
    return any(x in s for x in ("REFUS","NON_ESTIM","INVALID","UNAVAILABLE","NON_IDENTIF","REJECT","FAILED","INSUFF","NOT_APPLIC"))


if __name__=='__main__':raise SystemExit(main())
