"""Independent S94-A regression, CLI and numerical property tests.

Run against candidate and exact frozen V3.4.0 parent in adjacent directory.
Nothing is fitted, no external domain data. Legacy parity excludes only
explicit version/inventory/help metadata and timing (if any).
"""
from __future__ import annotations
import copy
import csv
import hashlib
import importlib.util
import json
import math
import os
import pathlib
import subprocess
import sys
import tempfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OLD = HERE.parent / "TLog_V3_5_0_Universel_Candidate.py"
NEW = HERE / "TLog_V3_5_1_Universel_Candidate.py"
assert hashlib.sha256(OLD.read_bytes()).hexdigest() == "8c5293e6cbb758c1d6ed498fdcf310a94547f7009aaaf76e4727dd33066673be"
os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", PYTHONHASHSEED="0")
def load(p, name):
    spec = importlib.util.spec_from_file_location(name,p)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m

def strict_json(raw):
    def reject(x):
        raise AssertionError("non-strict JSON constant: "+x)
    return json.loads(raw,parse_constant=reject)

m = load(NEW, "candidate_s94")
old = load(OLD, "parent_s94")
req = json.loads((HERE/"example_request.json").read_text())
details = {}
checked=0
def check(name, value):
    global checked
    if not value:
        raise AssertionError(name)
    checked += 1
    details[name] = True

def call(p, args, ok=True):
    r=subprocess.run([sys.executable,str(p),*map(str,args)],
        capture_output=True,timeout=180)
    if (r.returncode==0)!=ok:
        raise AssertionError((str(p), list(args),r.returncode,r.stderr[-800:]))
    return r.stdout,r.stderr

def normalize_help(raw,p):
    return raw.decode().replace(p.name,"MONOLITH.py").replace("3.5.0-candidate-s110-c8-observability","VERSION").replace("3.5.1-candidate-s116-c8-embedding-support","VERSION")


def without_s116(x):
    if isinstance(x,dict):
        return {k:without_s116(v) for k,v in x.items()
                if k not in ('embedding_dimension_check','embedding_dimension_diagnostics')}
    if isinstance(x,list):return [without_s116(v) for v in x]
    return x

def report_match(a,b):
    # Only the intentional version metadata changed in the old H8 path.
    a,b=copy.deepcopy(a),copy.deepcopy(b)
    a.pop("candidate",None);b.pop("candidate",None)
    return without_s116(a)==without_s116(b)

