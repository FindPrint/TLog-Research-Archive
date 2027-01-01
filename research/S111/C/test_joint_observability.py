"""Independent all-sign LP oracle, certificate audit and fixed witnesses."""
from collections import Counter
from copy import deepcopy
from fractions import Fraction as Q
from itertools import product
import json
from pathlib import Path
import random
import sys

import numpy as np
from scipy.optimize import linprog
from joint_observability import contract

HERE = Path(__file__).resolve().parent
PROTO = json.loads((HERE / "protocol.json").read_text())
checks = Counter()


def check(condition, kind):
    checks[kind] += 1
    if not condition:
        raise AssertionError(kind)


def q(v):
    if isinstance(v, dict):
        return Q(int(v["numerator"]), int(v["denominator"]))
    return Q(v)


def qdot(a, b):
    return sum((q(x) * q(y) for x, y in zip(a, b)), Q(0))


def reading(t, lo, hi=None, loading=None):
    out = {"t": t, "reading_interval": [lo, lo if hi is None else hi]}
    if loading is not None:
        out["loading"] = loading
    return out


def form(name, mapping, interval=None):
    obj = {"name": name, "terms": [{"t": t, "coefficient": a} for t, a in mapping.items()]}
    if interval is not None:
        obj["interval"] = interval
    return obj


def packet(obs, V, L=None, cal=None, cut=8, queries=None, constraints=None):
    p = {
        "schema": "s111-c-joint-v1",
        "available_at_exclusive": cut,
        "coordinate_definition": "Coordonnée de log-échelle simulée, non liée à n",
        "coordinate_provenance": "Banc S111-C synthétique",
        "value_definition": "Observable relative synthétique X",
        "value_provenance": "Générateur indépendant déclaré",
        "variation_bound": V,
        "variation_provenance": "Borne déclarée par le scénario",
        "variation_independence_declared": True,
        "observations": obs,
        "queries": queries or [form("X1", {1: 1}), form("X2", {2: 1}), form("X2-X1", {2: 1, 1: -1})],
        "constraints": constraints or [],
    }
    if L is not None:
        p["lipschitz"] = {"bound": L, "provenance": "Déclaration du scénario", "independence_declared": True}
    if cal is not None:
        p["calibration"] = {"interval": cal, "provenance": "Déclaration du scénario",
                            "independence_declared": True, "shared_loading_model_declared": True}
    return p


def audit_certificates(result):
    """Independent arithmetic evaluator, no tableau/solver code used."""
    A = [[q(v) for v in row] for row in result["lp_problem"]["A"]]
    b = [q(v) for v in result["lp_problem"]["b"]]
    m, n = len(b), len(A[0])

    def cert(c, data):
        y = [q(v) for v in data["dual"]]
        check(len(y) == m and min(y) >= 0, "dual_shape/nonnegative")
        for j in range(n):
            check(sum(y[i] * A[i][j] for i in range(m)) >= c[j], "dual_feasibility")
        if data["status"] == "INFEASIBLE":
            check(qdot(b, y) < 0, "strict_farkas")
            return
        x = [q(v) for v in data["primal"]]
        check(len(x) == n and min(x) >= 0, "primal_shape/nonnegative")
        for i in range(m):
            check(qdot(A[i], x) <= b[i], "primal_feasibility")
        check(qdot(c, x) == q(data["value"]) == qdot(y, b), "strong_duality")
    cert([Q(0)] * n, result["feasibility_certificate"])
    if result["status"] == "INFEASIBLE_CONDITIONAL":
        return
    for item in result["queries"]:
        c = [q(x) for x in item["objective"]]
        cert([-x for x in c], item["min_certificate"])
        cert(c, item["max_certificate"])
        shift = q(item["objective_shift"])
        lo, hi = map(q, item["bounds"])
        check(lo == shift - q(item["min_certificate"]["value"])
              and hi == shift + q(item["max_certificate"]["value"]), "bound_translation")


