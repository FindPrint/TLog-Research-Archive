"""S111-C standalone exact finite-query contract. No physical certification."""
from fractions import Fraction as Q
import json
import math
import re
import sys

MAX_PIVOTS = 20_000
MAX_POINTS = 12
MAX_INTERMEDIATE_BITS = 12_000


class Refusal(ValueError):
    pass


def scalar(value):
    if type(value) not in (int, float, str):
        raise Refusal("INVALID_EXACT_SCALAR")
    if type(value) is float and not math.isfinite(value):
        raise Refusal("INVALID_EXACT_SCALAR")
    if type(value) is str:
        if len(value) > 512 or not re.fullmatch(
            r"[+-]?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?",
            value,
        ):
            raise Refusal("INVALID_EXACT_SCALAR")
        if "e" in value.lower() and abs(int(value.lower().split("e")[1])) > 1000:
            raise Refusal("SCALAR_OUTSIDE_RESOURCE_LIMIT")
    out = Q(value)
    if max(out.numerator.bit_length(), out.denominator.bit_length()) > 4096:
        raise Refusal("SCALAR_OUTSIDE_RESOURCE_LIMIT")
    return out


def rat(v):
    v = Q(v)
    if max(v.numerator.bit_length(), v.denominator.bit_length()) > MAX_INTERMEDIATE_BITS:
        raise Refusal("EXACT_LP_RESOURCE_LIMIT")
    return {"numerator": str(v.numerator), "denominator": str(v.denominator)}


def dot(a, b):
    return sum((x * y for x, y in zip(a, b)), Q(0))


def interval(a):
    if type(a) is not list or len(a) != 2:
        raise Refusal("INVALID_INTERVAL")
    lo, hi = map(scalar, a)
    if lo > hi:
        raise Refusal("REVERSED_INTERVAL")
    return lo, hi


def keys(obj, required, optional=()):
    if type(obj) is not dict or not set(required) <= set(obj) <= set(required) | set(optional):
        raise Refusal("INVALID_KEYS")


def provenance(value):
    if type(value) is not str or not value.strip() or len(value) > 2048 or not value.isprintable():
        raise Refusal("MISSING_PROVENANCE")


def declared(value):
    if value is not True:
        raise Refusal("INDEPENDENCE_NOT_DECLARED")