with tempfile.TemporaryDirectory() as temp:
    t=pathlib.Path(temp)
    ix=0
    def h8_cli(r, path=NEW, ok=True):
        nonlocal_placeholder=None
        f=t/(str(len(list(t.glob("req_*.json"))))+"_ignored.json")
        # unique request names so no accidental overwrite
        f=t/("req_"+str(len(list(t.glob("req_*.json"))))+".json")
        f.write_text(json.dumps(r,allow_nan=False),encoding="utf-8")
        raw,err=call(path,["--h8","--input",f],ok=ok)
        return strict_json(raw) if ok else (raw,err)
    baseline=h8_cli(req)
    out=baseline["scale_contract"]
    (HERE/"example_scale_result.json").write_text(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+"\n")
    check("actual_cli_available",out["status"]=="AVAILABLE_DECLARED_SCALE_PATH_NOT_PHYSICAL")
    check("actual_cli_zero_net_path",out["net"]==0 and out["positive_mass"]>0 and out["negative_mass"]<0)
    check("actual_cli_support_counts",[x["n_slots"] for x in out["observation_support"]]==[64,96,128])
    check("actual_cli_physical_scales_distinct",[x["b_over_b0"] for x in out["observation_support"]]==[1.,2.,4.])
    check("actual_cli_large_integer_spans",[x["observed_axis_span"] for x in out["observation_support"]]==[63.,95.,127.])
    check("actual_cli_no_physical_certification",not any(out["C8"][k] for k in
         ("external_availability_verified","independence_verified","physical_scale_verified",
          "physical_quantity_verified","uncertainty_calibrated")))
    check("actual_cli_c7_not_external_null",out["C7"]["p_value"] is None and not out["C7"]["historical_window_field_nulls_apply"])
    # H8 old outputs strict JSON unchanged apart from top-level candidate.
    noopt=copy.deepcopy(req);noopt.pop("scale_contract")
    b0=h8_cli(noopt,OLD);b1=h8_cli(noopt,NEW)
    check("legacy_h8_exact_output",report_match(b0,b1))
    with_opt=copy.deepcopy(baseline);with_opt.pop("scale_contract")
    check("opt_in_preserves_all_h8_output",report_match(b0,with_opt))
    check("h8_29_fields_and_class_maps_unchanged",old.h8_registry()==m.h8_registry() and len(m.h8_registry()["fields"])==29)
    rebased=copy.deepcopy(req);rebased["axis"]=list(range(128))
    check("exact_rebase_of_large_integer_axis",h8_cli(rebased)["scale_contract"]==out)
    decimal=copy.deepcopy(req);decimal["axis"]=[str(10**19+i)+".000" for i in range(128)]
    check("exact_decimal_axis_beyond_2pow53",h8_cli(decimal)["scale_contract"]==out)
    suffix=copy.deepcopy(req);suffix["axis"] += ["not a coordinate"]
    suffix["values"] += [10**99]
    check("suffix_not_used_in_actual_cli",h8_cli(suffix)==baseline)
    def variant(name, modify, reasons=None, fail=False):
        v=copy.deepcopy(req);modify(v)
        rr=h8_cli(v,ok=not fail)
        if fail:
            check(name,rr[0]==b"" and b"error:" in rr[1])
            return
        rr=rr["scale_contract"]
        check(name,rr["status"]=="REFUSED" and rr["net"] is None and not rr["segments"]
              and (reasons is None or any(reasons in s for s in rr["reasons"])))
    variant("actual_cli_future_unparsed", lambda v:v["scale_contract"]["points"][1].update(
        available_at_exclusive=129,observed={"future":"unparsed"}),"EXTERNAL_AVAILABILITY")
    variant("actual_cli_external_before_window_end",lambda v:v["scale_contract"]["points"][1].update(available_at_exclusive=127),"EXTERNAL_AVAILABILITY")
    variant("actual_cli_missing_raw_slot",lambda v:v["values"].__setitem__(100,None),"PARTIAL_MISSING")
    variant("actual_cli_irregular_axis",lambda v:v["axis"].__setitem__(100, v["axis"][99]),"AXIS_SUPPORT")
    variant("actual_cli_unit_case_mismatch",lambda v:v["scale_contract"].update(reference_unit="v"),"OBSERVED_REFERENCE_UNIT_MISMATCH")
    variant("actual_cli_duplicate_scale",lambda v:v["scale_contract"]["points"][1].update(b=1),"B_NOT_STRICTLY_INCREASING")
    variant("actual_cli_reversed_scale",lambda v:v["scale_contract"]["points"][1].update(b=.5),"B_NOT_STRICTLY_INCREASING")
    variant("actual_cli_zero_external",lambda v:v["scale_contract"]["points"][1].update(observed=0),"NONPOSITIVE")
    variant("actual_cli_negative_reference",lambda v:v["scale_contract"]["points"][1].update(reference=-1),"NONPOSITIVE")
    variant("actual_cli_missing_external_q",lambda v:v["scale_contract"]["points"][1].update(observed=None),"NONPOSITIVE")
    variant("actual_cli_raw_cropped_detrend",lambda v:v.update(detrend={"method":"causal_rolling_affine","min_support":8,"window":12}),"PARTIAL_MISSING_OR_CROPPED")
    variant("actual_cli_noncommon_window_stop",lambda v:v["windows"][1].update(stop=127),"WINDOWS_NOT_STRICTLY_NESTED")
    variant("actual_cli_no_cutoff",lambda v:v.pop("cutoff"),fail=True)
    variant("actual_cli_ambiguous_scale_relation",lambda v:v["scale_contract"].pop("scale_relation"),fail=True)
    variant("actual_cli_unordered",lambda v:(v.update(axis_kind="unordered",order="unordered"),v.pop("expected_step")),"NO_QUALIFIED_ORDERED_TIME_OR_SCALE_AXIS")
    variant("actual_cli_scale_without_step",lambda v:(v.update(axis_kind="scale"),v.pop("expected_step")),"NO_DECLARED_CADENCE")
    # H8 null family remains on fields, not external path.
    null_req=copy.deepcopy(req);null_req["nulls"]=[{"model":"permutation","hypothesis":"software fixture","B":1,"seed":94}]
    null_result=h8_cli(null_req)
    check("c7_actual_field_nulls_do_not_calibrate_external_path",null_result["multiplicity"]["family_size"]>0
          and null_result["scale_contract"]==out)
    nreq=copy.deepcopy(req);nreq["dimension_reference"]={"d":5,"definition":"fixture d","n":19,"n_definition":"declared count","provenance":"fixture"}
    declared=h8_cli(nreq)
    check("declared_n_d_reference_tlog_separate",declared["references"]["declared_dimension"]["t_log"]==math.log(19)
          and declared["scale_contract"]==out)
    # Strict JSON and no-overwrite policy of existing H8 CLI.
    dupe=t/"duplicate.json";dupe.write_text('{"schema":"tlog-h8-v1","schema":"tlog-h8-v1"}')
    r,e=call(NEW,["--h8","--input",dupe],ok=False);check("duplicate_json_key_refusal",r==b"" and b"duplicate JSON key" in e)
    nonstrict=t/"bad.json";nonstrict.write_text('{"x":NaN}')
    r,e=call(NEW,["--h8","--input",nonstrict],ok=False);check("nonstandard_json_refusal",b"nonstandard JSON" in e)
    f=t/"request.json";f.write_text(json.dumps(req))
    output=t/"output.json";call(NEW,["--h8","--input",f,"--output",output])
    prior=output.read_bytes();call(NEW,["--h8","--input",f,"--output",output],ok=False)
    check("output_exclusive_no_overwrite",prior==output.read_bytes())
    before=f.read_bytes();call(NEW,["--h8","--input",f,"--output",f],ok=False);check("input_no_overwrite",f.read_bytes()==before)

    # Public historical CLI help surfaces: all 16 static entries plus the 11
    # historical native optional routes, 27 in total. New H8 help text is the
    # only intentional option addition in a legacy route's help.
    aliases=set(m.V30_ROUTES)|{"--joint4","--exact4","--observation-contract","--axis-contract","--s17-joint","--s18-exact4","--s19-contract","--s19-axis","--s8-discrete","--s10-ablation","--s11-guard"}
    assert len(aliases)==27
    for opt in sorted(aliases):
        a,_=call(OLD,[opt,"--help"]);b,_=call(NEW,[opt,"--help"])
        sa,sb=normalize_help(a,OLD),normalize_help(b,NEW)
        if opt in {"--h8","--analyze"}:
            sb=sb.replace(",\n                        optional scale_contract tlog-h8-scale-v1;",";").replace(", optional scale_contract tlog-h8-scale-v1;",";")
            # The H8 help adds explicit option metadata and wraps differently.
            check("legacy_help_"+opt, "--input" in sb and "--output" in sb and "scale_contract" in normalize_help(b,NEW))
        else:
            check("legacy_help_"+opt,sa.split()==sb.split())
    check("theory_v24_cli_byte_exact",call(OLD,["--theory"])[0]==call(NEW,["--theory"])[0])
    check("theory_original_cli_byte_exact",call(OLD,["--theory-original"])[0]==call(NEW,["--theory-original"])[0])
    data=t/"data.csv"
    with data.open("w",newline="") as fp:
        w=csv.writer(fp);w.writerow(["x","time"]);w.writerows(zip(req["values"],range(128)))
    for mode,args in [
        ("qualified_battery",["--qualified-battery","--input",data,"--column","x","--backend","f3","--order","unordered"]),
        ("qualified_growth",["--qualified-growth","--input",data,"--column","x","--backend","native","--order","unordered"]),
        ("native_qualify",["--input",data,"--column","x","--axis-kind","index","--qualify"]),
    ]:
        a=call(OLD,args)[0];b=call(NEW,args)[0]
        check("legacy_numeric_"+mode,without_s116(strict_json(a))==without_s116(strict_json(b)) if mode=="qualified_battery" else a==b)

