#!/usr/bin/env python3
"""Adversarial controls for the published-candidate gate; use unittest under -O."""
import copy
import hashlib
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("published_gate", ROOT / "reproduce/verify_published_candidate.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
CONFIG = gate.load_json((ROOT / "reproduce/candidate_ci.json").read_bytes())


def valid_tests(include_native=True):
    result = {"distribution": CONFIG["distribution"], "all_passed": True,
              "shared_formula_registry": True, "extensions": {}}
    for name in (["native"] if include_native else []) + ["fast", "f3"]:
        result[name] = {"all_passed": True, "total": CONFIG[name], "passed": CONFIG[name]}
    for name, n in CONFIG["extensions"].items():
        result["extensions"][name] = {"all_passed": True, "result": {
            "all_passed": True, "passed": n, "total": n}}
    return result


def valid_verification():
    return {"version": CONFIG["distribution"], "monolith_sha256": CONFIG["sha256"],
            "theory_verified": True, "sections_verified": True, "registry_verified": True,
            "extensions_static_verified": True, "full_source_seal": {"verified": True},
            "sections": list(range(CONFIG["sections"])), "registry": {"field_count": CONFIG["fields"]}}


class GateTests(unittest.TestCase):
    def test_configuration_and_counts(self):
        gate.validate_config(CONFIG)
        self.assertEqual(gate.count_tests(valid_tests(), CONFIG, True),
                         CONFIG["native"] + CONFIG["fast"] + CONFIG["f3"] + sum(CONFIG["extensions"].values()))
        self.assertEqual(gate.count_tests(valid_tests(False), CONFIG, False),
                         CONFIG["fast"] + CONFIG["f3"] + sum(CONFIG["extensions"].values()))
        gate.validate_verification(valid_verification(), CONFIG)

    def test_path_injection(self):
        for k, bad in (("release_tag", "../tag"), ("filename", "../TLog.py")):
            corrupted = dict(CONFIG, **{k: bad})
            with self.assertRaises(ValueError):
                gate.validate_config(corrupted)

    def test_wrong_digest_and_size(self):
        raw = b"example"
        config = dict(CONFIG, sha256=hashlib.sha256(raw).hexdigest(), size=len(raw))
        gate.check_source(raw, config)
        for bad in (b"examplf", raw + b"x"):
            with self.assertRaises(ValueError):
                gate.check_source(bad, config)

    def test_json_strict(self):
        for bad in (b'{"key":true,"key":false}', b'{"key":NaN}', b'{"key":Infinity}', b'garbage'):
            with self.assertRaises(ValueError):
                gate.load_json(bad)

    def test_wrong_selftest_route(self):
        with self.assertRaises(ValueError):
            gate.count_tests(valid_tests(False), CONFIG, True)
        with self.assertRaises(ValueError):
            gate.count_tests(valid_tests(), CONFIG, False)

    def test_top_level_failure(self):
        bad = valid_tests()
        bad["all_passed"] = 1  # Bool equality is deliberately insufficient.
        with self.assertRaises(ValueError):
            gate.count_tests(bad, CONFIG, True)

    def test_failed_native(self):
        bad = valid_tests()
        bad["native"]["passed"] -= 1
        with self.assertRaises(ValueError):
            gate.count_tests(bad, CONFIG, True)

    def test_f3_count(self):
        bad = valid_tests()
        bad["f3"]["total"] -= 1
        with self.assertRaises(ValueError):
            gate.count_tests(bad, CONFIG, True)

    def test_missing_extension(self):
        bad = valid_tests()
        bad["extensions"].pop(next(iter(CONFIG["extensions"])))
        with self.assertRaises(ValueError):
            gate.count_tests(bad, CONFIG, True)

    def test_extension_false_positive(self):
        bad = valid_tests()
        bad["extensions"][next(iter(CONFIG["extensions"]))]["result"]["all_passed"] = False
        with self.assertRaises(ValueError):
            gate.count_tests(bad, CONFIG, True)

    def test_changed_extension_count(self):
        bad = valid_tests()
        bad["extensions"][next(iter(CONFIG["extensions"]))]["result"]["total"] += 1
        with self.assertRaises(ValueError):
            gate.count_tests(bad, CONFIG, True)

    def test_source_and_seal(self):
        for k, value in (("monolith_sha256", "0" * 64), ("theory_verified", False),
                         ("full_source_seal", {"verified": False}),
                         ("registry", {"field_count": CONFIG["fields"] - 1}),
                         ("sections", [])):
            bad = dict(valid_verification(), **{k: value})
            with self.assertRaises(ValueError):
                gate.validate_verification(bad, CONFIG)


if __name__ == "__main__":
    unittest.main(verbosity=2)
