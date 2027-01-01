# Exact finite-scale C8 envelope (S110-A; conditional theorem, not a new estimator)
def _h8_c8_exact_scalar(value):
    """Parse a declared finite scalar without an implicit binary rounding.

    JSON integer and float objects are interpreted as their exact decoded
    values; a decimal literal string represents its exact decimal value.
    The bounded grammar deliberately excludes arbitrary rational expressions,
    Boolean values and nonfinite spellings.
    """
    import math
    import re
    from fractions import Fraction

    if type(value) is int:
        if value.bit_length() > 4096:
            raise ValueError("DECLARED_SCALAR_SIZE_LIMIT")
        result = Fraction(value)
    elif type(value) is float:
        if not math.isfinite(value):
            raise ValueError("NONFINITE_DECLARED_SCALAR")
        result = Fraction.from_float(value)
    elif type(value) is str:
        if len(value) > 512:
            raise ValueError("DECLARED_SCALAR_SIZE_LIMIT")
        match = re.fullmatch(
            r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE]([+-]?[0-9]{1,4}))?",
            value,
        )
        if match is None:
            raise ValueError("INVALID_EXACT_DECIMAL_LITERAL")
        if match.group(1) and abs(int(match.group(1))) > 1000:
            raise ValueError("DECLARED_SCALAR_SIZE_LIMIT")
        result = Fraction(value)
    else:
        raise ValueError("INVALID_DECLARED_SCALAR_TYPE")
    if max(result.numerator.bit_length(), result.denominator.bit_length()) > 4096:
        raise ValueError("DECLARED_SCALAR_SIZE_LIMIT")
    return result


def _h8_c8_ratio(value):
    """Losslessly encode a rational in portable JSON, without floating point."""
    return {"numerator": str(value.numerator), "denominator": str(value.denominator)}


def _h8_c8_sign(lo, hi):
    """Sign across the entire closed interval, never its midpoint."""
    if lo > 0:
        return "STRICTLY_POSITIVE"
    if hi < 0:
        return "STRICTLY_NEGATIVE"
    if lo == hi == 0:
        return "EXACT_ZERO"
    return "AMBIGUOUS"