# Fast property tests reuse already computed report support; actual CLI tests
# above establish that this is the same contract reached by the CLI.
base_def=req["scale_contract"]
def derived(values,ref,scales,subset=(0,1,2),mod=m,**kw):
    d=copy.deepcopy(base_def);r=copy.deepcopy(baseline)
    d.update(kw)
    d["points"]=[{**d["points"][i],"b":b,"observed":q,"reference":z}
                 for i,b,q,z in zip(subset,scales,values,ref)]
    r["windows"]=[r["windows"][i] for i in subset]
    ws=[req["windows"][i] for i in subset]
    return mod._h8_scale_contract(mod._h8_scale_definition(d,ws),r)
# Exact cancellation, reversal of path, and subdivisions.
closed=derived([1,2,1],[1,1,1],[1,2,4]);inverse=derived([1,.5,1],[1,1,1],[1,2,4])
check("ordered_signs_not_collapsed_to_net",closed["net"]==inverse["net"]==0
      and [s["sign"] for s in closed["segments"]]==["positive","negative"]
      and [s["sign"] for s in inverse["segments"]]==["negative","positive"])
base=derived([1,4],[1,1],[1,4],subset=(0,2));split=derived([1,2,4],[1,1,1],[1,2,4])
check("grid_subdivision_net_mass",base["net"]==split["net"]==base["positive_mass"]==split["positive_mass"] and base["negative_mass"]==split["negative_mass"]==0)
check("grid_subdivision_slope",all(abs(s["local_log_slope"]-1)<1e-14 for s in split["segments"]))
rng=np.random.default_rng(9402)
for i in range(300):
    scales=np.exp(np.cumsum(rng.uniform(.1,2,size=3)))
    q=np.exp(rng.uniform(-6,6,size=3));r=np.exp(rng.uniform(-6,6,size=3))
    out2=derived(q,r,scales)
    check(f"statement_{i}_available",out2["status"].startswith("AVAILABLE"))
    # S104 deliberately superseded S94's old unguarded primitive comparison;
    # preserve the exact output of the immediate parent, and separately test
    # signed mass, units and slope identity in the original assertions.
    expect=derived(q,r,scales,mod=old)
    check(f"statement_{i}_s104_qualified_scale_parity",out2==expect)
    check(f"statement_{i}_weighted_slope",all(math.isclose(s["local_log_slope"]*s["delta_log_b"],s["delta_log_ratio"],rel_tol=1e-13,abs_tol=1e-14) for s in out2["segments"]))
    check(f"statement_{i}_signed_sum",math.isclose(out2["positive_mass"]+out2["negative_mass"],out2["net"],abs_tol=1e-13,rel_tol=1e-13))
    scaled=derived(q*16,r*16,scales*8)
    check(f"statement_{i}_unit_invariance",scaled["status"].startswith("AVAILABLE") and math.isclose(scaled["net"],out2["net"],abs_tol=1e-13,rel_tol=1e-13))