def independent_oracle(p):
    """Unshifted X and delta; explicit 2^(K-1) sign rows instead of TV slacks."""
    times = sorted({o["t"] for o in p["observations"]} |
                   {t["t"] for f in p["queries"] + p["constraints"] for t in f["terms"]})
    K = len(times)
    cal = "calibration" in p
    n = K + int(cal)
    A, b = [], []

    def pair(v, lo, hi):
        A.extend([v, [-x for x in v]])
        b.extend([hi, -lo])
    for o in p["observations"]:
        v = [0] * n
        v[times.index(o["t"])] = 1
        if cal:
            v[-1] = o["loading"]
        pair(v, *o["reading_interval"])
    for signs in product([-1, 1], repeat=K-1):
        v = [0] * n
        for j, s in enumerate(signs):
            v[j] -= s
            v[j + 1] += s
        A.append(v)
        b.append(p["variation_bound"])
    if "lipschitz" in p:
        for j in range(K-1):
            v = [0] * n
            v[j], v[j+1] = -1, 1
            cap = p["lipschitz"]["bound"] * (times[j+1]-times[j])
            pair(v, -cap, cap)

    def vector(f):
        v = [0] * n
        for term in f["terms"]:
            v[times.index(term["t"])] = term["coefficient"]
        return v
    for f in p["constraints"]:
        pair(vector(f), *f["interval"])
    box = [(None, None)] * K + ([tuple(p["calibration"]["interval"])] if cal else [])
    def solve(c):
        return linprog(c, A_ub=np.asarray(A, dtype=float), b_ub=np.asarray(b, dtype=float),
                       bounds=box, method="highs")
    feasibility = solve([0] * n)
    if feasibility.status == 2:
        return None
    check(feasibility.success, "oracle_feasible")
    out = []
    for f in p["queries"]:
        c = np.asarray(vector(f), dtype=float)
        lower, upper = solve(c), solve(-c)
        check(lower.success and upper.success, "oracle_optimal")
        out.append((lower.fun, -upper.fun))
    return out


def comparison(p, truth=None):
    r = contract(p, cutoff=8, include_problem=True)
    check(r["status"] in ("QUALIFIED_CONDITIONAL_ONLY", "INFEASIBLE_CONDITIONAL"), "valid_accepted")
    audit_certificates(r)
    oracle = independent_oracle(p)
    check((oracle is None) == (r["status"] == "INFEASIBLE_CONDITIONAL"), "oracle_feasibility_agreement")
    if truth is not None:
        check((oracle is not None) == truth, "scenario_truth")
    if oracle is not None:
        for item, expected in zip(r["queries"], oracle):
            check(all(abs(float(q(v)) - ex) <= 1e-8 for v, ex in zip(item["bounds"], expected)), "oracle_extrema_agreement")
    return r


def bounds(r):
    return {o["name"]: tuple(q(x) for x in o["bounds"]) for o in r["queries"]}


