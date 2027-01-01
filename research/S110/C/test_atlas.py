"""S110-C deterministic fixture and structural audit of report-only atlas."""
import argparse
import copy
import hashlib
import importlib.util
import json
import pathlib
import sys
from xml.etree import ElementTree as ET

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
FROZEN = HERE.parent.parent / "s104/E/TLog_V3_4_6_Universel_Candidate.py"
EXPECTED = "1d2e15c6c97559083a6dd50e5cf5cfb5cedd947bbaafd8905038df4a4f4f9cbb"


def load_module(path, snippet):
    spec = importlib.util.spec_from_file_location("tlog_s110_c", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    if snippet:
        exec(compile(snippet.read_text(), str(snippet), "exec"), module.__dict__)
    return module


def request(kind="time", backend="f3"):
    rng = np.random.default_rng(110)
    n = 96
    axis = list(range(n))
    values = rng.normal(size=n).tolist()
    members = {"a": rng.normal(size=n).tolist(), "y": values,
               "c": values.copy(), "f": rng.normal(size=n).tolist()}
    return {
        "schema": "tlog-h8-multiflux-v1", "axis": axis, "axis_kind": kind,
        "axis_unit": "s" if kind == "time" else "m",
        "axis_provenance": "fixture <clock> & coordinate", "expected_step": 1,
        "order": "ordered", "backend": backend, "cutoff": n, "group": "fixture",
        "roles": {"axis": "a", "target": "y", "controls": ["c"], "fluxes": ["f"]},
        "windows": [{"name": "micro", "start": 48, "stop": n}, {"name": "macro", "start": 0, "stop": n}],
        "profile_pairs": [
            {"from_role": "y", "from_field": f, "to_role": "y", "to_field": g}
            for f, g in [("DFA_Dim", "Hurst"), ("Hurst", "DFA_Dim"),
                         ("SpectralBeta", "SpectralDimensionBruteInfo"),
                         ("SpectralDimensionBruteInfo", "SpectralDimension"),
                         ("MultifractalDeltaAlpha", "SingularityFmax"),
                         ("Hurst", "HurstRS_Raw"), ("Higuchi", "TwoNN")]
        ] + [{"from_role": "y", "from_field": "Hurst", "to_role": "c", "to_field": "Hurst"}],
        "members": [{"name": k, "values": v, "axis": axis.copy(),
                     "axis_unit": "s" if kind == "time" else "m",
                     "axis_provenance": "fixture <clock> & coordinate",
                     "value_unit": "V", "source": "fixture", "group": "fixture",
                     "acquisition_id": "same_declared" if k in ("c", "y") else k,
                     "available_at_exclusive": list(range(1, n + 1))}
                    for k, v in members.items()],
    }


def single_request(kind="time"):
    q = request()
    values = q["members"][1]["values"]
    result = {"schema": "tlog-h8-v1", "values": values,
              "axis": q["axis"], "axis_kind": kind,
              "axis_unit": "s" if kind == "time" else "row",
              "value_unit": "V", "order": "unordered" if kind == "unordered" else "ordered",
              "windows": q["windows"], "backend": "f3", "source": "fixture",
              "cutoff": 96}
    if kind == "time":
        result.update(expected_step=1, clock_provenance="fixture clock")
    return result


def canonical(module, obj):
    return json.dumps(module.clean_json(obj), sort_keys=True, ensure_ascii=False, allow_nan=False).encode()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--monolith", type=pathlib.Path, default=FROZEN)
    p.add_argument("--integrated", action="store_true")
    p.add_argument("--output", type=pathlib.Path, default=HERE / "results.json")
    args = p.parse_args()
    if not args.integrated:
        assert hashlib.sha256(args.monolith.read_bytes()).hexdigest() == EXPECTED
    mod = load_module(args.monolith, None if args.integrated else HERE / "response_atlas.py")
    req_atlas = {"schema": "tlog-h8-response-atlas-v1",
                 "complementary_pairs": [{"roles": ["y", "c"], "basis": "fixture <declared> & not verified"}]}
    checks = 0

    def ck(condition, msg):
        nonlocal checks
        assert condition, msg
        checks += 1

    def refuses(fn, msg):
        try:
            fn()
        except ValueError:
            ck(True, msg)
        else:
            raise AssertionError(msg)

    docs = []
    for kind in ("time", "scale"):
        q = request(kind)
        # One external named null for a role: nonexchangeable, no rank
        # inference; keep old C7 status in atlas.
        q["members"][0]["nulls"] = [{"model": "external", "hypothesis": "fixture only", "series": [
            {"values": q["members"][0]["values"], "axis": q["axis"], "provenance": "fixture"}],
            "provenance": "fixture", "exchangeability_declared": False}]
        report = mod.h8_analyze(q)
        old = canonical(mod, report)
        atlas = mod._h8_response_atlas(report, req_atlas)
        ck(canonical(mod, report) == old, "source report unmutated")
        ck(len(atlas["registry_fields"]) == 29, "full registry")
        ck(len(atlas["profiles"]) == len(report["signed_profiles"]) == 116, "four roles × 29")
        ck(len(atlas["cross_field_profiles"]) == len(report["explicit_cross_field_profiles"]), "explicit only")
        ck(not atlas["temporal_lead_estimated"] and not atlas["delay_estimated"] and not atlas["prediction_validated"], "no physical inference")
        ck(atlas["complementary_pairs"][0]["independence_verified"] is False, "declared only")
        ck(atlas["complementary_pairs"][0]["alias_indicator"]["same_declared_acquisition"], "alias retained")
        for original, new in zip(report["signed_profiles"], atlas["profiles"]):
            for key, value in original.items():
                ck(new[key] == value, "existing signed field unchanged")
            ck(new["window_axis"] == kind, "axis declared")
            ck(new["direction_meaning"] == "DECLARED_WINDOW_ORDER_ONLY_NOT_LEAD_OR_CAUSALITY", "window is not lead")
            ck(new["temporal_lead_estimated"] is False, "never delay")
            ck(len(new["endpoints"]) == 2, "two endpoint masks")
            for endpoint in new["endpoints"]:
                w = next(x for x in report["role_reports"][new["role_name"]]["analysis"]["windows"] if x["name"] == endpoint["window"])
                rep = w["representations"][new["representation"]]
                orig = rep["fields"][new["field"]]
                ck(orig["status"] == endpoint["field_status"], "status")
                ck(orig["temporal_qualification"] == endpoint["temporal_qualification"], "temporal")
                ck(rep["classes"]["C7"]["status"] == endpoint["C7"]["status"], "C7")
                ck(rep["classes"]["C8"]["status"] == endpoint["C8"]["status"], "C8")
        cross = atlas["cross_field_profiles"]
        for a, b in zip(report["explicit_cross_field_profiles"], cross):
            ck(all(a[x] == b[x] for x in a), "no explicit pair mutation")
            ck(not b["independence_established"], "no independence proof")
        by_pair = {(x["from_field"], x["to_field"], x["from_role"], x["to_role"]): x for x in cross}
        for f, g in (("DFA_Dim", "Hurst"), ("Hurst", "DFA_Dim"),
                     ("SpectralBeta", "SpectralDimensionBruteInfo")):
            item = by_pair[f, g, "y", "y"]
            ck(item["relation"].startswith("NAMED_ALGEBRAIC"), "named dependency")
        ck(by_pair["Hurst", "HurstRS_Raw", "y", "y"]["relation"] == "DISTINCT_RS_WITNESS_F3_NOT_FALLBACK", "backend-aware RS")
        ck(by_pair["MultifractalDeltaAlpha", "SingularityFmax", "y", "y"]["relation"] == "SHARED_CALCULATION_SOURCE_NOT_INDEPENDENT_EVIDENCE", "shared fit")
        ck(by_pair["Hurst", "Hurst", "y", "c"]["relation"] == "SAME_NAMED_FIELD_DIFFERENT_ROLES", "not algebra across roles")
        ck(canonical(mod, mod._h8_response_atlas(report, req_atlas)) == canonical(mod, atlas), "exact replay")
        suffix = copy.deepcopy(q)
        suffix["axis"].append("future invalid")
        for m in suffix["members"]:
            m["axis"].append("future invalid")
            m["values"].append("future invalid")
            m["available_at_exclusive"].append("future invalid")
        ck(mod.h8_analyze(suffix) == report, "suffix cutoff preserved in engine")
        refuses(lambda: mod._h8_response_atlas(report, {"schema": "tlog-h8-response-atlas-v1", "complementary_pairs": [{"roles": ["y", "c"], "basis": "a"}, {"roles": ["c", "y"], "basis": "b"}]}), "duplicate orientation rejected")
        atlas_report = copy.deepcopy(report)
        atlas_report["observability"] = {"atlas": atlas}
        pages = mod._h8_observability_svg(atlas_report)
        ck(bool(pages) and all(k.startswith("observabilite-") for k in pages), "pages generated")
        for k, data in pages.items():
            ck(isinstance(data, bytes), "utf8 bytes")
            root = ET.fromstring(data)
            ck(root.tag.endswith("svg") and b"script" not in data.lower().replace(b"descript", b""), "valid self-contained SVG")
        ck(mod._h8_observability_svg(atlas_report) == pages, "SVG exact replay")
        docs.append({"axis": kind, "profiles": len(atlas["profiles"]), "pages": len(pages), "sha256": hashlib.sha256(canonical(mod, atlas)).hexdigest()})
        if args.integrated:
            q["observability"] = {"schema":"tlog-h8-observability-v1", "atlas": req_atlas}
            integrated = mod.h8_analyze(q)
            ck(integrated["observability"]["atlas"] == atlas, "actual integrated entry point")
    for kind in ("time", "unordered"):
        q = single_request(kind)
        report = mod.h8_analyze(q)
        source = canonical(mod, report)
        atlas = mod._h8_response_atlas(report, {"schema": "tlog-h8-response-atlas-v1"})
        ck(len(atlas["profiles"]) == 29, "single role changes")
        ck(len(atlas["roles"][0]["windows"]) == 2, "single windows")
        ck(canonical(mod, report) == source, "single source preserved")
        if kind == "unordered":
            ck(all(p["qualified_native_delta"] is None for p in atlas["profiles"]), "unordered deltas refused for qualification")
        if args.integrated:
            q["observability"] = {"schema":"tlog-h8-observability-v1", "atlas":{"schema":"tlog-h8-response-atlas-v1"}}
            ck(mod.h8_analyze(q)["observability"]["atlas"] == atlas, "single actual integrated entry point")
        docs.append({"axis": "single " + kind, "profiles": len(atlas["profiles"]), "sha256": hashlib.sha256(canonical(mod, atlas)).hexdigest()})
    rejected = request()
    rejected["members"][0]["values"][0] = None
    bad = mod._h8_response_atlas(mod.h8_analyze(rejected), req_atlas)
    ck(bad["status"] == "REFUSED_JOINT_SUPPORT" and not bad["profiles"] and not bad["roles"], "support refusal")
    result = {"checks": checks, "status": "PASS", "fixtures": docs, "integrated": args.integrated}
    args.output.write_text(json.dumps(result, ensure_ascii=False,indent=2,sort_keys=True)+"\n")
    print(json.dumps(result, ensure_ascii=False,sort_keys=True))


if __name__ == "__main__":
    main()