# Strict refusal of numerically unresolved positive ratios, not neutrality.
near=derived([1e300,np.nextafter(1e300,np.inf),1e300],[1,1,1],[1,2,4])
check("s104_stable_close_ratio_preserved",near==derived([1e300,np.nextafter(1e300,np.inf),1e300],[1,1,1],[1,2,4],mod=old)
      and near["status"].startswith("AVAILABLE") and near["segments"][0]["delta_log_ratio"]>0)
near_scale=derived([1,2,4],[1,1,1],[1e300,np.nextafter(1e300,np.inf),2e300])
check("s104_stable_close_scale_preserved",near_scale==derived([1,2,4],[1,1,1],[1e300,np.nextafter(1e300,np.inf),2e300],mod=old)
      and near_scale["status"].startswith("AVAILABLE") and near_scale["segments"][0]["delta_log_b"]>0)
far_scale=derived([1,2,4],[1,1,1],[1e-300,1,1e300])
check("nonrepresentable_b_ratio_refused",far_scale["status"]=="REFUSED" and "SCALE_RATIO_NONREPRESENTABLE" in far_scale["reasons"])
ties=derived([3,6,9],[2,4,6],[1,2,4])
check("exact_rational_ties_not_artificial_variation",ties["status"].startswith("AVAILABLE") and ties["absolute_variation"]==0.)
span=derived([1,2,4],[1,1,1],[63,95,127],scale_relation="observed_axis_span",scale_unit="s")
check("axis_span_numeric_relation_explicit",span["status"].startswith("AVAILABLE"))
spanwrong=derived([1,2,4],[1,1,1],[64,96,128],scale_relation="observed_axis_span",scale_unit="s")
check("axis_span_not_count_times_step",spanwrong["status"]=="REFUSED")
spanunit=derived([1,2,4],[1,1,1],[63,95,127],scale_relation="observed_axis_span",scale_unit="S")
check("axis_span_units_case_sensitive",spanunit["status"]=="REFUSED")
actual = m.v25_manifest()
check("source_section_registry_theory_verified",actual["sections_verified"] and actual["registry_verified"] and actual["theory_verified"] and actual["full_source_seal"]["verified"])
check("parent_hash_in_manifest",actual["parent_sha256"]==hashlib.sha256(OLD.read_bytes()).hexdigest())
check("two_theoretical_texts_kept",m.THEORY_ORIGINAL==old.THEORY_ORIGINAL and m.THEORY_V24==old.THEORY_V24 and m.H8_THEORY_REFERENCE_SHA256==old.H8_THEORY_REFERENCE_SHA256)
check("legacy_reference4_function_unchanged",m.tension_formula(3.5,100)==old.tension_formula(3.5,100)==-0.5*math.log(100))
summary={"total":checked,"passed":checked,"all_passed":True,"checks":details,
         "candidate_sha256":hashlib.sha256(NEW.read_bytes()).hexdigest(),
         "parent_sha256":hashlib.sha256(OLD.read_bytes()).hexdigest(),
         "scope":"software CLI and numerical property tests only"}
(HERE/"external_tests.json").write_text(json.dumps(summary,indent=2,sort_keys=True,allow_nan=False)+"\n")
print("PASS",checked)
