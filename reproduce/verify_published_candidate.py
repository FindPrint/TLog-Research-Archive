#!/usr/bin/env python3
"""Fail-closed checks of the exact published TLog candidate, separate from historical S45."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import urllib.parse
import urllib.request

RELEASES = "https://github.com/FindPrint/TLog-Research-Archive/releases/download/"
LOCK_SHA = "3f0c6cc5c2c4b8062ed7628b8bc9883bd766cc046c97ff148670006e4c6e17ab"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_json(raw):
    def pairs(items):
        out = {}
        for key, value in items:
            require(key not in out, f"Duplicate JSON key: {key}")
            out[key] = value
        return out

    def bad(value):
        raise ValueError(f"Nonstandard JSON constant: {value}")

    return json.loads(raw, object_pairs_hook=pairs, parse_constant=bad)


def validate_config(config):
    keys = {"schema", "release_tag", "filename", "sha256", "size",
            "distribution", "fields", "sections", "native", "fast", "f3", "extensions"}
    require(set(config) == keys and config["schema"] == "tlog-published-candidate-ci-v1",
            "Invalid candidate schema")
    require(re.fullmatch(r"s[0-9]+-[a-z0-9-]+", config["release_tag"]) is not None,
            "Invalid release tag")
    require(re.fullmatch(r"TLog_V[0-9_]+_Universel_Candidate\.py", config["filename"]) is not None,
            "Invalid source filename")
    require(re.fullmatch(r"[a-f0-9]{64}", config["sha256"]) is not None, "Invalid digest")
    for k in ("size", "fields", "sections", "native", "fast", "f3"):
        require(type(config[k]) is int and config[k] > 0, f"Invalid count: {k}")
    require(config["size"] <= 10_000_000, "Excessive declared source size")
    require(isinstance(config["extensions"], dict) and config["extensions"],
            "Missing expected extension counts")
    require(all(type(v) is int and v > 0 for v in config["extensions"].values()),
            "Invalid extension count")


def check_source(raw, config):
    require(len(raw) == config["size"], "Published source size mismatch")
    require(hashlib.sha256(raw).hexdigest() == config["sha256"], "Published source SHA-256 mismatch")


def fetch_source(config):
    url = RELEASES + config["release_tag"] + "/" + config["filename"]
    with urllib.request.urlopen(url, timeout=90) as response:
        require(urllib.parse.urlparse(response.geturl()).scheme == "https",
                "Non-HTTPS redirect")
        data = response.read(config["size"] + 1)
    check_source(data, config)
    return data


def count_tests(result, config, include_native):
    require(result["distribution"] == config["distribution"], "Wrong candidate distribution")
    require(result["all_passed"] is True and result["shared_formula_registry"] is True,
            "Candidate selftest failed")
    require(("native" in result) is include_native, "Wrong selftest route")
    totals = 0
    for name in (["native"] if include_native else []) + ["fast", "f3"]:
        group = result[name]
        require(group.get("all_passed") is True and group.get("total") == config[name],
                f"Unexpected test result or count: {name}")
        if name != "f3":
            require(group.get("passed") == config[name], f"Failed tests: {name}")
        totals += config[name]
    require(set(result["extensions"]) == set(config["extensions"]), "Extension suite changed")
    for name, n in config["extensions"].items():
        group = result["extensions"][name]
        require(group["all_passed"] is True and group["result"]["all_passed"] is True
                and group["result"]["passed"] == group["result"]["total"] == n,
                f"Extension failed or count changed: {name}")
        totals += n
    return totals


def validate_verification(result, config):
    require(result["version"] == config["distribution"], "Wrong verified version")
    require(result["monolith_sha256"] == config["sha256"], "Wrong verified source digest")
    require(all(result[k] is True for k in
                ("theory_verified", "sections_verified", "registry_verified", "extensions_static_verified")),
            "Theory/section/registry verification failed")
    require(result["full_source_seal"]["verified"] is True, "Source seal failed")
    require(len(result["sections"]) == config["sections"], "Section count mismatch")
    require(result["registry"]["field_count"] == config["fields"], "Registry count mismatch")


def run_candidate(source, flag, output):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0",
               OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1",
               NUMEXPR_NUM_THREADS="1", PYTHONOPTIMIZE="")
    with (output / (flag[2:] + ".json")).open("wb") as out, (
            output / (flag[2:] + ".stderr")).open("wb") as err:
        subprocess.run([sys.executable, str(source), flag], cwd=source.parent,
                       env=env, stdout=out, stderr=err, timeout=600, check=True)
    return load_json((output / (flag[2:] + ".json")).read_bytes())


def main():
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--local-source", type=Path, help="Offline audit only; CI fetches the published asset.")
    parser.add_argument("--full", action="store_true", help="Also execute the full native suite; mandatory on tags and manual CI runs.")
    args = parser.parse_args()
    out = args.out.resolve()
    require(not out.exists(), "New output directory required")
    config = load_json((here / "candidate_ci.json").read_bytes())
    validate_config(config)
    require(hashlib.sha256((here / "requirements-linux-x86_64-cp312.sha256.txt").read_bytes()).hexdigest()
            == LOCK_SHA, "Dependency lock changed")
    out.mkdir(parents=True)
    isolated = out / "standalone"
    isolated.mkdir()
    raw = args.local_source.read_bytes() if args.local_source else fetch_source(config)
    check_source(raw, config)
    source = isolated / config["filename"]
    source.write_bytes(raw)
    validate_verification(run_candidate(source, "--verify", out), config)
    unified = count_tests(run_candidate(source, "--selftest-unified", out), config, False)
    full = count_tests(run_candidate(source, "--selftest-all", out), config, True) if args.full else None
    check_source(source.read_bytes(), config)
    report = {"source": config["filename"], "sha256": config["sha256"],
              "mode": "LOCAL_EXACT_BYTES" if args.local_source else "PUBLIC_RELEASE_EXACT_BYTES",
              "verified": True, "all_tests": full, "unified_tests": unified,
              "physical_validation": False}
    (out / "candidate_evidence.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
