# S120: per-question logical lower/upper certificates, opt-in on the same catalog.
_S120_REQUIRED_GUARANTEES = (
    "finite_catalog_scope_complete_declared",
    "observation_bounds_valid_declared",
    "exact_rectangular_predictions_declared",
    "outer_envelopes_valid_declared",
    "joint_cartesian_feasibility_declared",
)


def _s120_certificate_contract(packet, frozen):
    """Strict declarations; no certificate claims their physical verification."""
    _h8_keys(packet, {"schema", "scope", "provenance", "scope_description",
                      *_S120_REQUIRED_GUARANTEES}, set(), "inverse certificate contract")
    if packet["schema"] != "tlog-finite-inverse-certificate-v1":
        raise ValueError("inverse certificate schema mismatch")
    if packet["scope"] != "DECLARED_FINITE_RECTANGULAR_CATALOG_ONLY":
        raise ValueError("inverse certificate scope mismatch")
    declarations = {key: _s117_bool(packet[key], key) for key in _S120_REQUIRED_GUARANTEES}
    blocked = [key for key, value in declarations.items() if not value]
    if not frozen:
        blocked.append("catalog_freeze_not_declared")
    return {
        "schema": packet["schema"], "scope": packet["scope"],
        "provenance": _s117_text(packet["provenance"], "certificate provenance"),
        "scope_description": _s117_text(packet["scope_description"], "certificate scope description"),
        "declarations": declarations,
        "blocking_declarations": sorted(blocked),
        "declarations_independently_verified": False,
        "joint_physical_feasibility_verified": False,
        "physical_catalog_complete_verified": False,
        "logical_scope": (
            "Image of a finite exact rectangular compatibility set E with declared L subset E subset U; "
            "no undocumented joint nuisance constraints; conditional on all caller declarations"),
        "support_policy": (
            "Legacy operational support abstention remains; logical projection can be unique before full refinement"),
        "joint_labels": (
            "Each catalog.hypotheses entry has the joint declared label tuple; view id sets and "
            "question label_members refer to those same hypothesis ids. Marginal labels are not a Cartesian product."),
        "physical_certification": False, "causal_inference": "NOT_ESTABLISHED",
    }


def _s120_coordinate_evidence(observed, prediction, kind, declarations):
    """A safe disjunction needs a valid outer/marginal bound; existence needs an exact joint contract."""
    meta, bound = prediction
    if not declarations["observation_bounds_valid_declared"]:
        return "OBSERVATION_GUARANTEE_UNRESOLVED"
    fidelity = meta["fidelity"]
    if fidelity == "fast_outer_envelope":
        if not declarations["outer_envelopes_valid_declared"]:
            return "OUTER_ENVELOPE_GUARANTEE_UNRESOLVED"
        return ("OUTER_ENVELOPE_OVERLAP_UNRESOLVED"
                if _s117_overlap(observed, bound, kind) else "DISJOINT")
    if fidelity == "robust_exact":
        if not declarations["exact_rectangular_predictions_declared"]:
            return "ROBUST_BOUND_GUARANTEE_UNRESOLVED"
        if not _s117_overlap(observed, bound, kind):
            return "DISJOINT"
        if not declarations["joint_cartesian_feasibility_declared"]:
            return "JOINT_FEASIBILITY_UNRESOLVED"
        return "OVERLAP"
    # Packet parser requires unexamined to be not_established.
    raise RuntimeError("inverse certificate evidence: unexpected fidelity")


def _s120_project_certificate(lower, upper, has_witness, blocked):
    """Five exhaustive logical cases for an image of L ⊆ E ⊆ U."""
    if not lower <= upper or bool(lower) != bool(has_witness):
        raise RuntimeError("inverse certificate projection inclusion invariant")
    answer = None
    if blocked:
        status = "ABSTAIN_UNVALIDATED_DECLARATIONS"
    elif not upper:
        status = "CONDITIONAL_CATALOG_REFUTED"
    elif len(lower) >= 2:
        status = "CONDITIONAL_PROVEN_LABEL_AMBIGUITY"
    elif has_witness and len(upper) == 1:
        status = "CONDITIONAL_UNIQUE_LABEL"
        answer = sorted(upper)[0]
    elif not has_witness:
        status = "NO_EXACT_COMPATIBILITY_WITNESS"
    else:
        status = "CONDITIONAL_LABEL_UNDETERMINED"
    return {
        "status": status, "answer": answer,
        "lower_labels": sorted(lower), "upper_labels": sorted(upper),
        "has_robust_compatible_witness": bool(has_witness),
        "conditional_on_declared_finite_rectangular_scope": True,
        "logical_certificate_enabled": not blocked,
        "physical_certification": False, "causal_certification": False,
        "posterior_probability": None,
    }
