"""Independent exact oracle and malformed-input checks for S110-B."""
from copy import deepcopy
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import math

from c8_reference import _h8_c8_reference as standalone


def call_api(path):
    if path is None:
        return standalone
    # Import the actual integrated source, without using a duplicated engine.
    spec = importlib.util.spec_from_file_location("tlog_s110_candidate", path)
    module = importlib.util.module_from_spec(spec)
    import sys
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module._h8_c8_reference


def model():
    return {
        "schema": "tlog-h8-reference-identifiability-v1",
        "model_structure": "free_log_scale_coefficient",
        "model_provenance": "analytic declared unrestricted model",
    }


def packet(lo, hi, *, anchor=False, kind="dimension"):
    p = {
        "kind": kind, "estimand": "independent comparable slope",
        "unit": "dimensionless", "bound_status": "declared_external_bound",
        "lower": str(lo), "upper": str(hi), "available_at_exclusive": 32,
        "provenance": "independent anchor B" if anchor else "dimension channel A",
    }
    if anchor:
        p["independence_declared"] = True
    return p


def req(dlo, dhi, rlo, rhi, *, kind="dimension"):
    return {
        **model(), "dimension": packet(dlo, dhi, kind=kind),
        "anchor": packet(rlo, rhi, anchor=True, kind=kind),
    }


def independent_sign(corners):
    if all(x > 0 for x in corners):
        return "POSITIVE"
    if all(x < 0 for x in corners):
        return "NEGATIVE"
    if all(x == 0 for x in corners):
        return "ZERO"
    return "INDETERMINATE"