class ExactLP:
    """Two-phase rational simplex on max c*x subject to A*x<=b and x>=0.

    Initial basis consists of slack variables; a shared artificial variable
    restores feasibility in Phase I. Bland's rule selects pivots. Every returned
    certificate is verified independently of the tableau before being emitted.
    """

    def __init__(self, A, b, c):
        self.A, self.b, self.c = A, b, c
        self.m, self.n = len(b), len(c)
        m, n = self.m, self.n
        self.B = [n + i for i in range(m)]
        self.N = list(range(n)) + [-1]
        self.D = [[Q(0) for _ in range(n + 2)] for _ in range(m + 2)]
        for i in range(m):
            self.D[i][:n] = list(map(Q, A[i]))
            self.D[i][n], self.D[i][n + 1] = Q(-1), Q(b[i])
        self.D[m][:n] = [-Q(t) for t in c]
        self.D[m + 1][n] = Q(1)
        self.count = 0

    def pivot(self, r, s):
        D = self.D
        p = D[r][s]
        if not p:
            raise AssertionError("ZERO_PIVOT")
        for i, row in enumerate(D):
            if i == r or not row[s]:
                continue
            f = row[s] / p
            for j in range(self.n + 2):
                if j != s:
                    row[j] -= D[r][j] * f
            row[s] = -f
        for j in range(self.n + 2):
            if j != s:
                D[r][j] /= p
        D[r][s] = 1 / p
        self.B[r], self.N[s] = self.N[s], self.B[r]
        self.count += 1
        if self.count > MAX_PIVOTS or any(
            max(v.numerator.bit_length(), v.denominator.bit_length()) > MAX_INTERMEDIATE_BITS
            for row in D for v in row
        ):
            raise Refusal("EXACT_LP_RESOURCE_LIMIT")

    def phase(self, first):
        D, m, n = self.D, self.m, self.n
        objective = m + int(first)
        while True:
            candidates = [
                j for j in range(n + 1)
                if D[objective][j] < 0 and (first or self.N[j] != -1)
            ]
            if not candidates:
                return True
            s = min(candidates, key=lambda j: self.N[j])
            eligible = [i for i in range(m) if D[i][s] > 0]
            if not eligible:
                return False
            r = min(eligible, key=lambda i: (D[i][-1] / D[i][s], self.B[i]))
            self.pivot(r, s)

    def dual(self, index):
        y = [Q(0)] * self.m
        for j, v in enumerate(self.N):
            if v >= self.n:
                y[v - self.n] = self.D[index][j]
        return y

    def solve(self):
        A, b, c, D, m, n = self.A, self.b, self.c, self.D, self.m, self.n
        r = min(range(m), key=lambda i: D[i][-1])
        if D[r][-1] < 0:
            self.pivot(r, n)
            if not self.phase(True):
                raise AssertionError("UNBOUNDED_PHASE_I")
            if D[m + 1][-1] < 0:
                y = self.dual(m + 1)
                verify_farkas(A, b, y)
                return {"status": "INFEASIBLE", "dual": y}
            if D[m + 1][-1] != 0:
                raise AssertionError("BAD_PHASE_I")
            if -1 in self.B:
                r = self.B.index(-1)
                candidates = [
                    j for j in range(n + 1) if self.N[j] != -1 and D[r][j]
                ]
                if candidates:
                    self.pivot(r, min(candidates, key=lambda j: self.N[j]))
        if not self.phase(False):
            # All admissible physical coordinates and TV slacks are bounded.
            # Never issue a certificate on internal unexpected unboundedness.
            raise Refusal("EXACT_LP_UNBOUNDED")
        x = [Q(0)] * n
        for i, v in enumerate(self.B):
            if 0 <= v < n:
                x[v] = D[i][-1]
        y = self.dual(m)
        value = D[m][-1]
        verify_optimum(A, b, c, x, y, value)
        return {"status": "OPTIMUM", "value": value, "primal": x, "dual": y}


def verify_farkas(A, b, y):
    if len(y) != len(b) or any(t < 0 for t in y):
        raise AssertionError("BAD_FARKAS_NONNEGATIVE")
    if any(dot(col, y) < 0 for col in zip(*A)) or dot(b, y) >= 0:
        raise AssertionError("BAD_FARKAS_INEQUALITY")


def verify_optimum(A, b, c, x, y, value):
    if len(x) != len(c) or len(y) != len(b):
        raise AssertionError("BAD_CERTIFICATE_DIMENSION")
    if any(t < 0 for t in x) or any(t < 0 for t in y):
        raise AssertionError("BAD_CERTIFICATE_NONNEGATIVE")
    if any(dot(row, x) > bound for row, bound in zip(A, b)):
        raise AssertionError("BAD_CERTIFICATE_PRIMAL")
    if any(dot(col, y) < coefficient for col, coefficient in zip(zip(*A), c)):
        raise AssertionError("BAD_CERTIFICATE_DUAL")
    if dot(c, x) != value or dot(b, y) != value:
        raise AssertionError("BAD_CERTIFICATE_OBJECTIVE")


def contract(packet, *, cutoff, include_problem=False):
    """Public opt-in standalone candidate. Declarations are never verified."""
    try:
        return _contract(packet, cutoff, include_problem)
    except Refusal as exc:
        return {
            "schema": "s111-c-joint-result-v1",
            "status": "REFUSED",
            "reason": str(exc),
            "physical_qualification": "NOT_ESTABLISHED",
        }


