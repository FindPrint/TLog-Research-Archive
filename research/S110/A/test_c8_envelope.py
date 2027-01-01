#!/usr/bin/env python3
"""Exact contract audit via independent refined-partition enumeration."""
import argparse
import copy
import json
import random
from fractions import Fraction
from math import ceil, nextafter, inf
from pathlib import Path

from c8_envelope import _h8_c8_envelope as envelope

F = Fraction
ROOT = Path(__file__).resolve().parent
CHECKS = 0

def check(condition):
    global CHECKS
    CHECKS += 1
    if not condition:
        raise AssertionError(f"assertion #{CHECKS} failed")

def number(d):
    check(type(d) is dict and set(d) == {"numerator", "denominator"})
    check(type(d["numerator"]) is str and type(d["denominator"]) is str)
    n, m = int(d["numerator"]), int(d["denominator"])
    z = F(n, m)
    check(z.numerator == n and z.denominator == m)
    return z

def interval(d):
    check(type(d) is list and len(d) == 2)
    return tuple(number(v) for v in d)

def state(values):
    if values == {1}:
        return "STRICTLY_POSITIVE"
    if values == {-1}:
        return "STRICTLY_NEGATIVE"
    if values == {0}:
        return "EXACT_ZERO"
    return "AMBIGUOUS"

def signs(values):
    return state({(x > 0) - (x < 0) for x in values})

def req(ts=(0, 2, 4, 6), xs=(0, 1, 0, 2), V=8, L=None, probes=((1, 0),)):
    result = {
        "schema": "tlog-h8-c8-envelope-v1",
        "available_at_exclusive": 64,
        "coordinate_definition": "declared log scale",
        "coordinate_provenance": "external coordinate grid",
        "value_definition": "relative log observable",
        "value_provenance": "externally supplied exact nodal values",
        "variation_bound": V,
        "variation_provenance": "external variation certificate, test only",
        "variation_independence_declared": True,
        "points": [{"t": t, "x": x} for t, x in zip(ts, xs)],
        "queries": [{"t": t, "threshold": h} for t, h in probes],
    }
    if L is not None:
        result.update(
            lipschitz_bound=L,
            lipschitz_provenance="independent synthetic Lipschitz certificate",
            lipschitz_independence_declared=True,
        )
    return result

def check_flags(r, status):
    check(r["status"] == status)
    check(r["schema"] == "tlog-h8-c8-envelope-result-v1")
    check(r["joint_extrema_certified"] is False)
    check(r["reference_4_unchanged"] is True)
    check(r["automatic_dimension_construction"] is False)
    check(r["physical_qualification"] == r["causal_inference"] == "NOT_ESTABLISHED")
    check(r["prediction_validated"] is False and r["class_aggregation"] == "NONE")
    check(r["C7"]["p_value"] is None)
    check(r["C8"]["external_availability_verified"] is False)
    check(r["C8"]["independence_verified"] is False)
    check(r["C8"]["physical_bounds_verified"] is False)
    check(r["C8"]["node_exactness_verified"] is False)
    check(r["C8"]["uncertainty_calibrated"] is False)
    check(r["C8"]["physical_scale_verified"] is False)
    check(json.loads(json.dumps(r, allow_nan=False)) == r)

def fail(q, reason, cutoff=64):
    out = envelope(q, cutoff=cutoff)
    check_flags(out, "REFUSED")
    check(out["reasons"] == [reason])
    check(out["declarations"] is None and out["minimum_variation"] is None)
    check(out["declared_variation_bound"] is None and out["declared_lipschitz_bound"] is None)
    check(out["points"] == out["queries"] == [])
    check(out["net_tension"] is None)

def parse_declared(value):
    if type(value) is float:
        return F.from_float(value)
    return F(value)

def oracle(ts, xs, t, V, L):
    # Check all possible integer values in a range proved to contain the
    # endpoints for this bounded design, by constructing refined samples.
    if t in ts:
        return [xs[ts.index(t)]]
    i = next(i for i, tv in enumerate(ts) if tv > t)
    timestamps = ts[:i] + [t] + ts[i:]
    admissible = []
    for z in range(-20, 21):
        trace = xs[:i] + [z] + xs[i:]
        total = sum(abs(trace[k+1] - trace[k]) for k in range(len(trace)-1))
        if total > V:
            continue
        if L is not None and any(
            abs(trace[k+1] - trace[k]) > L*(timestamps[k+1] - timestamps[k])
            for k in range(len(trace)-1)
        ):
            continue
        admissible.append(z)
    check(bool(admissible))
    return admissible

