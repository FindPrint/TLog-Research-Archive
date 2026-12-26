#!/usr/bin/env python3
"""S54-E: explicit CPU gate and independently checked exact S53 profile replay.

Read-only against frozen inputs; no fallback; a successful Intel run is never
an AMD qualification. CPU identity is Linux guest-reported, not hardware attestation.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import zipfile

S52_COMMIT = "07ee04b6a97afd4953f87569779d0f38a0f89a5f"
S53_COMMIT = "82615c6d7d1165506d5f6ad35ae3c7d84caaeba8"
MANIFEST_SHA = "e686ffc21e78fcf778ff5a2188121ba7190464cdb5f3eefcb176116cf9f5bd3e"
REPRODUCE_SHA = "cbe53d449f73b603744c3c55896cc3820c4048a3d74e895140ac7c48dc8838df"
CANDIDATE_SHA = "a26c1e41684199a1663f3eee747056b26578cd5f55bc59aabac24a762c056e9d"
S53_ARCHIVE_SHA = "0d1ec9476b8c05cfb86c0caba7f7b853ac9234b48e9b37da53132cfad3b57625"
HISTORICAL = {
    "S45/root/c4_exact.json": ("Synthese", "8370d0ab62fd1d5be0bd31a6365bc67c425096d7d563a58e9939690403b167dc"),
    "S45/relations/analytic_contract.json": ("Relations", "506d56153133bb2829695b62482781aa8078f7c9f90e7d53b5ac71c4bb03ef50"),
    "S45/blackbox/saved_panels_replay.json": ("Blackbox", "1b90af141ccc35fb770671743b81a2aacb2d25fbe82931008ede4c8d0bbd4b16"),
    "helpers.json": ("Blackbox", "a4c2d03a6f13a8ca0d10d2fe959cfeb3d42f6c01ccad6bf7d333de8bbb7c913a"),
    "ranks.json": ("Blackbox", "b46d478dd5262e445f5bd4a75df8d712a1aee639fa2485523dfcefb3e2981773"),
    "white_00.json": ("Blackbox", "1b9e769dd37b88efadfd44af74bdffb1bda6c72de0763fc16425e15fc36eaafc"),
}
TRACE_PATHS = {
    "helpers.json": "S45/blackbox/results/helpers.json",
    "ranks.json": "S45/blackbox/results/ranks.json",
    "white_00.json": "S45/blackbox/results/traces/white_00.json",
}
PORTABLE = {
    "helpers.json": "51ba2739684a0f16930e9c57861e60bd9dc8bf0883c88dc66a8c1ebbd7503104",
    "ranks.json": "b46d478dd5262e445f5bd4a75df8d712a1aee639fa2485523dfcefb3e2981773",
    "white_00.json": "6a51ad85147d709296917be9cc6e23feceb45a9307958b9ec0776998d4d5d7d5",
}
ARTIFACTS = {
    "S45_CI_17875388913.zip": "42c00f53c16bdc459d9bb457a32290e04dde4aa88f72f53caf6617b2fd5c1b8d",
    "S45_CI_17877117147.zip": "2b3e1a50da56a6767d6421744caf04972da785807d58ab2bacb69c0967e23a8d",
    "S45_CI_17877671792.zip": "af44afe0ae03db7ac8996f70d59be4aee51f7814a3d1f779f221b8484b759749",
}
VENDORS = ("AuthenticAMD", "GenuineIntel")
PROFILES = ("portable_haswell_avx2", "historical_skylakex")


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def sha_file(path):
    with path.open("rb") as fp:
        return hashlib.file_digest(fp, "sha256").hexdigest()


def sha_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def json_new(path, data):
    with path.open("x", encoding="utf-8") as fp:
        json.dump(data, fp, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False)
        fp.write("\n")


def parse_cpuinfo(text):
    """Parse all logical processors; a single CPU stanza cannot certify a mixed host."""
    rows = []
    seen = set()
    for block in text.strip().split("\n\n"):
        values = {}
        for line in block.splitlines():
            if ":" not in line:
                continue
            key, value = map(str.strip, line.split(":", 1))
            if key not in {"processor", "vendor_id", "model name", "flags", "cpu family", "model", "stepping"}:
                continue
            check(key not in values, "Duplicate CPU field")
            values[key] = value
        if not values:
            continue
        check({"processor", "vendor_id", "model name", "flags"} <= set(values), "Missing CPU identity or flags")
        check(values["processor"].isdigit() and values["processor"] not in seen, "Invalid processor identity")
        check(bool(values["vendor_id"]) and bool(values["model name"]) and bool(values["flags"]), "Empty CPU identity or flags")
        seen.add(values["processor"])
        rows.append(values)
    check(bool(rows), "No CPU identity available")
    return {
        "logical_processors_reported": len(rows),
        "vendors": sorted({x["vendor_id"] for x in rows}),
        "models": sorted({x["model name"] for x in rows}),
        "family_model_stepping": sorted({
            (x.get("cpu family"), x.get("model"), x.get("stepping")) for x in rows
        }, key=repr),
        "common_flags": sorted(set.intersection(*(set(x["flags"].split()) for x in rows))),
    }


def host_cpu():
    check(sys.platform == "linux" and platform.machine() == "x86_64", "Requires Linux guest-reported x86_64")
    # Fixed system path. There is no CLI option to inject CPU identity.
    data = parse_cpuinfo(Path("/proc/cpuinfo").read_text(encoding="utf-8"))
    data.update({"machine": platform.machine(), "os": platform.system(),
                 "kernel": platform.release(), "libc": list(platform.libc_ver()),
                 "python": ".".join(map(str, sys.version_info[:3])),
                 "identity_scope": "Linux guest-reported CPU identity; not cryptographic hardware attestation"})
    return data


def cpu_eligible(cpu, vendor, profile):
    check(vendor in VENDORS and profile in PROFILES, "Unknown explicit vendor/profile")
    check(cpu["vendors"] == [vendor], "CPU_VENDOR_MISMATCH: expected uniform " + vendor)
    check(not (vendor == "AuthenticAMD" and profile != "portable_haswell_avx2"),
          "AMD qualification requires the portable profile")
    flags = set(cpu["common_flags"])
    needed = {"avx2", "fma"}
    if profile == "historical_skylakex":
        needed |= {"avx512f", "avx512dq", "avx512bw", "avx512vl", "avx512cd"}
    check(needed <= flags, "Required CPU capabilities unavailable")


def golden_before(repo):
    check(sha_file(repo / "MANIFEST_PUBLICATION.sha256") == MANIFEST_SHA, "Unexpected frozen S52 manifest")
    check(sha_file(repo / "reproduce/reproduce.py") == REPRODUCE_SHA, "Unexpected frozen S52 verifier")
    out = {}
    for name, (bundle, expected) in HISTORICAL.items():
        zip_path = repo / f"Campagne_S45_{bundle}_public.zip"
        with zipfile.ZipFile(zip_path) as zf:
            member = TRACE_PATHS.get(name, name)
            check(zf.namelist().count(member) == 1, "Missing/duplicate frozen golden member " + name)
            raw = zf.read(member)
        actual = sha_bytes(raw)
        check(actual == expected, "Frozen historical golden SHA mismatch " + name)
        out[name] = actual
    return out


def s53_before(archive, out, profile):
    check(sha_file(archive) == S53_ARCHIVE_SHA, "Unexpected S53 evidence archive")
    import io
    with zipfile.ZipFile(archive) as zf:
        check(zf.testzip() is None, "S53 archive CRC failure")
        source = zf.read("candidate_profile_replay.py")
        check(sha_bytes(source) == CANDIDATE_SHA, "Unexpected S53 engine SHA")
        # Validate actual archived profile-reference outputs, separate from the historical ones.
        directory = "candidate_portable_final" if profile == "portable_haswell_avx2" else "candidate_historical"
        expected_map = PORTABLE if profile == "portable_haswell_avx2" else {name: HISTORICAL[name][1] for name in TRACE_PATHS}
        profile_golden = {}
        for name, expected in expected_map.items():
            actual = sha_bytes(zf.read(f"{directory}/smoke_new/{name}"))
            check(actual == expected, "S53 profile golden SHA mismatch " + name)
            profile_golden[name] = actual
        records = {}
        for name, expected in ARTIFACTS.items():
            payload = zf.read("artefacts/" + name)
            check(sha_bytes(payload) == expected, "Archived AMD artifact SHA mismatch")
            with zipfile.ZipFile(io.BytesIO(payload)) as sub:
                check(sub.testzip() is None, "Archived AMD artifact CRC failure")
                keys = sub.namelist()
                def one(suffix):
                    matches = [k for k in keys if k.endswith("/" + suffix)]
                    check(len(matches) == 1, "Expected archived AMD evidence member unavailable")
                    return sub.read(matches[0])
                cpu = one("cpu.txt").decode("utf-8")
                vendors = [line.split(":", 1)[1].strip() for line in cpu.splitlines() if line.startswith("Vendor ID:")]
                models = [line.split(":", 1)[1].strip() for line in cpu.splitlines() if line.startswith("Model name:")]
                check(vendors == ["AuthenticAMD"], "Archived runner not reported AMD")
                hashes = {filename: sha_bytes(one(filename)) for filename in ("helpers.json","ranks.json")}
                check(all(hashes[k] == PORTABLE[k] for k in hashes), "Archived AMD witness SHA mismatch")
                has_trace = any(k.endswith("/white_00.json") for k in keys)
                check(not has_trace, "Unexpected change in S53 missing-trajectory evidence")
                records[name] = {"sha256": expected, "cpu_vendor": vendors[0], "models": models,
                                 "profile_hashes": hashes, "trajectory_present": has_trace}
    engine = out / "source_s53.py"
    with engine.open("xb") as fp:
        fp.write(source)
    return engine, profile_golden, records


def checks_after(replay, profile, out):
    # The certified report is not trusted as the only source of output integrity.
    report = json.loads((replay / "report.json").read_text())
    expected = {name: fields[1] for name, fields in HISTORICAL.items()}
    if profile == "portable_haswell_avx2":
        expected.update(PORTABLE)
    check(report["profile"] == profile and report["status"] == "PASS", "S53 engine failed")
    check(set(report["checks"]) == set(expected), "Unexpected/partial engine check family")
    checked = {}
    for filename, digest in expected.items():
        path = replay / "work" / ("smoke_new/" + filename if filename in TRACE_PATHS else filename)
        actual = sha_file(path)
        engine_record = report["checks"][filename]
        check(engine_record["expected"] == digest and engine_record["actual"] == actual and engine_record["exact"] is True,
              "Inconsistent S53 engine report " + filename)
        checked[filename] = {"expected": digest, "actual": actual, "exact": actual == digest,
                             "historical": HISTORICAL[filename][1], "same_as_historical": actual == HISTORICAL[filename][1]}
    json_new(out / "independent_checks.json", checked)
    check(all(row["exact"] for row in checked.values()), "Independent SHA mismatch")
    return checked


def run(args):
    out = args.out.resolve()
    if not args.probe_only:
        check(args.repo is not None and args.s53_archive is not None, "Frozen source arguments are mandatory")
        repo = args.repo.resolve()
        archive = args.s53_archive.resolve()
        check(not out.is_relative_to(repo) and not out.is_relative_to(archive.parent), "Output must be outside frozen input directories")
    out.mkdir(parents=True, exist_ok=False)
    result = {"required_vendor": args.require_vendor, "profile": args.profile, "status": "FAIL",
              "amd_qualified": False, "engine_executed": False, "fallback": False,
              "input_commits": {"S52": S52_COMMIT, "S53": S53_COMMIT},
              "immutable_expected_profile_hashes": {**{name: v[1] for name,v in HISTORICAL.items()},
                                                   **(PORTABLE if args.profile == "portable_haswell_avx2" else {})}}
    try:
        cpu = host_cpu()
        result["cpu"] = cpu
        json_new(out / "cpu.json", cpu)
        try:
            cpu_eligible(cpu, args.require_vendor, args.profile)
        except RuntimeError as exc:
            result["status"] = "BLOCKED_CPU"
            result["error"] = str(exc)
            return 2
        if args.probe_only:
            result["status"] = "ELIGIBLE_CPU_NOT_EXECUTED"
            return 0
        before = golden_before(repo)
        engine, references, artifacts = s53_before(archive, out, args.profile)
        result["historical_golden_before"] = before
        result["s53_profile_golden"] = references
        result["archived_amd_artifacts"] = artifacts
        # Use pinned S53 engine unmodified. No alternative profile is invoked.
        replay = out / "replay"
        env = dict(os.environ)
        env.pop("PYTHONPATH", None)
        env.pop("PYTHONHOME", None)
        env.update(PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0", PYTHONOPTIMIZE="")
        result["engine_executed"] = True
        with (out / "engine.log").open("x", encoding="utf-8") as log:
            command = [sys.executable, str(engine), "--profile", args.profile, "--repo", str(repo), "--out", str(replay)]
            child = subprocess.run(command, env=env, stdout=log, stderr=subprocess.STDOUT, check=False)
        result["engine_exit"] = child.returncode
        # Check preserved historical goldens even when the child fails.
        after = golden_before(repo)
        result["historical_golden_after"] = after
        check(before == after, "Frozen golden outputs changed")
        check(sha_file(archive) == S53_ARCHIVE_SHA, "S53 input archive changed")
        check(child.returncode == 0, "S53 engine returned failure")
        verified = checks_after(replay, args.profile, out)
        result["exact_checks"] = len(verified)
        result["status"] = ("PASS_AMD_GUEST_REPORTED" if args.require_vendor == "AuthenticAMD"
                            else "PASS_INTEL_LOCAL_ONLY")
        result["amd_qualified"] = args.require_vendor == "AuthenticAMD"
        return 0
    except Exception as exc:
        result["error"] = str(exc)
        return 1
    finally:
        json_new(out / "qualification.json", result)
        print(result["status"], flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--profile", choices=PROFILES, required=True)
    p.add_argument("--require-vendor", choices=VENDORS, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--repo", type=Path)
    p.add_argument("--s53-archive", type=Path)
    p.add_argument("--probe-only", action="store_true")
    args = p.parse_args()
    raise SystemExit(run(args))


if __name__ == "__main__":
    main()
