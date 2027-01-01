def _s116_embedding_dimension_check(name, value, status, contract, known_support):
    """C8 diagnostic: compare a local intrinsic estimate to the actual cloud's m.

    Intrinsic dimension of a set in R^m cannot exceed its ambient dimension,
    but a finite-scale statistical estimator can. This comparison tests only
    the represented numerical estimate; it is neither an uncertainty test
    nor a test of the local sampling model. F3 can discard unusable columns:
    the constructed embedding coordinate count remains an upper bound, not
    the effective rank, nor a physical/spatial dimension measurement.
    """
    applicable = (name in ("TwoNN", "LevinaBickel") and
                  contract.get("quantity_type") == "conditional_local_intrinsic_dimension")
    m = known_support.get("m") if isinstance(known_support, dict) else None
    valid_m = type(m) is int and m >= 1
    out = {
        "status": "NOT_APPLICABLE_ESTIMAND" if not applicable else "NOT_ASSESSED",
        "ambient_dimension": m if applicable and valid_m else None,
        "basis": "CONSTRUCTED_EMBEDDING_COORDINATE_COUNT_NOT_EFFECTIVE_RANK",
        "excess": None,
        "numerical_bound_conflict": None,
        "comparison_tolerance": "NONE_STRICT_REPRESENTED_VALUES",
        "value_clipped": False,
        "historical_status_changed": False,
        "uncertainty_calibrated": False,
        "physical_qualification": "NOT_ESTABLISHED",
    }
    if not applicable:
        return out
    # No inference from a missing estimate, rejected preflight, or missing
    # geometry. Bool is excluded even though it subclasses int in Python.
    if (not status.startswith("AVAILABLE") or isinstance(value, (bool, np.bool_))
            or not isinstance(value, (float, int, np.floating, np.integer))
            or not math.isfinite(float(value))):
        out["status"] = "NOT_ASSESSED_VALUE_UNAVAILABLE"
        return out
    if not valid_m:
        out["status"] = "NOT_ASSESSED_EMBEDDING_SUPPORT_UNAVAILABLE"
        return out
    # If the underlying detail exports its own ambient count, it must agree.
    detail = known_support.get("qualification")
    if isinstance(detail, dict) and "ambient_dimension" in detail:
        if type(detail["ambient_dimension"]) is not int or detail["ambient_dimension"] != m:
            out.update(status="NOT_ASSESSED_INCONSISTENT_EMBEDDING_SUPPORT",
                       ambient_dimension=None)
            return out
    d = float(value)
    out["numerical_bound_conflict"] = d > m
    if d > m:
        out["status"] = "ABOVE_EMBEDDING_AMBIENT_BOUND"
        out["excess"] = d - m
    elif d == m:
        out["status"] = "EQUAL_EMBEDDING_AMBIENT_BOUND"
        out["excess"] = 0.0
    else:
        out["status"] = "BELOW_EMBEDDING_AMBIENT_BOUND"
        out["excess"] = 0.0
    return out
