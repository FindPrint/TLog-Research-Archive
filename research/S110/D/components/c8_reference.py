def _h8_c8_ref_keys(obj, required, optional, label):
    """Reject missing or unknown fields without quoting untrusted values."""
    if type(obj) is not dict:
        raise ValueError(label + ": object required")
    if not required <= set(obj) or set(obj) - required - optional:
        raise ValueError(label + ": unexpected or missing field")


def _h8_c8_ref_text(value, label):
    """Document a user declaration, not a physically verified assertion."""
    if type(value) is not str or not value.strip() or len(value) > 1024:
        raise ValueError(label + ": nonempty text of at most 1024 characters required")
    return value.strip()


def _h8_c8_ref_rational(value, label):
    """Decode exact declared numbers; never silently round a binary float."""
    from fractions import Fraction
    import re

    if type(value) is int:
        if value.bit_length() > 1024:
            raise ValueError(label + ": integer exceeds 1024-bit limit")
        return Fraction(value)
    if type(value) is not str or not 1 <= len(value) <= 256:
        raise ValueError(label + ": exact integer or decimal/fraction string required")
    if re.fullmatch(r"-?[0-9]+(?:\.[0-9]+|/[1-9][0-9]*)?", value) is None:
        raise ValueError(label + ": invalid exact decimal/fraction syntax")
    return Fraction(value)


def _h8_c8_ref_packet(obj, label, anchor=False):
    required = {
        "kind", "estimand", "unit", "provenance",
        "bound_status", "available_at_exclusive",
    }
    if anchor:
        required.add("independence_declared")
    _h8_c8_ref_keys(obj, required, {"lower", "upper"}, label)
    if type(obj["kind"]) is not str or obj["kind"] not in ("dimension", "log_scale_exponent"):
        raise ValueError(label + ": unsupported quantity kind")
    status = obj["bound_status"]
    if type(status) is not str or status not in (
        "declared_external_bound", "not_established"
    ):
        raise ValueError(label + ": unsupported bound status")
    if anchor and type(obj["independence_declared"]) is not bool:
        raise ValueError(label + ": explicit boolean independence declaration required")
    record = {
        "kind": obj["kind"],
        "estimand": _h8_c8_ref_text(obj["estimand"], label + ".estimand"),
        "unit": _h8_c8_ref_text(obj["unit"], label + ".unit"),
        "provenance": _h8_c8_ref_text(obj["provenance"], label + ".provenance"),
        "bound_status": status,
        "available_at_exclusive": obj["available_at_exclusive"],
        "bounds": None,
    }
    if anchor:
        record["independence_declared"] = obj["independence_declared"]
    if status == "not_established":
        if "lower" in obj or "upper" in obj:
            raise ValueError(label + ": unqualified bounds must not be supplied")
        return record, None
    if not {"lower", "upper"} <= set(obj):
        raise ValueError(label + ": both exact bounds are required")
    lo = _h8_c8_ref_rational(obj["lower"], label + ".lower")
    hi = _h8_c8_ref_rational(obj["upper"], label + ".upper")
    if lo > hi:
        raise ValueError(label + ": lower bound exceeds upper bound")
    if obj["kind"] == "dimension" and lo < 0:
        raise ValueError(label + ": dimension bounds must be nonnegative")
    record["bounds"] = [str(lo), str(hi)]
    return record, (lo, hi)


def _h8_c8_ref_interval(lo, hi):
    """Exact conditional sign of a slope difference, not of a physical regime."""
    if lo > hi:
        raise ValueError("reference interval: inverted bounds")
    if lo > 0:
        sign = "POSITIVE"
        reverse = "NEGATIVE"
    elif hi < 0:
        sign = "NEGATIVE"
        reverse = "POSITIVE"
    elif lo == hi == 0:
        sign = reverse = "ZERO"
    else:
        sign = reverse = "INDETERMINATE"
    return {
        "slope_interval": [str(lo), str(hi)],
        "sign_if_log_scale_positive": sign,
        "sign_if_log_scale_negative": reverse,
        "sign_if_log_scale_zero": "ZERO",
        "status": "CONDITIONAL_ON_DECLARED_BOUNDS",
    }


