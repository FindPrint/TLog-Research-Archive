def _h8_observability_selftest():
    """Exercise the S110 opt-in from H8, not an external scientific fixture."""
    import copy
    import xml.etree.ElementTree as ET

    checks = {}
    n = 96
    rng = np.random.default_rng(11035)
    x = rng.normal(size=n).tolist()
    request = {
        "schema": "tlog-h8-v1", "values": x, "axis": list(range(n)),
        "axis_kind": "time", "axis_unit": "s", "value_unit": "V",
        "order": "ordered", "windows": [
            {"name": "micro", "start": 48, "stop": n},
            {"name": "macro", "start": 0, "stop": n},
        ],
        "backend": "f3", "source": "software fixture",
        "expected_step": 1, "clock_provenance": "declared fixture",
        "cutoff": n,
    }
    envelope = {
        "schema": "tlog-h8-c8-envelope-v1", "available_at_exclusive": n,
        "coordinate_definition": "external ln(b/b0)",
        "coordinate_provenance": "fixture scale",
        "value_definition": "exact external relative log",
        "value_provenance": "fixture observables",
        "variation_bound": "5", "variation_provenance": "external fixture V",
        "variation_independence_declared": True,
        "lipschitz_bound": "2", "lipschitz_provenance": "external fixture L",
        "lipschitz_independence_declared": True,
        "points": [{"t": 0, "x": 0}, {"t": 2, "x": 2}, {"t": 4, "x": 1}],
        "queries": [{"t": 1, "threshold": 3}, {"t": 3, "threshold": 1}],
    }
    dimension = {
        "kind": "dimension", "estimand": "declared geometry",
        "unit": "dimensionless", "provenance": "fixture A",
        "bound_status": "declared_external_bound",
        "lower": "3.8", "upper": "4.2", "available_at_exclusive": n,
    }
    reference = {
        "schema": "tlog-h8-reference-identifiability-v1",
        "model_structure": "free_log_scale_coefficient",
        "model_provenance": "declared symbolic model",
        "dimension": dimension,
        "anchor": {**dimension, "provenance": "fixture B",
                   "lower": "4.8", "upper": "5.2",
                   "independence_declared": True},
    }
    atlas = {"schema": "tlog-h8-response-atlas-v1"}
    spec = {"schema": "tlog-h8-observability-v1", "envelope": envelope,
            "reference": reference, "atlas": atlas}
    baseline = h8_analyze(request)
    result = h8_analyze({**request, "observability": spec})
    obs = result["observability"]
    checks["noopt_unchanged"] = baseline == {
        k: v for k, v in result.items() if k != "observability"}
    checks["envelope_exact_marginal"] = (
        obs["envelope"]["status"] == "QUALIFIED_CONDITIONAL_ONLY"
        and obs["envelope"]["queries"][0]["bounds"] == [
            {"numerator": "0", "denominator": "1"},
            {"numerator": "2", "denominator": "1"}]
        and obs["envelope"]["queries"][0]["threshold_sign"] == "STRICTLY_NEGATIVE"
        and not obs["envelope"]["joint_extrema_certified"])
    checks["reference_alias_and_exact_bounds"] = (
        obs["reference"]["alias"]["status"] == "REFERENCE_NON_IDENTIFIABLE"
        and obs["reference"]["independent_calibration"]["slope_interval"] == ["-7/5", "-3/5"]
        and obs["reference"]["independent_calibration"]["candidate_intersections"] == [5]
        and obs["reference"]["historical_reference"]["value"] == 4)
    checks["no_common_reference_substitution"] = (
        result["references"]["historical_reference"]["value"] == 4
        and obs["reference_4_unchanged"] and not obs["automatic_dimension_construction"]
        and not obs["independence_verified"])
    checks["atlas_present_descriptive"] = (
        isinstance(obs["atlas"], dict) and obs["atlas"].get("schema") is not None
        and obs["physical_qualification"] == "NOT_ESTABLISHED")
    snapshot = json.dumps(clean_json(result), sort_keys=True, allow_nan=False)
    pages = _h8_svg_pages(result)
    normal = _h8_svg_pages(baseline)
    checks["svg_additive_read_only"] = (
        set(normal) < set(pages) and all(normal[k] == pages[k] for k in normal)
        and pages == _h8_svg_pages(result)
        and all(ET.fromstring(raw).tag.endswith("svg") for raw in pages.values())
        and snapshot == json.dumps(clean_json(result), sort_keys=True, allow_nan=False))
    suffix = {**request, "values": x+["invalid future"],
              "axis": request["axis"]+[None], "observability": spec}
    checks["suffix_not_used"] = h8_analyze(suffix) == result

    future = copy.deepcopy(spec)
    future["envelope"].update(available_at_exclusive=n+1,
                              points="PRIVATE_FUTURE_DECLARATION")
    future["reference"]["dimension"].update(
        available_at_exclusive=n+1, lower="PRIVATE_FUTURE_DIMENSION")
    prepared = _h8_observability_prepare({**request, "observability": future}, n)
    checks["future_external_non_disclosure"] = (
        prepared[0]["envelope"]["status"] == "REFUSED"
        and prepared[0]["reference"]["status"] == "REFUSED"
        and "PRIVATE_FUTURE" not in json.dumps(prepared[0]))
    try:
        no_cutoff = {**request, "observability": spec}
        no_cutoff.pop("cutoff")
        h8_analyze(no_cutoff)
        refused = False
    except ValueError:
        refused = True
    checks["explicit_cutoff_required"] = refused
    try:
        h8_analyze({**request, "observability": {"schema": "tlog-h8-observability-v1"}})
        refused = False
    except ValueError:
        refused = True
    checks["empty_contract_refused"] = refused

    roles = {"axis": "a", "target": "y", "controls": ["c"], "fluxes": ["z"]}
    joint = {"schema": "tlog-h8-multiflux-v1", "axis": list(range(n)),
             "axis_kind": "time", "axis_unit": "s",
             "axis_provenance": "fixture clock", "expected_step": 1,
             "order": "ordered", "cutoff": n, "backend": "f3",
             "windows": request["windows"], "group": "fixture", "roles": roles,
             "members": [{"name": name, "values": rng.normal(size=n).tolist(),
                          "axis": list(range(n)), "axis_unit": "s",
                          "axis_provenance": "fixture clock", "value_unit": "V",
                          "source": "fixture", "group": "fixture",
                          "available_at_exclusive": list(range(1, n+1))}
                         for name in ("a", "y", "c", "z")]}
    joint_base = h8_analyze(joint)
    joint_out = h8_analyze({**joint, "observability": spec})
    checks["joint_optin_parity"] = (
        joint_out["status"] == "AVAILABLE_JOINT_DESCRIPTIVE_ONLY"
        and joint_base == {k: v for k, v in joint_out.items() if k != "observability"}
        and joint_out["observability"]["envelope"] == obs["envelope"])
    invalid = copy.deepcopy(joint)
    invalid["members"][0]["values"][0] = None
    invalid["observability"] = spec
    refused = h8_analyze(invalid)
    checks["joint_refusal_preserved"] = (
        refused["status"] == "REFUSED_JOINT_SUPPORT" and not refused["role_reports"]
        and refused["observability"]["external_support_link_to_h8_verified"] is False)
    return {"tests": checks, "passed": sum(checks.values()), "total": len(checks),
            "all_passed": all(checks.values()), "scope": "software_contracts_only"}