def _h8_c8_envelope(request, *, cutoff):
    """S109-A identification interval for exact externally declared knots.

    On the declared log-scale coordinate t, assume X has the precise nodal
    values and total variation <= V; optionally also assume X is L-Lipschitz.
    The result is a marginal exact feasible interval for each requested t,
    not a confidence interval, physical verification, or joint trajectory.
    Bounds and past availability are user declarations, never estimated
    from these same knots, estimator fields, sample counts or windows.
    """
    from bisect import bisect_left
    from fractions import Fraction

    schema = "tlog-h8-c8-envelope-v1"
    out = {
        "schema": "tlog-h8-c8-envelope-result-v1",
        "status": "REFUSED",
        "reasons": [],
        "declarations": None,
        "points": [],
        "queries": [],
        "minimum_variation": None,
        "declared_variation_bound": None,
        "declared_lipschitz_bound": None,
        "net_tension": None,
        "joint_extrema_certified": False,
        "C7": {"status": "NOT_CALIBRATED_DECLARED_ENVELOPE", "p_value": None},
        "C8": {
            "qualification": "REFUSED",
            "external_availability_verified": False,
            "independence_verified": False,
            "physical_bounds_verified": False,
            "uncertainty_calibrated": False,
            "node_exactness_verified": False,
            "physical_scale_verified": False,
        },
        "reference_4_unchanged": True,
        "automatic_dimension_construction": False,
        "class_aggregation": "NONE",
        "physical_qualification": "NOT_ESTABLISHED",
        "causal_inference": "NOT_ESTABLISHED",
        "prediction_validated": False,
    }

    def refuse(reason):
        out["reasons"].append(reason)
        return out

    if type(request) is not dict:
        return refuse("ENVELOPE_OBJECT_REQUIRED")
    required = {
        "schema", "available_at_exclusive", "coordinate_definition",
        "coordinate_provenance", "value_definition", "value_provenance",
        "variation_bound", "variation_provenance",
        "variation_independence_declared", "points", "queries",
    }
    lip_keys = {"lipschitz_bound", "lipschitz_provenance", "lipschitz_independence_declared"}
    if any(type(key) is not str for key in request):
        return refuse("INVALID_ENVELOPE_DECLARATION_KEYS")
    if type(request.get("schema")) is not str or request["schema"] != schema:
        return refuse("INVALID_ENVELOPE_SCHEMA")
    # Check the whole external packet's availability before reading/echoing any
    # future fields or values. This checks consistency, not a real clock.
    available = request.get("available_at_exclusive")
    if (type(cutoff) is not int or not 1 <= cutoff <= 100_000 or
            type(available) is not int or not 1 <= available <= cutoff):
        return refuse("EXTERNAL_AVAILABILITY_OUTSIDE_DECLARED_PAST")
    keys = set(request)
    if not required <= keys or keys - required - lip_keys:
        return refuse("INVALID_ENVELOPE_DECLARATION_KEYS")
    if (keys & lip_keys) not in (set(), lip_keys):
        return refuse("INCOMPLETE_LIPSCHITZ_DECLARATION")
    if request["variation_independence_declared"] is not True:
        return refuse("VARIATION_BOUND_INDEPENDENCE_NOT_DECLARED")
    has_lip = lip_keys <= keys
    if has_lip and request["lipschitz_independence_declared"] is not True:
        return refuse("LIPSCHITZ_BOUND_INDEPENDENCE_NOT_DECLARED")

    # Require readable source descriptions, but do not interpret or validate
    # their truth. No control characters or unbounded user text in output.
    provenance_fields = [
        "coordinate_definition", "coordinate_provenance", "value_definition",
        "value_provenance", "variation_provenance",
    ]
    if has_lip:
        provenance_fields.append("lipschitz_provenance")
    for name in provenance_fields:
        value = request[name]
        if (type(value) is not str or not value.strip() or len(value) > 2048
                or not value.isprintable()):
            return refuse("INVALID_ENVELOPE_PROVENANCE")

    nodes = request["points"]
    probes = request["queries"]
    if type(nodes) is not list or not 2 <= len(nodes) <= 128:
        return refuse("TWO_TO_128_EXACT_NODES_REQUIRED")
    if type(probes) is not list or not 1 <= len(probes) <= 128:
        return refuse("ONE_TO_128_QUERIES_REQUIRED")
    for node in nodes:
        if (type(node) is not dict or any(type(key) is not str for key in node)
                or set(node) != {"t", "x"}):
            # The theorem for uncertain node intervals is not implemented by
            # this entry point. Do not replace them by midpoints.
            return refuse("EXACT_NODES_ONLY_INTERVAL_NODES_UNSUPPORTED")
    for probe in probes:
        if (type(probe) is not dict or any(type(key) is not str for key in probe)
                or set(probe) != {"t", "threshold"}):
            return refuse("INVALID_ENVELOPE_QUERY_KEYS")
    try:
        times = [_h8_c8_exact_scalar(node["t"]) for node in nodes]
        values = [_h8_c8_exact_scalar(node["x"]) for node in nodes]
        variation = _h8_c8_exact_scalar(request["variation_bound"])
        lipschitz = _h8_c8_exact_scalar(request["lipschitz_bound"]) if has_lip else None
        queries = [
            (_h8_c8_exact_scalar(probe["t"]), _h8_c8_exact_scalar(probe["threshold"]))
            for probe in probes
        ]
    except ValueError as exc:
        return refuse(str(exc))
    if any(b <= a for a, b in zip(times, times[1:])):
        return refuse("LOG_COORDINATES_NOT_STRICTLY_INCREASING")
    if variation < 0 or (lipschitz is not None and lipschitz < 0):
        return refuse("NEGATIVE_DECLARED_BOUND")
    if any(t < times[0] or t > times[-1] for t, _ in queries):
        return refuse("QUERY_OUTSIDE_CLOSED_NODAL_SUPPORT")
    minimum = sum((abs(b - a) for a, b in zip(values, values[1:])), Fraction(0))
    if variation < minimum:
        return refuse("VARIATION_BOUND_BELOW_OBSERVED_MINIMUM")
    if lipschitz is not None and any(
        abs(b - a) > lipschitz * (v - u)
        for a, b, u, v in zip(values, values[1:], times, times[1:])
    ):
        return refuse("LIPSCHITZ_BOUND_INCOMPATIBLE_WITH_NODES")

    slack = (variation - minimum) / 2
    rows = []
    for t, threshold in queries:
        right = bisect_left(times, t)
        if t == times[right]:
            lo = hi = values[right]
            kind = "EXACT_DECLARED_KNOT"
            local_tensions = None
        else:
            left = right - 1
            a, b = values[left], values[right]
            lo = min(a, b) - slack
            hi = max(a, b) + slack
            if lipschitz is not None:
                dl, dr = t - times[left], times[right] - t
                lo = max(lo, a - lipschitz * dl, b - lipschitz * dr)
                hi = min(hi, a + lipschitz * dl, b + lipschitz * dr)
            kind = "INTERIOR_FEASIBLE_ENVELOPE"
            local_tensions = {
                "left_to_query": {"bounds": [_h8_c8_ratio(lo - a), _h8_c8_ratio(hi - a)],
                                  "sign": _h8_c8_sign(lo - a, hi - a)},
                "query_to_right": {"bounds": [_h8_c8_ratio(b - hi), _h8_c8_ratio(b - lo)],
                                   "sign": _h8_c8_sign(b - hi, b - lo)},
            }
        # Feasibility checks on nodes imply lo <= hi; never sort/repair a failed
        # bound, and never display any already computed row if this fails.
        if lo > hi:
            return refuse("INCONSISTENT_ENVELOPE")
        rows.append({
            "t": _h8_c8_ratio(t),
            "threshold": _h8_c8_ratio(threshold),
            "bounds": [_h8_c8_ratio(lo), _h8_c8_ratio(hi)],
            "kind": kind,
            "threshold_sign": _h8_c8_sign(lo - threshold, hi - threshold),
            "from_first": {
                "bounds": [_h8_c8_ratio(lo - values[0]), _h8_c8_ratio(hi - values[0])],
                "sign": _h8_c8_sign(lo - values[0], hi - values[0]),
            },
            "to_last": {
                "bounds": [_h8_c8_ratio(values[-1] - hi), _h8_c8_ratio(values[-1] - lo)],
                "sign": _h8_c8_sign(values[-1] - hi, values[-1] - lo),
            },
            "local_tensions": local_tensions,
        })
    net = values[-1] - values[0]
    out.update({
        "status": "QUALIFIED_CONDITIONAL_ONLY",
        "declarations": {
            **{name: request[name] for name in provenance_fields},
            "available_at_exclusive": available,
            "variation_independence_declared": True,
            "lipschitz_independence_declared": True if has_lip else None,
            "coordinate_kind": "EXTERNALLY_DECLARED_LOG_SCALE",
            "value_kind": "EXTERNALLY_DECLARED_EXACT_RELATIVE_LOG_OBSERVABLE",
            "scope": "MARGINAL_EXACT_FEASIBILITY_UNDER_DECLARED_BOUNDS",
        },
        "points": [{"t": _h8_c8_ratio(t), "x": _h8_c8_ratio(x)}
                   for t, x in zip(times, values)],
        "queries": rows,
        "minimum_variation": _h8_c8_ratio(minimum),
        "declared_variation_bound": _h8_c8_ratio(variation),
        "declared_lipschitz_bound": _h8_c8_ratio(lipschitz) if has_lip else None,
        "net_tension": {"value": _h8_c8_ratio(net), "sign": _h8_c8_sign(net, net)},
    })
    out["C8"]["qualification"] = "DECLARED_CONDITIONAL_MATHEMATICAL_ONLY"
    return out
