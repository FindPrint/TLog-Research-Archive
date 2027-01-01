"""Integration witness for exact C8 A/B declarations and report-only SVG."""
import argparse
import copy
import hashlib
import json
import pathlib
from xml.etree import ElementTree as ET
from test_atlas import load_module, request, HERE, canonical

CANDIDATE = HERE.parent / "D/R1/TLog_V3_5_0_Universel_Candidate.py"
EXPECTED_SHA = "8c5293e6cbb758c1d6ed498fdcf310a94547f7009aaaf76e4727dd33066673be"

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--monolith", type=pathlib.Path, default=CANDIDATE)
    args = parser.parse_args()
    assert hashlib.sha256(args.monolith.read_bytes()).hexdigest() == EXPECTED_SHA
    mod = load_module(args.monolith, None)
    q = request()
    envelope = {
        "schema": "tlog-h8-c8-envelope-v1", "available_at_exclusive": 96,
        "coordinate_definition": "log scale t", "coordinate_provenance": "fixture scale",
        "value_definition": "relative log observable X", "value_provenance": "fixture values",
        "variation_bound": "4", "variation_provenance": "separate declared fixture",
        "variation_independence_declared": True,
        "points": [{"t": "0", "x": "0"}, {"t": "2", "x": "2"}],
        "queries": [{"t": "1", "threshold": "-2"}, {"t": "1", "threshold": "1"}],
    }
    dimension = {"kind": "dimension", "estimand": "fixture declared dimension",
                 "unit": "dimensionless", "provenance": "dimension channel",
                 "bound_status": "declared_external_bound", "available_at_exclusive": 96,
                 "lower": "3.9", "upper": "4.1"}
    anchor = {**dimension, "provenance": "independent declared anchor",
              "lower": "4.9", "upper": "5.1", "independence_declared": True}
    reference = {"schema": "tlog-h8-reference-identifiability-v1",
                 "model_structure": "free_log_scale_coefficient", "model_provenance": "fixture model",
                 "dimension": dimension, "anchor": anchor}
    q["observability"] = {"schema": "tlog-h8-observability-v1", "envelope": envelope,
                           "reference": reference,
                           "atlas": {"schema": "tlog-h8-response-atlas-v1",
                                     "complementary_pairs": [{"roles": ["y", "c"], "basis": '<fixture> & "declared"'}]}}
    result = mod.h8_analyze(q)
    old = canonical(mod, result)
    env, ref, atlas = (result["observability"][k] for k in ("envelope", "reference", "atlas"))
    assert env["status"] == "QUALIFIED_CONDITIONAL_ONLY"
    assert env["queries"][0]["threshold_sign"] == "STRICTLY_POSITIVE"
    assert env["queries"][1]["threshold_sign"] == "AMBIGUOUS"
    assert ref["alias"]["status"] == "REFERENCE_NON_IDENTIFIABLE"
    assert ref["independent_calibration"]["sign_if_log_scale_positive"] == "NEGATIVE"
    assert ref["fixed_reference_comparisons"][2]["sign_if_log_scale_positive"] == "INDETERMINATE"
    assert len(atlas["profiles"]) == 116
    output = HERE / "visual_examples"
    output.mkdir(exist_ok=True)
    # Prove the rendering uses the precomputed report, not the battery or
    # qualification functions. Alter the module after analysis only.
    def fail(*args, **kwargs):
        raise AssertionError("render attempted to rerun a computation")
    render = mod._h8_observability_svg
    full = mod._h8_svg_pages
    saved = {name: getattr(mod, name) for name in ("_h8_battery", "_h8_response_atlas", "_h8_c8_envelope", "_h8_c8_reference")}
    for name in saved:
        setattr(mod, name, fail)
    pages = render(result)
    assert render(result) == pages
    all_pages = full(result)
    assert all(all_pages[k] == value for k, value in pages.items())
    assert canonical(mod, result) == old
    for name, data in pages.items():
        assert ET.fromstring(data).tag.endswith("svg")
        (output / name).write_bytes(data)
    combined = b"\n".join(pages.values())
    assert b"STRICTLY_POSITIVE" in combined and b"AMBIGUOUS" in combined
    assert b"REFERENCE_NON_IDENTIFIABLE" in combined and b"INDETERMINATE" in combined
    assert b"&lt;fixture&gt; &amp; &quot;declared&quot;" in combined
    assert b"causalit" in combined
    for name, value in saved.items():
        setattr(mod, name, value)
    # Future external declaration is not displayed; the original prefix and
    # old H8 report remain unchanged.
    future = copy.deepcopy(q)
    future["observability"]["envelope"]["available_at_exclusive"] = 97
    future["observability"]["envelope"]["points"][0]["x"] = "SECRET_FUTURE_FIXTURE_VALUE"
    future["observability"]["reference"]["anchor"]["available_at_exclusive"] = 97
    future["observability"]["reference"]["anchor"]["lower"] = "SECRET_FUTURE_FIXTURE_VALUE"
    f = mod.h8_analyze(future)
    fp = render(f)
    assert f["observability"]["envelope"]["status"] == "REFUSED"
    assert f["observability"]["reference"]["status"] == "REFUSED"
    assert b"SECRET_FUTURE_FIXTURE_VALUE" not in canonical(mod, f) and b"SECRET_FUTURE_FIXTURE_VALUE" not in b"\n".join(fp.values())
    assert b"REFUSED" in b"\n".join(fp.values())
    # XML controls never pass through a literal.
    poison = copy.deepcopy(result)
    poison["observability"]["atlas"]["complementary_pairs"][0]["basis"] = "bad\x00xml"
    try:
        render(poison)
    except ValueError:
        pass
    else:
        raise AssertionError("invalid XML control escaped as if valid")
    audit = {"status": "PASS", "candidate_sha256": EXPECTED_SHA,
             "observability_pages": len(pages), "total_h8_pages": len(all_pages),
             "report_unchanged": True, "render_without_estimation": True,
             "future_declaration_refused_not_exported": True,
             "xml_control_refused": True, "conditional_ambiguous_statuses_visible": True,
             "page_sha256": {k: hashlib.sha256(v).hexdigest() for k, v in pages.items()}}
    (HERE / "combined_svg_results.json").write_text(json.dumps(audit, indent=2, sort_keys=True)+"\n")
    print(json.dumps(audit, sort_keys=True))
