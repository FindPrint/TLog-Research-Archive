# S110 — qualification C8 conditionnelle sur déclarations explicites.
# These reports never mutate estimators, the existing nulls, or T_log.


def _h8_observability_prepare(request, cutoff):
    """Evaluate external declarations separately; none is inferred from H8."""
    if "observability" not in request:
        return None
    if "cutoff" not in request:
        raise ValueError("observability requires an explicit exclusive cutoff")
    spec = request["observability"]
    _h8_keys(spec, {"schema"}, {"envelope", "reference", "atlas"}, "observability")
    if spec["schema"] != "tlog-h8-observability-v1" or len(spec) == 1:
        raise ValueError("observability requires schema tlog-h8-observability-v1 and at least one component")
    result = {
        "schema": "tlog-h8-observability-result-v1",
        "cutoff_exclusive": cutoff,
        "scope": "CONDITIONAL_EXTERNAL_DECLARATIONS_AND_DESCRIPTIVE_ATLAS_ONLY",
        "external_support_link_to_h8_verified": False,
        "independence_verified": False,
        "uncertainty_calibrated": False,
        "physical_qualification": "NOT_ESTABLISHED",
        "causal_inference": "NOT_ESTABLISHED",
        "prediction_validated": False,
        "reference_4_unchanged": True,
        "automatic_dimension_construction": False,
        "class_aggregation": "NONE",
    }
    if "envelope" in spec:
        result["envelope"] = _h8_c8_envelope(spec["envelope"], cutoff=cutoff)
    if "reference" in spec:
        result["reference"] = _h8_c8_reference(spec["reference"], cutoff=cutoff)
    # The atlas consumes only the final, existing H8 report.
    return result, ("atlas" in spec), spec.get("atlas")


def _h8_observability_attach(report, prepared):
    """Opt-in projection, leaving the historical report unchanged otherwise."""
    if prepared is not None:
        result, atlas_requested, atlas_spec = prepared
        report["observability"] = result
        if atlas_requested:
            result["atlas"] = _h8_response_atlas(report, atlas_spec)
    return report