def witnesses():
    out = {}
    p = packet([reading(0, 0), reading(3, 0)], 2)
    r = comparison(p, True)
    b = bounds(r)
    check(b == {"X1": (Q(-1), Q(1)), "X2": (Q(-1), Q(1)), "X2-X1": (Q(-1), Q(1))}, "S110_witness")
    values = [Q(i, 20) for i in range(-20, 21)]
    grid = [(a, b) for a, b in product(values, repeat=2) if abs(a)+abs(b-a)+abs(b) <= 2]
    check(len(grid) == 1261, "brute_grid")
    check(min(b-a for a,b in grid) == -1 and max(b-a for a,b in grid) == 1, "brute_grid_extrema")
    check((Q(1), Q(-1)) not in grid, "brute_grid_incompatible")
    p["constraints"] = [form("X1=+1", {1:1}, [1,1]), form("X2=-1", {2:1}, [-1,-1])]
    bad = comparison(p, False)
    out["s110_marginality"] = {"grid_states": 1681, "grid_feasible": len(grid), "joint_corner": bad["status"],
                               "marginal_bounds": {n: list(map(str, z)) for n,z in b.items()}}
    # Calibration-induced dependence is not inferred. Two readings 0, 1 and
    # common offset ±1: true differences exactly 1, levels individually wide.
    queries = [form("X0", {0:1}), form("X3", {3:1}), form("difference", {3:1, 0:-1})]
    shared = packet([reading(0, 0, loading=1), reading(3, 1, loading=1)], 4, cal=[-1,1], queries=queries)
    common = bounds(comparison(shared, True))
    independent = packet([reading(0, -1, 1), reading(3, 0, 2)], 4, queries=queries)
    separate = bounds(comparison(independent, True))
    check(common["difference"] == (Q(1),Q(1)), "common_cancels")
    check(separate["difference"] == (Q(-1),Q(3)), "independent_widens")
    # If two physical sensors actually have offsets +1 and -1, difference=3;
    # false shared-offset claim certifies 1 and excludes truth.
    check(not common["difference"][0] <= 3 <= common["difference"][1], "hidden_calibration_false_certificate")
    unequal = deepcopy(shared)
    unequal["observations"][1]["loading"] = 2
    unequal_b = bounds(comparison(unequal, True))
    check(unequal_b["difference"] == (Q(0),Q(2)), "unequal_loading_not_canceled")
    residual = deepcopy(shared)
    residual["observations"][0]["reading_interval"] = [-1,1]
    residual["observations"][1]["reading_interval"] = [0,2]
    residual_b = bounds(comparison(residual, True))
    check(residual_b["difference"] == (Q(-1),Q(3)), "residual_remains")
    out["calibration"] = {"common_offset_difference": list(map(str,common["difference"])),
                          "separate_offset_difference": list(map(str,separate["difference"])),
                          "unequal_loadings_difference": list(map(str,unequal_b["difference"])),
                          "shared_plus_local_error_difference": list(map(str,residual_b["difference"])),
                          "hidden_separate_offset_truth_excluded_by_false_common_assumption": 3}
    lip = packet([reading(0,0),reading(3,0)], 2, L=0.5)
    lip_b = bounds(comparison(lip, True))
    check(lip_b["X1"] == lip_b["X2"] == (Q(-1,2),Q(1,2)), "L_cones")
    check(lip_b["X2-X1"] == (Q(-1,2),Q(1,2)), "L_contrast")
    contradictory = packet([reading(0,0),reading(3,3)], 2)
    check(comparison(contradictory, False)["status"] == "INFEASIBLE_CONDITIONAL", "V_contradiction")
    contradictory["variation_bound"] = 4
    contradictory["lipschitz"] = {"bound":0.5,"provenance":"fixture","independence_declared":True}
    check(comparison(contradictory, False)["status"] == "INFEASIBLE_CONDITIONAL", "L_contradiction")
    out["lip"] = {n:list(map(str,v)) for n,v in lip_b.items()}
    # Joint feasible partial information shrinks an unmeasured value without picking an average.
    constrained = packet([reading(0,0),reading(3,0)],2,
                         constraints=[form("fixed X1",{1:1},[1,1])])
    cb = bounds(comparison(constrained,True))
    check(cb == {"X1":(Q(1),Q(1)),"X2":(Q(0),Q(1)),"X2-X1":(Q(-1),Q(0))}, "joint_shrinks")
    out["joint_after_fixed_X1"] = {n:list(map(str,v)) for n,v in cb.items()}
    # Exact reversal of x, including signed contrasts; scaling t changes L only.
    p = packet([reading(0,-1,0), reading(3,1,2)], 4, L=2,
               constraints=[form("difference",{2:1,1:-1},[0,2])])
    original = bounds(comparison(p,True))
    reversed_x = deepcopy(p)
    for o in reversed_x["observations"]:
        a,b = o["reading_interval"]; o["reading_interval"]=[-b,-a]
    for c in reversed_x["constraints"]:
        a,b=c["interval"]; c["interval"]=[-b,-a]
    reverse_bounds = bounds(comparison(reversed_x,True))
    for name, (a,b) in original.items():
        check(reverse_bounds[name] == (-b,-a),"orientation_reversed")
    scaled_t = deepcopy(p)
    scaled_t["lipschitz"]["bound"]=1
    for o in scaled_t["observations"]:
        o["t"]=2*o["t"]+10
    for f in scaled_t["queries"]+scaled_t["constraints"]:
        for term in f["terms"]:
            term["t"]=2*term["t"]+10
    check(bounds(comparison(scaled_t,True))==original,"coordinate_affine_invariance")
    return out


def make_case(rng, family):
    true = [rng.randint(-3,3) for _ in range(4)]
    variation = sum(abs(true[i+1]-true[i]) for i in range(3))
    L = max(abs(true[i+1]-true[i]) for i in range(3))
    V = variation+rng.randint(0,3)
    if family == "BV_exact_nodes":
        return packet([reading(0,true[0]),reading(3,true[3])], V), True
    if family == "BV_L_interval_nodes":
        return packet([reading(0,true[0]-1,true[0]),reading(2,true[2],true[2]+1),reading(3,true[3]-1,true[3]+1)],V,L=L,
                      constraints=[form("signed target", {2:1,1:-1},[true[2]-true[1]-1,true[2]-true[1]+1])]),True
    if family == "shared_calibration":
        delta = rng.randint(-2,2)
        readings = []
        for i in (0,2,3):
            loading = rng.randint(-2,2)
            measured = true[i]+loading*delta
            readings.append(reading(i,measured-1,measured+1,loading=loading))
        return packet(readings, V, L=L, cal=[-2,2]),True
    # Anchor X0 exact; force X1 beyond the full TV budget by at least one.
    p = packet([reading(0,true[0]),reading(3,true[3])], V,
               constraints=[form("incompatible", {1:1}, [true[0]+V+1,true[0]+V+2])])
    return p,False


def bench(seed, count, families):
    rng = random.Random(seed)
    tallies = {}
    for i in range(count):
        family = families[i % len(families)]
        p, truth = make_case(rng,family)
        r = comparison(p,truth)
        t = tallies.setdefault(family, Counter())
        t[r["status"]] += 1
        if truth:
            for query in r["queries"]:
                t[query["sign_at_zero"]] += 1
    return {k:dict(v) for k,v in tallies.items()}


