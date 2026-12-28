#!/usr/bin/env python3
"""Independent binary64 and schema edge cases via actual monolith API."""
import argparse,importlib.util,pathlib,sys,json,copy,math
import numpy as np
from audit_common import digest
from audit_routes import make_detrend,make_calibrate
def main():
    p=argparse.ArgumentParser();p.add_argument('--candidate',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args()
    spec=importlib.util.spec_from_file_location('tlog83_numeric_independent',a.candidate);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
    tests={};evidence={}
    def run(name,x):return m.detrend_request(x)
    q=make_detrend(); x=np.asarray(q["axis"])
    q["method"]="retrospective_affine"; q.pop("window")
    # Compare residual calculated from stable independent centered differences,
    # not subtraction of large absolute trend subject to unavoidable rounding.
    q["values"]=(1e12+.02*x+.01*np.sin(np.arange(len(x))*.2)).tolist()
    r=run("offset",q); y=np.asarray(q["values"]); dx=x-x[-1];dy=y-y[-1]
    xm=dx.mean();ym=dy.mean(); sl=np.dot(dx-xm,dy-ym)/np.dot(dx-xm,dx-xm)
    ref=dy-(ym+sl*(dx-xm))
    actual=np.asarray(r["residual"],dtype=float)
    err=float(np.max(abs(ref-actual)))
    tests["offset_1e12_centered_affine_equivalence"]=r["status"]=="AVAILABLE_TRANSFORM" and err<1e-12
    evidence["offset"]={"magnitude":1e12,"decoded_span":float(np.ptp(y)),"max_independent_residual_difference":err,"anchored_reconstruction":r["decomposition"]}
    q["values"]=[(-1)**i*1e308 for i in range(len(x))]
    r=run("overflow_span",q)
    tests["overflow_span_refused_preserved_raw"]=r["n_available"]==0 and r["raw"]==q["values"] and r["n_original"]==len(q["values"])
    evidence["overflow_span"]={"status":r["status"],"row_status":sorted(set(r["row_status"]))}
    q["values"]=(np.arange(len(x))*1e-9).tolist();q["resolution"]=1e-5
    r=run("below_resolution",q)
    tests["declared_resolution_refuses_unresolved_variation"]=r["n_available"]==0 and r["raw"]==q["values"]
    evidence["below_resolution"]={"status":r["status"],"row_status":sorted(set(r["row_status"]))}
    q=make_detrend();q["battery"]=True;q["values"][18]=None
    r=run("discontiguous",q);b=r["battery"]
    tests["discontiguous_battery_never_compacts"]=b["status"]=="REFUSED_DISCONTIGUOUS_COMMON_SUPPORT" and b["common_source_slice"] is None and b["representations"]=={}
    evidence["discontiguous_battery"]={"source_runs":r["common_source_runs_half_open"],"battery":b}
    qc=make_calibrate();qc["contract"]["max_condition"]=1.00001;r=m.calibrate_scalar_flow(qc)
    tests["numerical_condition_gate_refuses"]=r["status"]=="NON_IDENTIFIABLE_RANK_OR_CONDITION" and r["holdout"] is None and r["targets"]==[]
    evidence["condition_gate"]={"status":r["status"],"fit":r["fit"]}
    qc=make_calibrate(); qc["holdout"][0]["group"]="different-label"; dup=copy.deepcopy(qc["train"][0]);dup["group"]="not-same-id";qc["holdout"][0]=dup
    try:m.calibrate_scalar_flow(qc);tests["duplicate_acquisition_not_just_name_refused"]=False
    except ValueError as exc:tests["duplicate_acquisition_not_just_name_refused"]="duplicate" in str(exc);evidence["duplicate"]=str(exc)
    qc=make_calibrate(); qc["train"][0]["u"]=[.25]*len(qc["train"][0]["u"])
    try:m.calibrate_scalar_flow(qc);tests["fixed_point_noninformative_refused"]=False
    except ValueError as exc:tests["fixed_point_noninformative_refused"]="constant" in str(exc);evidence["fixed_point"]=str(exc)
    qc=make_calibrate(); qc["contract"]["geometry_source"]=qc["contract"]["coupling_source"];rr=m.calibrate_scalar_flow(qc)
    tests["same_declared_source_explicit_flag_no_certification"]=rr["same_declared_geometry_and_coupling_source"]==True and rr["physical_dimension_certified"]==False
    report={"candidate_sha256":digest(a.candidate),"checks":tests,"details":evidence,"passed":sum(tests.values()),"total":len(tests),"all_passed":all(tests.values())}
    a.output.write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+"\n")
    print(json.dumps({k:report[k] for k in ("passed","total","all_passed")}))
    return int(not report["all_passed"])
if __name__=="__main__":raise SystemExit(main())