def inspect(r, ts, xs, V, L, probes):
    check_flags(r, "QUALIFIED_CONDITIONAL_ONLY")
    check(r["reasons"] == [])
    check(r["C8"]["qualification"] == "DECLARED_CONDITIONAL_MATHEMATICAL_ONLY")
    check(len(r["queries"]) == len(probes))
    check([number(x["t"]) for x in r["points"]] == ts)
    check([number(x["x"]) for x in r["points"]] == xs)
    check(number(r["declared_variation_bound"]) == V)
    check(r["declared_lipschitz_bound"] is None if L is None else number(r["declared_lipschitz_bound"]) == L)
    check(number(r["minimum_variation"]) == sum(abs(b-a) for a,b in zip(xs,xs[1:])))
    check(number(r["net_tension"]["value"]) == xs[-1] - xs[0])
    check(r["net_tension"]["sign"] == signs([xs[-1]-xs[0]]))
    counts = {"STRICTLY_POSITIVE": 0, "STRICTLY_NEGATIVE": 0, "EXACT_ZERO": 0, "AMBIGUOUS": 0}
    for row, (t, th) in zip(r["queries"], probes):
        observed = oracle(ts, xs, t, V, L)
        lo, hi = min(observed), max(observed)
        check(interval(row["bounds"]) == (lo, hi))
        check(observed == list(range(lo, hi+1)))
        check(number(row["threshold"]) == th)
        check(number(row["t"]) == t)
        check(row["threshold_sign"] == signs([z-th for z in observed]))
        check(interval(row["from_first"]["bounds"]) == (lo-xs[0], hi-xs[0]))
        check(row["from_first"]["sign"] == signs([z-xs[0] for z in observed]))
        check(interval(row["to_last"]["bounds"]) == (xs[-1]-hi, xs[-1]-lo))
        check(row["to_last"]["sign"] == signs([xs[-1]-z for z in observed]))
        if t in ts:
            check(row["local_tensions"] is None and row["kind"] == "EXACT_DECLARED_KNOT")
        else:
            check(row["kind"] == "INTERIOR_FEASIBLE_ENVELOPE")
            right = next(i for i, v in enumerate(ts) if v > t)
            a, b = xs[right-1], xs[right]
            lt, rt = (row["local_tensions"][k] for k in ("left_to_query", "query_to_right"))
            check(interval(lt["bounds"]) == (lo-a, hi-a))
            check(interval(rt["bounds"]) == (b-hi, b-lo))
            check(lt["sign"] == signs([z-a for z in observed]))
            check(rt["sign"] == signs([b-z for z in observed]))
        counts[row["threshold_sign"]] += 1
    return counts

def check_transform(base, changed, scale, shift, reflected, reversed_t):
    check_flags(changed, "QUALIFIED_CONDITIONAL_ONLY")
    check(len(base["queries"]) == len(changed["queries"]))
    for old, new in zip(base["queries"], changed["queries"]):
        lo, hi = interval(old["bounds"])
        if reflected:
            check(interval(new["bounds"]) == (shift-hi, shift-lo))
            s = old["threshold_sign"]
            check(new["threshold_sign"] == {"STRICTLY_POSITIVE":"STRICTLY_NEGATIVE", "STRICTLY_NEGATIVE":"STRICTLY_POSITIVE"}.get(s, s))
        else:
            check(interval(new["bounds"]) == (lo+shift, hi+shift))
            check(new["threshold_sign"] == old["threshold_sign"])
        old_f, old_l = interval(old["from_first"]["bounds"]), interval(old["to_last"]["bounds"])
        if reflected:
            old_f = (-old_f[1], -old_f[0])
            old_l = (-old_l[1], -old_l[0])
        if reversed_t:
            old_f, old_l = (-old_l[1], -old_l[0]), (-old_f[1], -old_f[0])
        check(interval(new["from_first"]["bounds"]) == old_f)
        check(interval(new["to_last"]["bounds"]) == old_l)