def _h8_c8_reference(request, *, cutoff):
    """Qualify a declared comparison of references, never fit a new reference.

    For a declared model with free coefficient on ell = ln(b/b0), the use
    of T_R = (D-R)*ell produces an exact reparameterization of all R. At
    fixed ell, a free intercept likewise absorbs R. This is a statement about
    the declared model, not a physical or statistical test on data.

    Exact dimensionless intervals supplied by separate external declarations
    yield sharp conditional bounds for D-R. They are not verified confidence
    intervals, nor does a sign certify the dynamics of a physical system.
    """
    if type(cutoff) is not int or not 1 <= cutoff <= 100_000:
        raise ValueError("reference: cutoff must be an integer from 1 to 100000")
    _h8_c8_ref_keys(
        request,
        {"schema", "model_structure", "model_provenance"},
        {"dimension", "anchor"},
        "reference",
    )
    if type(request["schema"]) is not str or request["schema"] != "tlog-h8-reference-identifiability-v1":
        raise ValueError("reference: schema tlog-h8-reference-identifiability-v1 required")
    candidates = (2, 3, 4, 5, 6)
    out = {
        "schema": "tlog-h8-reference-identifiability-result-v1",
        "status": "REFUSED",
        "reasons": [],
        "cutoff_exclusive": cutoff,
        "historical_reference": {
            "value": 4,
            "status": "HYPOTHESIS_NOT_UNIVERSAL",
        },
        "reference_4_unchanged": True,
        "automatic_substitution_of_4": False,
        "automatic_calibration_on_target": False,
        "physical_qualification": "NOT_ESTABLISHED",
        "prediction_validated": False,
        "causal_inference": "NOT_ESTABLISHED",
        "C7": {"status": "NO_STATISTICAL_NULL_TEST", "p_value": None},
        "C8": {
            "qualification": "DECLARATIONS_ONLY",
            "external_availability_verified": False,
            "independence_verified": False,
            "bounds_verified": False,
            "dimension_verified": False,
            "model_structure_verified": False,
            "unit_conversion_performed": False,
        },
        "alias": {"status": "NOT_EVALUATED"},
        "dimension": None,
        "anchor": None,
        "fixed_reference_comparisons": [
            {"reference": r, "status": "NOT_EVALUATED"} for r in candidates
        ],
        "independent_calibration": {"status": "NOT_EVALUATED"},
        "arithmetic": "EXACT_RATIONAL_DECLARATIONS_ONLY",
    }

    # Check availability metadata before even parsing numerical declarations.
    # An unavailable packet cannot be used to certify any result or disclosed
    # through an error message; process neither packet if either is future.
    faulty_availability = False
    future = False
    for label in ("dimension", "anchor"):
        if label not in request:
            continue
        obj = request[label]
        if type(obj) is not dict:
            faulty_availability = True
            continue
        at = obj.get("available_at_exclusive")
        if type(at) is not int or at < 1:
            faulty_availability = True
        elif at > cutoff:
            future = True
    if future:
        out["reasons"].append("EXTERNAL_AVAILABILITY_OUTSIDE_DECLARED_PAST")
        return out
    if faulty_availability:
        raise ValueError("reference: each packet requires a positive integer availability")

    structure = request["model_structure"]
    model_provenance = _h8_c8_ref_text(request["model_provenance"], "model_provenance")
    if type(structure) is not str or structure not in (
        "free_log_scale_coefficient", "fixed_scale_free_intercept",
        "fixed_log_scale_coefficient", "unspecified",
    ):
        raise ValueError("reference: unknown model structure")
    alias = {
        "declared_model_structure": structure,
        "model_provenance": model_provenance,
        "status": "REFERENCE_IDENTIFIABILITY_NOT_ESTABLISHED",
        "physical_identification": "NOT_ESTABLISHED",
    }
    if structure == "free_log_scale_coefficient":
        alias.update(
            status="REFERENCE_NON_IDENTIFIABLE",
            scope="DECLARED_UNRESTRICTED_ADDITIVE_MODEL_ONLY",
            identity="a*T_R+c*ell = a*T_Rprime+(c+a*(Rprime-R))*ell",
            ell_definition="ln(b/b0)",
            all_real_references_aliased=True,
        )
    elif structure == "fixed_scale_free_intercept":
        alias.update(
            status="REFERENCE_NON_IDENTIFIABLE",
            scope="DECLARED_FIXED_ELL_FREE_INTERCEPT_MODEL_ONLY",
            identity="a*T_R+k = a*T_Rprime+(k+a*(Rprime-R)*ell)",
            ell_definition="same constant ln(b/b0) for all rows",
            all_real_references_aliased=True,
        )
    else:
        alias["all_real_references_aliased"] = None
        alias["scope"] = "NO_IDENTIFIABILITY_THEOREM_FOR_OTHER_MODELS"
    out["alias"] = alias
    if alias["status"] == "REFERENCE_NON_IDENTIFIABLE":
        out["status"] = "SYMBOLIC_ONLY"

    dbounds = abounds = None
    if "dimension" in request:
        out["dimension"], dbounds = _h8_c8_ref_packet(
            request["dimension"], "dimension"
        )
    if "anchor" in request:
        out["anchor"], abounds = _h8_c8_ref_packet(
            request["anchor"], "anchor", anchor=True
        )

    reasons = []
    if dbounds is None:
        reasons.append("DIMENSION_EXTERNAL_BOUND_NOT_DECLARED")
    elif out["dimension"]["unit"] != "dimensionless":
        reasons.append("DIMENSION_UNIT_INCOMPATIBLE")
    else:
        dlo, dhi = dbounds
        out["fixed_reference_comparisons"] = [
            {
                "reference": r,
                **_h8_c8_ref_interval(dlo-r, dhi-r),
                "reference_status": "HYPOTHETICAL_FIXED_REFERENCE_NOT_CERTIFIED",
            } for r in candidates
        ]
        out["status"] = "AVAILABLE_CONDITIONAL_FIXED_REFERENCES_ONLY"

    if abounds is None:
        reasons.append("ANCHOR_EXTERNAL_BOUND_NOT_DECLARED")
    else:
        # Check the anchor independently of the dimension's availability.
        if not out["anchor"]["independence_declared"]:
            reasons.append("ANCHOR_INDEPENDENCE_NOT_DECLARED")
        if out["anchor"]["unit"] != "dimensionless":
            reasons.append("ANCHOR_UNIT_INCOMPATIBLE")

    if out["dimension"] is not None and out["anchor"] is not None:
        dimension, anchor = out["dimension"], out["anchor"]
        if dimension["provenance"] == anchor["provenance"]:
            reasons.append("ANCHOR_PROVENANCE_NOT_DISTINCT")
        if dimension["kind"] != anchor["kind"]:
            reasons.append("ANCHOR_QUANTITY_KIND_MISMATCH")
        if dimension["estimand"] != anchor["estimand"]:
            reasons.append("ANCHOR_ESTIMAND_MISMATCH")
        if dimension["unit"] != anchor["unit"]:
            reasons.append("ANCHOR_DIMENSION_UNIT_MISMATCH")

    if reasons:
        out["reasons"] = reasons
        out["independent_calibration"] = {"status": "REFUSED", "reasons": list(reasons)}
        return out

    dlo, dhi = dbounds
    rlo, rhi = abounds
    intersections = [r for r in candidates if rlo <= r <= rhi]
    match_status = {
        0: "NO_INTEGER_CANDIDATE_COMPATIBLE",
        1: "ONE_INTEGER_CANDIDATE_COMPATIBLE",
    }.get(len(intersections), "MULTIPLE_INTEGER_CANDIDATES_COMPATIBLE")
    out["independent_calibration"] = {
        **_h8_c8_ref_interval(dlo-rhi, dhi-rlo),
        "candidate_intersections": intersections,
        "candidate_intersection_status": match_status,
        "anchor_interval": [str(rlo), str(rhi)],
        "assumptions": [
            "DECLARED_BOUNDS_ARE_VALID",
            "SHARED_DIMENSIONLESS_ESTIMAND_IS_COMPARABLE",
            "EXTERNAL_ANCHOR_IS_INDEPENDENT_AS_DECLARED",
        ],
        "anchor_selected": None,
        "automatic_substitution_of_4": False,
        "scope": "CARTESIAN_BOUND_SIGN_ONLY_NO_PHYSICAL_CERTIFICATION",
    }
    out["status"] = "AVAILABLE_CONDITIONAL"
    return out