def guard_tests():
    base=packet([reading(0,0),reading(3,0)],2)
    cases=[]
    def change(label, f, reason):
        p=deepcopy(base); f(p); cases.append((label,p,reason))
    change("future",lambda p:p.update(available_at_exclusive=9),"PACKET_NOT_AVAILABLE_AT_CUTOFF")
    change("bool cutoff declaration",lambda p:p.update(available_at_exclusive=True),"INVALID_AVAILABILITY")
    change("stale provenance",lambda p:p.update(variation_provenance=""),"MISSING_PROVENANCE")
    change("variation independence false",lambda p:p.update(variation_independence_declared=False),"INDEPENDENCE_NOT_DECLARED")
    change("negative V",lambda p:p.update(variation_bound=-1),"NEGATIVE_VARIATION")
    change("reverse time",lambda p:p["observations"].reverse(),"OBSERVATION_COORDINATES_NOT_STRICT")
    change("reverse interval",lambda p:p["observations"][0].update(reading_interval=[1,0]),"REVERSED_INTERVAL")
    change("outside support",lambda p:p["queries"][0]["terms"][0].update(t=4),"QUERY_OUTSIDE_SUPPORT")
    change("duplicated term",lambda p:p["queries"][0]["terms"].append({"t":1,"coefficient":-1}),"DUPLICATE_TERM")
    change("bad scalar boolean",lambda p:p.update(variation_bound=True),"INVALID_EXACT_SCALAR")
    change("nan scalar",lambda p:p.update(variation_bound=float("nan")),"INVALID_EXACT_SCALAR")
    change("unknown key",lambda p:p.update(repair=True),"INVALID_KEYS")
    change("oversized exponent",lambda p:p.update(variation_bound="1e1001"),"SCALAR_OUTSIDE_RESOURCE_LIMIT")
    change("missing calibration coefficient evidence",lambda p:p.update(calibration={"interval":[0,1],"provenance":"fixture","independence_declared":True,"shared_loading_model_declared":False}),"INDEPENDENCE_NOT_DECLARED")
    change("negative L",lambda p:p.update(lipschitz={"bound":-1,"provenance":"fixture","independence_declared":True}),"NEGATIVE_LIPSCHITZ")
    # Future packet must be rejected without leaking its values.
    future=deepcopy(base); future["available_at_exclusive"]=9; future["value_definition"]="SENSITIVE_FIXTURE_123"
    res=contract(future,cutoff=8)
    check("SENSITIVE_FIXTURE_123" not in json.dumps(res),"future_no_value_leak")
    for label,p,reason in cases:
        r=contract(p,cutoff=8)
        check(r["status"]=="REFUSED" and r["reason"]==reason,"guard_"+label)
    return {label:reason for label,_,reason in cases}


def extreme_decimal_tests():
    # Exact rational decimal-string semantics, including > binary64 values.
    p=packet([reading("0","1e300"),reading("3","1e300")],"2e-200",
             queries=[form("delta",{"1":1,"0":-1})])
    r=contract(p,cutoff=8,include_problem=True)
    audit_certificates(r)
    check(bounds(r)["delta"] == (Q(-1,10**200),Q(1,10**200)),"extreme_decimal")
    p=packet([reading("0","0"),reading("3","0")],"0.2",
             queries=[form("point",{"1":1})])
    r=contract(p,cutoff=8,include_problem=True)
    audit_certificates(r)
    check(bounds(r)["point"] == (Q(-1,10),Q(1,10)),"exact_decimal")
    # Floats are decoded binary64 values, not their shortest decimal spelling.
    p["variation_bound"]=0.2
    r=contract(p,cutoff=8,include_problem=True)
    audit_certificates(r)
    check(bounds(r)["point"] == (-Q(0.2)/2,Q(0.2)/2),"decoded_binary64")
    return {"extreme_cancelled_difference":"±1e-200","decimal_string":"±1/10","binary64":"±Fraction(0.2)/2"}


def main():
    mode = sys.argv[1] if len(sys.argv)>1 else "reserved"
    families=PROTO["reserved"]["families"]
    if mode=="dev":
        result={"development":bench(PROTO["development"]["seed"],PROTO["development"]["groups"],families)}
    elif mode=="reserved":
        result={"reserved":bench(PROTO["reserved"]["seed"],PROTO["reserved"]["groups"],families)}
    else:
        raise ValueError("expected dev or reserved")
    result.update({"witnesses":witnesses(),"refusals":guard_tests(),"exact_numbers":extreme_decimal_tests()})
    result["checks"]=dict(checks)
    result["total_assertions"]=sum(checks.values())
    print(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False))


if __name__=="__main__":
    main()