def random_trials(conf):
    out = {}
    for split, config in conf["groups"].items():
        rng = random.Random(config["seed"])
        counts = {k: dict.fromkeys(["STRICTLY_POSITIVE","STRICTLY_NEGATIVE","EXACT_ZERO","AMBIGUOUS"],0) for k in ["BV","BV_LIP"]}
        n_tighten = 0
        n_exact = 0
        for _ in range(config["n"]):
            ts = [0]
            for i in range(3):
                ts.append(ts[-1] + rng.randint(2, 5))
            xs = [rng.randint(-5,5) for _ in range(4)]
            v = sum(abs(b-a) for a,b in zip(xs,xs[1:])) + 2*rng.randint(0,7)
            l = max(ceil(F(abs(b-a),u-t)) for a,b,t,u in zip(xs,xs[1:],ts,ts[1:])) + rng.randint(0,3)
            probes = []
            for a,b in zip(ts,ts[1:]):
                t = rng.randint(a+1,b-1)
                probes.extend((t,h) for h in (-2,0,2))
            probes += [(ts[1], xs[1])]
            rb = envelope(req(ts,xs,v,None,probes),cutoff=64)
            rl = envelope(req(ts,xs,v,l,probes),cutoff=64)
            for name,r,L in [("BV",rb,None),("BV_LIP",rl,l)]:
                for key, val in inspect(r,ts,xs,v,L,probes).items():
                    counts[name][key] += val
            for a,b in zip(rb["queries"],rl["queries"]):
                n_tighten += int(a["bounds"] != b["bounds"])
                lo,hi = interval(b["bounds"])
                n_exact += int(lo==hi)
            tr = envelope(req([2*t+11 for t in ts],xs,v,l/2,[(2*t+11,h) for t,h in probes]),cutoff=64)
            check_transform(rl,tr,2,0,False,False)
            tr = envelope(req(ts,[x+7 for x in xs],v,l,[(t,h+7) for t,h in probes]),cutoff=64)
            check_transform(rl,tr,1,7,False,False)
            tr = envelope(req(ts,[-x for x in xs],v,l,[(t,-h) for t,h in probes]),cutoff=64)
            check_transform(rl,tr,1,0,True,False)
            tr = envelope(req([-t for t in reversed(ts)],list(reversed(xs)),v,l,[(-t,h) for t,h in probes]),cutoff=64)
            check_transform(rl,tr,-1,0,False,True)
        out[split] = {"groups":config["n"],"comparison_counts":counts,
                      "strictly_tighter_by_lipschitz_count_including_repeated_thresholds":n_tighten,
                      "exact_count_including_repeated_thresholds":n_exact}
    return out