def main():
    arg = argparse.ArgumentParser()
    arg.add_argument("--candidate", type=Path)
    arg.add_argument("--output", type=Path, default=Path("audit.json"))
    args = arg.parse_args()
    fn = call_api(args.candidate)
    counts = {}
    def check(condition, key):
        if not condition:
            raise AssertionError(key)
        counts[key] = counts.get(key, 0) + 1

    def call(request, cutoff=32):
        result = fn(request, cutoff=cutoff)
        json.dumps(result, allow_nan=False, sort_keys=True)
        check(result["historical_reference"]["value"] == 4, "original_reference")
        check(result["reference_4_unchanged"] and not result["automatic_substitution_of_4"], "no_substitute")
        check(not result["automatic_calibration_on_target"], "no_target_calibration")
        check(result["physical_qualification"] == "NOT_ESTABLISHED", "not_physical")
        check(result["prediction_validated"] is False and result["causal_inference"] == "NOT_ESTABLISHED", "not_prediction")
        check(result["C7"]["p_value"] is None, "not_nulltest")
        check(all(v is False for k,v in result["C8"].items() if k.endswith("_verified")), "not_verified")
        return result

    for structure in ("free_log_scale_coefficient", "fixed_scale_free_intercept",
                      "fixed_log_scale_coefficient", "unspecified"):
        a = model()
        a["model_structure"] = structure
        observed = call(a)
        expect = "REFERENCE_NON_IDENTIFIABLE" if structure in (
            "free_log_scale_coefficient", "fixed_scale_free_intercept"
        ) else "REFERENCE_IDENTIFIABILITY_NOT_ESTABLISHED"
        check(observed["alias"]["status"] == expect, "symbolic_alias_scope")
        check(observed["independent_calibration"]["status"] == "REFUSED", "no_anchor")
        check(len(observed["fixed_reference_comparisons"]) == 5, "five_candidates")

    basic = req("3.8", "4.2", "4.8", "5.2")
    sample = call(basic)
    check(sample["status"] == "AVAILABLE_CONDITIONAL", "valid")
    check(sample["independent_calibration"]["slope_interval"] == ["-7/5", "-3/5"], "sample_exact")
    check(sample["independent_calibration"]["candidate_intersections"] == [5], "sample_candidate")
    check(sample["independent_calibration"]["anchor_selected"] is None, "no_selected_anchor")

    missing = deepcopy(basic)
    del missing["anchor"]
    absent = call(missing)
    check(absent["status"] == "AVAILABLE_CONDITIONAL_FIXED_REFERENCES_ONLY", "missing_anchor_fixed_only")
    check(absent["independent_calibration"]["status"] == "REFUSED", "missing_anchor_refuse")

    for key,value,expected in [
        ("independence_declared",False,"ANCHOR_INDEPENDENCE_NOT_DECLARED"),
        ("unit","m","ANCHOR_UNIT_INCOMPATIBLE"),
        ("estimand","unrelated","ANCHOR_ESTIMAND_MISMATCH"),
        ("provenance",basic["dimension"]["provenance"],"ANCHOR_PROVENANCE_NOT_DISTINCT"),
        ("kind","log_scale_exponent","ANCHOR_QUANTITY_KIND_MISMATCH"),
    ]:
        altered = deepcopy(basic)
        altered["anchor"][key] = value
        z = call(altered)
        check(z["independent_calibration"]["status"] == "REFUSED", "incompatible_refused")
        check(expected in z["independent_calibration"]["reasons"], "incompatible_reason")

    for role in ("dimension", "anchor"):
        a = deepcopy(basic)
        a[role]["bound_status"] = "not_established"
        del a[role]["lower"], a[role]["upper"]
        z = call(a)
        check(z["independent_calibration"]["status"] == "REFUSED", "unestablished_refused")
        check(z[role]["bounds"] is None, "unestablished_no_value")

    for role in ("dimension", "anchor"):
        a = deepcopy(basic)
        a[role]["available_at_exclusive"] = 33
        a[role]["lower"] = "DO_NOT_READ_ME"
        a[role]["provenance"] = "SECRET_FUTURE_MEASUREMENT"
        z = call(a)
        check(z["status"] == "REFUSED", "future_refused")
        check(z["dimension"] is None and z["anchor"] is None, "future_atomic")
        check(z["alias"]["status"] == "NOT_EVALUATED", "future_atomic")
        check("DO_NOT_READ_ME" not in json.dumps(z) and "SECRET_FUTURE_MEASUREMENT" not in json.dumps(z), "future_non_disclosure")

    def rejected(request, cutoff=32):
        try:
            fn(request, cutoff=cutoff)
        except ValueError:
            check(True, "malformed_rejected")
        else:
            raise AssertionError("malformed accepted")
    for val in (True, False, 3.8, float("nan"), float("inf"), None,
                [], {}, "NaN", "Infinity", "", "+1", "1e9", "3/0", "2/03",
                "１", " 3", "3 ", "-1", "3.2.1", "1/2/3", "9"*257,
                1<<1024, "1/-2"):
        a = deepcopy(basic); a["dimension"]["lower"] = val
        rejected(a)
    for val in (1, 0, "yes", None):
        a = deepcopy(basic); a["anchor"]["independence_declared"] = val
        rejected(a)
    for val in (True, 0, -1, 3.0, "32", None):
        a = deepcopy(basic); a["dimension"]["available_at_exclusive"] = val
        rejected(a)
    for val in (True, 0, -1, 32.0, "32", 100001):
        rejected(basic, cutoff=val)
    a = deepcopy(basic); a["dimension"]["lower"] = "5"; rejected(a)
    a = deepcopy(basic); a["anchor"]["unexpected"] = True; rejected(a)
    a = deepcopy(basic); a["unexpected"] = True; rejected(a)
    a = deepcopy(basic); a["model_structure"] = "ml_model"; rejected(a)
    a = deepcopy(basic); a["schema"] = "wrong"; rejected(a)
    a = deepcopy(basic); a["anchor"]["kind"] = ["dimension"]; rejected(a)
    a = deepcopy(basic); del a["anchor"]["upper"]; rejected(a)
    a = deepcopy(basic); a["anchor"]["provenance"] = " "; rejected(a)
    a = deepcopy(basic); a["anchor"]["bound_status"] = "not_established"; rejected(a)
    a = deepcopy(basic); a["anchor"]["bound_status"] = "verified_by_magic"; rejected(a)

    # Explicit exact arithmetic at scales where binary subtraction would
    # cancel, and at magnitudes where float conversion would overflow.
    huge = 10**250
    low = F(huge)
    high = low + F(1, 10**2)
    # String fractions would exceed allowed length for huge numerator/denom;
    # use accepted int for huge nodes, and separate a small rational witness.
    a = req(0,0,0,0)
    a["dimension"].update(lower=huge, upper=huge+1)
    a["anchor"].update(lower=huge, upper=huge)
    check(call(a)["independent_calibration"]["slope_interval"] == ["0", "1"], "large_exact")
    a = req(F(9007199254740993),F(9007199254740993),F(9007199254740992),F(9007199254740992))
    check(call(a)["independent_calibration"]["slope_interval"] == ["1", "1"], "beyond_binary_resolution")
    epsilon = "0."+"0"*220+"1"
    a = req(epsilon,epsilon,0,0)
    check(call(a)["independent_calibration"]["sign_if_log_scale_positive"] == "POSITIVE", "tiny_exact")
    a = req(F(17,4),F(17,4),F(17,4),F(17,4))
    nointeger = call(a)["independent_calibration"]
    check(nointeger["sign_if_log_scale_positive"] == "ZERO", "zero_exact")
    check(nointeger["candidate_intersections"] == [], "no_integer_is_not_no_anchor")

    tested = 0
    cert = {s:0 for s in ("POSITIVE","NEGATIVE","ZERO","INDETERMINATE")}
    widths = [F(0), F(1,16), F(1,4), F(1,2)]
    for kind, centers in [("dimension", [F(i,2) for i in range(17)]),
                          ("log_scale_exponent", [F(i,2) for i in range(-8,9)])]:
        intervals = [(center-w,center+w) for center,w in product(centers,widths)
                     if kind != "dimension" or center-w >= 0]
        for (dl,du),(rl,ru) in product(intervals,repeat=2):
            tested += 1
            z = call(req(dl,du,rl,ru,kind=kind))
            item = z["independent_calibration"]
            check(item["status"] == "CONDITIONAL_ON_DECLARED_BOUNDS", "grid_available")
            corners = [x-y for x,y in product((dl,du),(rl,ru))]
            observed = [F(x) for x in item["slope_interval"]]
            check(observed == [min(corners),max(corners)], "exact_corner_envelope")
            true_sign = independent_sign(corners)
            check(item["sign_if_log_scale_positive"] == true_sign, "sign_positive")
            check(item["sign_if_log_scale_negative"] == independent_sign([-x for x in corners]), "sign_negative")
            check(item["sign_if_log_scale_zero"] == "ZERO", "sign_zero")
            cert[true_sign] += 1
            expected_intersections = [r for r in range(2,7) if rl<=r<=ru]
            check(item["candidate_intersections"]==expected_intersections,"candidate_intersections")
            check(item["anchor_selected"] is None,"never_select_anchor")
            fixed = z["fixed_reference_comparisons"]
            check([i["reference"] for i in fixed]==list(range(2,7)),"fixed_all")
            for i in fixed:
                rr=F(i["reference"])
                cc=[x-rr for x in (dl,du)]
                check([F(t) for t in i["slope_interval"]]==[min(cc),max(cc)],"fixed_corner")
                check(i["sign_if_log_scale_positive"]==independent_sign(cc),"fixed_sign")
                check(i["sign_if_log_scale_negative"]==independent_sign([-x for x in cc]),"fixed_reverse")

    refs=[F(2),F(3),F(4),F(5),F(6),F(17,4)]
    alias_n=0
    for d,ell,a,c,r,rp in product(map(F,[-2,0,1,4,9]),map(F,[-8,-1,0,2,13]),
                                  [F(-3),F(0),F(1,2),F(4)],
                                  [F(-1),F(0),F(5,7)],refs,refs):
        tr=(d-r)*ell
        trp=(d-rp)*ell
        check(a*tr+c*ell==a*trp+(c+a*(rp-r))*ell,"free_log_scale_alias")
        check(a*tr+c==a*trp+(c+a*(rp-r)*ell),"fixed_ell_intercept_alias")
        alias_n+=1
    # Intentionally untruthful external interval: output remains conditional.
    bad=call(req(3,3,2,2))["independent_calibration"]
    check(bad["sign_if_log_scale_positive"]=="POSITIVE" and 3-4<0,
          "hidden_bias_counterexample")

    # Output results without wall clock or file location, deterministic.
    result={
        "status":"PASS",
        "assertions":sum(counts.values()),
        "assertions_by_type":dict(sorted(counts.items())),
        "conditional_grid_worlds":tested,
        "conditional_grid_signs":cert,
        "algebraic_alias_assignments":alias_n,
        "source_sha256":hashlib.sha256(Path(__file__).with_name("c8_reference.py").read_bytes()).hexdigest(),
        "physical_validation":False,
        "sample":sample,
        "hidden_bias_witness":{"declared_d":3,"declared_anchor":2,"latent_anchor":4,
                               "conditional_sign":"POSITIVE","true_relative_sign":"NEGATIVE"},
    }
    args.output.write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:result[k] for k in ("status","assertions","conditional_grid_worlds","conditional_grid_signs","algebraic_alias_assignments")},sort_keys=True))


if __name__ == "__main__":
    main()