def _contract(p, cutoff, include_problem):
    if type(cutoff) is not int or not 1 <= cutoff <= 100_000:
        raise Refusal("INVALID_CUTOFF")
    if type(p) is not dict or type(p.get("available_at_exclusive")) is not int:
        raise Refusal("INVALID_AVAILABILITY")
    if not 1 <= p["available_at_exclusive"] <= cutoff:
        raise Refusal("PACKET_NOT_AVAILABLE_AT_CUTOFF")
    required = (
        "schema", "available_at_exclusive", "coordinate_definition",
        "coordinate_provenance", "value_definition", "value_provenance",
        "variation_bound", "variation_provenance", "variation_independence_declared",
        "observations", "queries", "constraints",
    )
    keys(p, required, ("lipschitz", "calibration"))
    if p["schema"] != "s111-c-joint-v1":
        raise Refusal("INVALID_SCHEMA")
    for k in ("coordinate_definition", "coordinate_provenance", "value_definition",
              "value_provenance", "variation_provenance"):
        provenance(p[k])
    declared(p["variation_independence_declared"])
    V = scalar(p["variation_bound"])
    if V < 0:
        raise Refusal("NEGATIVE_VARIATION")
    L = None
    if "lipschitz" in p:
        obj = p["lipschitz"]
        keys(obj, ("bound", "provenance", "independence_declared"))
        provenance(obj["provenance"])
        declared(obj["independence_declared"])
        L = scalar(obj["bound"])
        if L < 0:
            raise Refusal("NEGATIVE_LIPSCHITZ")
    calibration = "calibration" in p
    delta0 = delta1 = Q(0)
    if calibration:
        obj = p["calibration"]
        keys(obj, ("interval", "provenance", "independence_declared", "shared_loading_model_declared"))
        provenance(obj["provenance"])
        declared(obj["independence_declared"])
        declared(obj["shared_loading_model_declared"])
        delta0, delta1 = interval(obj["interval"])
    obs = p["observations"]
    queries = p["queries"]
    constraints = p["constraints"]
    if type(obs) is not list or not 2 <= len(obs) <= 12:
        raise Refusal("INVALID_OBSERVATION_COUNT")
    if type(queries) is not list or not 1 <= len(queries) <= 12:
        raise Refusal("INVALID_QUERY_COUNT")
    if type(constraints) is not list or not 0 <= len(constraints) <= 12:
        raise Refusal("INVALID_CONSTRAINT_COUNT")
    read = []
    for o in obs:
        keys(o, ("t", "reading_interval", "loading") if calibration else ("t", "reading_interval"))
        t, (lo, hi) = scalar(o["t"]), interval(o["reading_interval"])
        a = scalar(o["loading"]) if calibration else Q(0)
        if read and t <= read[-1][0]:
            raise Refusal("OBSERVATION_COORDINATES_NOT_STRICT")
        read.append((t, lo, hi, a))
    times = {o[0] for o in read}
    forms = []
    for tag, seq in (("query", queries), ("constraint", constraints)):
        for i, obj in enumerate(seq):
            keys(obj, ("name", "terms") if tag == "query" else ("name", "terms", "interval"))
            provenance(obj["name"])
            if type(obj["terms"]) is not list or not 1 <= len(obj["terms"]) <= MAX_POINTS:
                raise Refusal("INVALID_TERMS")
            terms = {}
            for term in obj["terms"]:
                keys(term, ("t", "coefficient"))
                t, a = scalar(term["t"]), scalar(term["coefficient"])
                if not read[0][0] <= t <= read[-1][0]:
                    raise Refusal("QUERY_OUTSIDE_SUPPORT")
                if t in terms:
                    raise Refusal("DUPLICATE_TERM")
                terms[t] = a
                times.add(t)
            bounds = interval(obj["interval"]) if tag == "constraint" else None
            forms.append((tag, i, obj["name"], terms, bounds))
    if len(times) > MAX_POINTS:
        raise Refusal("PARTITION_RESOURCE_LIMIT")
    times = sorted(times)
    K = len(times)
    # One anchor measurement gives an explicit uniform lower bound on every
    # true X under total variation V. No bound is estimated from data.
    _, lo, _, a = read[0]
    x0 = lo - max(a * delta0, a * delta1) - V
    n = K + int(calibration) + K - 1
    didx = K if calibration else None
    tidx = K + int(calibration)
    A, b = [], []

    def row(coefficients, bound):
        v = [Q(0)] * n
        for j, a in coefficients.items():
            v[j] = a
        A.append(v)
        b.append(Q(bound))

    for t, lo, hi, a in read:
        j = times.index(t)
        coeff = {j: Q(1)}
        if calibration:
            coeff[didx] = a
        shift = x0 + a * delta0
        row(coeff, hi - shift)
        row({i: -v for i, v in coeff.items()}, shift - lo)
    if calibration:
        row({didx: Q(1)}, delta1 - delta0)
    for j in range(K - 1):
        row({j + 1: Q(1), j: Q(-1), tidx + j: Q(-1)}, 0)
        row({j + 1: Q(-1), j: Q(1), tidx + j: Q(-1)}, 0)
        if L is not None:
            cap = L * (times[j + 1] - times[j])
            row({j + 1: Q(1), j: Q(-1)}, cap)
            row({j + 1: Q(-1), j: Q(1)}, cap)
    row({tidx + j: Q(1) for j in range(K - 1)}, V)
    objectives = []
    for tag, i, name, terms, bounds in forms:
        coeff = {times.index(t): a for t, a in terms.items()}
        shift = x0 * sum(terms.values())
        if tag == "constraint":
            lo, hi = bounds
            row(coeff, hi - shift)
            row({j: -v for j, v in coeff.items()}, shift - lo)
        else:
            c = [coeff.get(j, Q(0)) for j in range(n)]
            objectives.append((name, c, shift))

    def serial_certificate(cert):
        return {k: ([rat(t) for t in v] if isinstance(v, list) else rat(v) if isinstance(v, Q) else v)
                for k, v in cert.items()}

    result = {
        "schema": "s111-c-joint-result-v1",
        "status": "QUALIFIED_CONDITIONAL_ONLY",
        "physical_qualification": "NOT_ESTABLISHED",
        "joint_feasible_set_certified_conditionally": True,
        "all_extrema_simultaneously_attainable": "NOT_ASSERTED",
        "provenance_verified": False,
        "independence_verified": False,
        "calibration_model_verified": False,
        "coordinate_times": [rat(t) for t in times],
        "calibration_declared": calibration,
        "variable_layout": {
            "x_shift": rat(x0),
            "shifted_x_count": K,
            "shared_delta_index": didx,
            "delta_shift": rat(delta0),
            "variation_slack_start": tidx,
        },
    }
    if include_problem:
        result["lp_problem"] = {"A": [[rat(v) for v in r] for r in A], "b": [rat(v) for v in b]}
    first = ExactLP(A, b, [Q(0)] * n).solve()
    result["feasibility_certificate"] = serial_certificate(first)
    if first["status"] == "INFEASIBLE":
        result["status"] = "INFEASIBLE_CONDITIONAL"
        return result
    out = []
    for name, c, shift in objectives:
        lower = ExactLP(A, b, [-t for t in c]).solve()
        upper = ExactLP(A, b, c).solve()
        if lower["status"] != "OPTIMUM" or upper["status"] != "OPTIMUM":
            raise AssertionError("INCONSISTENT_LP_FEASIBILITY")
        lo, hi = shift - lower["value"], shift + upper["value"]
        sign = "STRICTLY_POSITIVE" if lo > 0 else "STRICTLY_NEGATIVE" if hi < 0 else "EXACT_ZERO" if lo == hi == 0 else "AMBIGUOUS"
        item = {"name": name, "bounds": [rat(lo), rat(hi)], "sign_at_zero": sign,
                "min_certificate": serial_certificate(lower),
                "max_certificate": serial_certificate(upper)}
        if include_problem:
            item["objective"] = [rat(t) for t in c]
            item["objective_shift"] = rat(shift)
        out.append(item)
    result["queries"] = out
    return result


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input")
    parser.add_argument("--cutoff", required=True, type=int)
    parser.add_argument("--include-problem", action="store_true")
    args = parser.parse_args()
    def strict(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate JSON key")
            result[key] = value
        return result
    with open(args.input, encoding="utf-8") as f:
        p = json.load(f, object_pairs_hook=strict, parse_constant=lambda _: (_ for _ in ()).throw(ValueError("Nonfinite JSON")))
    out = contract(p, cutoff=args.cutoff, include_problem=args.include_problem)
    print(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False))
    return 0 if out["status"] != "REFUSED" else 2


if __name__ == "__main__":
    sys.exit(main())