def invalid_cases():
    cases = []
    q = req()
    fail(None,"ENVELOPE_OBJECT_REQUIRED"); cases.append("nonobject")
    def altered(key,value,reason):
        p=copy.deepcopy(q);p[key]=value; fail(p,reason);cases.append(key+":"+reason)
    altered("schema","other","INVALID_ENVELOPE_SCHEMA")
    class ExplosiveEquality:
        def __eq__(self, other):
            raise RuntimeError("must not compare foreign schema objects")
        __ne__ = __eq__
    class StrSubclass(str):
        pass
    altered("schema",ExplosiveEquality(),"INVALID_ENVELOPE_SCHEMA")
    altered("schema",StrSubclass(q["schema"]),"INVALID_ENVELOPE_SCHEMA")
    p=req(); p[42]=1; fail(p,"INVALID_ENVELOPE_DECLARATION_KEYS"); cases.append("nonstring_key")
    p=req(); p[StrSubclass("schema")]=p.pop("schema"); fail(p,"INVALID_ENVELOPE_DECLARATION_KEYS"); cases.append("subclass_key")
    altered("points",[{StrSubclass("t"):0,"x":0},{"t":1,"x":1}],"EXACT_NODES_ONLY_INTERVAL_NODES_UNSUPPORTED")
    altered("queries",[{StrSubclass("t"):1,"threshold":0}],"INVALID_ENVELOPE_QUERY_KEYS")
    altered("available_at_exclusive",True,"EXTERNAL_AVAILABILITY_OUTSIDE_DECLARED_PAST")
    altered("available_at_exclusive",65,"EXTERNAL_AVAILABILITY_OUTSIDE_DECLARED_PAST")
    # Future packet contains sentinel unknown data. It must be refused before
    # parsing any payload (even malformed fields), and never echo this token.
    p=req();p["available_at_exclusive"]=65;p["points"]=[{"t":"SECRET_FUTURE_TEST_TOKEN","x":True}]
    r=envelope(p,cutoff=64); check("SECRET_FUTURE_TEST_TOKEN" not in json.dumps(r));fail(p,"EXTERNAL_AVAILABILITY_OUTSIDE_DECLARED_PAST");cases.append("future_opaque")
    for cut in [False,0,100001,64.0]:
        fail(q,"EXTERNAL_AVAILABILITY_OUTSIDE_DECLARED_PAST",cutoff=cut);cases.append("invalid_cutoff")
    altered("available_at_exclusive",0,"EXTERNAL_AVAILABILITY_OUTSIDE_DECLARED_PAST")
    altered("coordinate_provenance","","INVALID_ENVELOPE_PROVENANCE")
    altered("value_provenance","\x00 hidden","INVALID_ENVELOPE_PROVENANCE")
    altered("variation_provenance","a"*2049,"INVALID_ENVELOPE_PROVENANCE")
    altered("unknown",1,"INVALID_ENVELOPE_DECLARATION_KEYS")
    p=req(); del p["variation_bound"];fail(p,"INVALID_ENVELOPE_DECLARATION_KEYS");cases.append("missing_V")
    altered("variation_independence_declared",False,"VARIATION_BOUND_INDEPENDENCE_NOT_DECLARED")
    altered("variation_independence_declared",1,"VARIATION_BOUND_INDEPENDENCE_NOT_DECLARED")
    altered("lipschitz_bound",9,"INCOMPLETE_LIPSCHITZ_DECLARATION")
    p=req(L=3); p["lipschitz_independence_declared"]=False;fail(p,"LIPSCHITZ_BOUND_INDEPENDENCE_NOT_DECLARED");cases.append("L_independence")
    altered("points",[],"TWO_TO_128_EXACT_NODES_REQUIRED")
    altered("points",[{"t":i,"x":0} for i in range(129)],"TWO_TO_128_EXACT_NODES_REQUIRED")
    altered("queries",[],"ONE_TO_128_QUERIES_REQUIRED")
    altered("queries",[{"t":1,"threshold":0}]*129,"ONE_TO_128_QUERIES_REQUIRED")
    altered("points",[{"t":0,"x_lower":0,"x_upper":1},{"t":1,"x":1}],"EXACT_NODES_ONLY_INTERVAL_NODES_UNSUPPORTED")
    altered("points",[{"t":0,"x":0},{"t":0,"x":1}],"LOG_COORDINATES_NOT_STRICTLY_INCREASING")
    altered("points",[{"t":1,"x":0},{"t":0,"x":1}],"LOG_COORDINATES_NOT_STRICTLY_INCREASING")
    altered("queries",[{"t":1}],"INVALID_ENVELOPE_QUERY_KEYS")
    altered("queries",[{"t":7,"threshold":0}],"QUERY_OUTSIDE_CLOSED_NODAL_SUPPORT")
    altered("queries",[{"t":-1,"threshold":0}],"QUERY_OUTSIDE_CLOSED_NODAL_SUPPORT")
    for v,reason in [(True,"INVALID_DECLARED_SCALAR_TYPE"),(False,"INVALID_DECLARED_SCALAR_TYPE"),(None,"INVALID_DECLARED_SCALAR_TYPE"),([], "INVALID_DECLARED_SCALAR_TYPE"),(inf,"NONFINITE_DECLARED_SCALAR"),(-inf,"NONFINITE_DECLARED_SCALAR"),(float("nan"),"NONFINITE_DECLARED_SCALAR"),("NaN","INVALID_EXACT_DECIMAL_LITERAL"),("Inf","INVALID_EXACT_DECIMAL_LITERAL"),("1/3","INVALID_EXACT_DECIMAL_LITERAL"),(" 1","INVALID_EXACT_DECIMAL_LITERAL"),("1_0","INVALID_EXACT_DECIMAL_LITERAL"),("01","INVALID_EXACT_DECIMAL_LITERAL"),("1e1001","DECLARED_SCALAR_SIZE_LIMIT"),(10**2000,"DECLARED_SCALAR_SIZE_LIMIT"),("1"+"0"*512,"DECLARED_SCALAR_SIZE_LIMIT"),("9"*512+"e1000","DECLARED_SCALAR_SIZE_LIMIT")]:
        altered("variation_bound",v,reason)
    altered("variation_bound",-1,"NEGATIVE_DECLARED_BOUND")
    altered("variation_bound",1,"VARIATION_BOUND_BELOW_OBSERVED_MINIMUM")
    fail(req(L=-1),"NEGATIVE_DECLARED_BOUND");cases.append("negative_L")
    fail(req(L="0.1"),"LIPSCHITZ_BOUND_INCOMPATIBLE_WITH_NODES");cases.append("too_small_L")
    return cases

def numeric_edges():
    names=[]
    def one(label,q,bounds,sign):
        r=envelope(q,cutoff=64); check_flags(r,"QUALIFIED_CONDITIONAL_ONLY")
        check(interval(r["queries"][0]["bounds"])==bounds)
        check(r["queries"][0]["threshold_sign"]==sign)
        names.append(label)
        return r
    one("exact_large_coordinate",req(["9007199254740992","9007199254740993"],[0,1],1,1,[("9007199254740992.5","0.5")]),(F(1,2),F(1,2)),"EXACT_ZERO")
    fail(req([float(2**53),float(2**53+1)],[0,1],1,None,[(2**53,0)]),"LOG_COORDINATES_NOT_STRICTLY_INCREASING")
    names.append("decoded_binary_duplicate_refused")
    one("huge_x", req([0,2],["1e1000","1e1000"],"2e1000",None,[(1,"1e1000")]), (F(0),F("2e1000")),"AMBIGUOUS")
    one("tiny_x", req([0,2],["0","2e-1000"],"2e-1000","1e-1000",[(1,"1e-1000")]), (F("1e-1000"),F("1e-1000")),"EXACT_ZERO")
    # Exact binary fraction and its decimal spelling are different.
    r=one("binary_01",req([0,2],[0.1,0.1],0,None,[(1,"0.1")]),(F.from_float(0.1),F.from_float(0.1)),"STRICTLY_POSITIVE")
    check(number(r["points"][0]["x"]) != F("0.1"))
    z=nextafter(0.0,1.0)
    one("subnormal",req([0,2],[0,z],z,None,[(1,z)]),(F(0),F.from_float(z)),"AMBIGUOUS")
    one("fractional_outward_exact",req([0,2],[0,1],"1.2",None,[(1,"1.1")]),(F(-1,10),F(11,10)),"AMBIGUOUS")
    one("zero_V",req([0,2],[4,4],0,0,[(1,4)]),(F(4),F(4)),"EXACT_ZERO")
    one("exact_knot",req([0,2,4],[1,3,4],3,None,[(2,2)]),(F(3),F(3)),"STRICTLY_POSITIVE")
    one("touches_zero",req([0,2],[0,1],1,None,[(1,0)]),(F(0),F(1)),"AMBIGUOUS")
    r=envelope(req([0,2,4],[0,0,0],2,None,[(1,0),(3,0)]),cutoff=64)
    check_flags(r,"QUALIFIED_CONDITIONAL_ONLY")
    check(all(interval(v["bounds"])==(F(-1),F(1)) for v in r["queries"]))
    # Both maxima need 4 units total variation and cannot occur together.
    check(sum(abs(b-a) for a,b in zip([0,1,0,1],[1,0,1,0])) > 2)
    check(r["joint_extrema_certified"] is False)
    names.append("marginal_not_joint")
    return names

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--out",type=Path,default=ROOT/"results.json")
    args=ap.parse_args()
    conf=json.loads((ROOT/"protocol.json").read_text())
    r={"random_oracle":random_trials(conf),"named_refusals":invalid_cases(),
       "numeric_edges":numeric_edges(),"checks":CHECKS,"status":"PASS",
       "physical_validation":False}
    args.out.write_text(json.dumps(r,indent=2,sort_keys=True,allow_nan=False)+"\n")
    print(json.dumps({"status":"PASS","checks":CHECKS,"refusals":len(r["named_refusals"]),"numeric_edges":len(r["numeric_edges"])}))

if __name__ == "__main__":
    main()
