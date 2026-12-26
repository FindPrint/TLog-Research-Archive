#!/usr/bin/env python3
"""Independent public verifier and S45 bootstrap (standard library, Python >=3.11)."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys
import unicodedata
import zipfile

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = "MANIFEST_PUBLICATION.sha256"
ZIP_MANIFEST = "MANIFEST_PUBLIC.sha256"
BUNDLES = tuple("Campagne_S45_" + label + "_public.zip" for label in
                ("Audit", "Blackbox", "Conditionnel", "Reel", "Relations", "Synthese", "Universel"))
SUPPLEMENTARY = tuple(f"evidence/Evidence_synthetique_{section}_{i:02d}.zip"
                      for section in ("core", "extra") for i in range(1, 4))
SOURCES = {
    "TLog_V2_6_Candidate_Pipeline_Universel.py":
        ("S44_recovered", "f292a6dc4bada9addfcee6fdfc3e702fd751aa162b303fb033947d2d1d8f89e3"),
    "Tlog_Blackbox_V7_Candidate.py":
        ("S44_recovered", "42f36bb75fa2ef17af4d9e4821538ceae53193699af184acdc8f1968e56ba13b"),
    "TLog_V2_6_1_Candidate_Pipeline_Universel.py":
        ("S45/universal", "7357aebb361c8d5f1c2c0c31ac6ee44e0fdfb3b137f1cdb3dac2be8680b29e92"),
    "Tlog_Blackbox_V7_1_Candidate.py":
        ("S45/blackbox", "942aa3a1cd36bc2860f5a9dcb48c8a1cbc8e457fd184acd50555f734cfac03f4"),
}

class VerificationError(RuntimeError):
    pass

def check(condition, message):
    if not condition:
        raise VerificationError(message)

def safe_name(name):
    p = PurePosixPath(name)
    check(bool(name) and not p.is_absolute() and str(p) == name
          and all(x not in (".", "..") and not x.endswith((".", " ")) for x in p.parts)
          and not any(c in name for c in "\\:\x00\r\n\t")
          and all(ord(c) >= 32 and ord(c) != 127 for c in name)
          and all(not re.fullmatch(r"(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])", x.split(".")[0], re.I) for x in p.parts),
          f"Unsafe path: {name!r}")
    return p

def canonical(name):
    return unicodedata.normalize("NFC", name).casefold()

def namespace(names):
    all_keys = {}
    file_keys = set()
    for name in names:
        p = safe_name(name)
        k = canonical(name)
        check(k not in file_keys, f"Duplicate or case/Unicode collision: {name}")
        file_keys.add(k)
        for i in range(1, len(p.parts) + 1):
            raw = "/".join(p.parts[:i]); norm = canonical(raw)
            check(norm not in all_keys or all_keys[norm] == raw, f"Path collision: {raw}")
            all_keys[norm] = raw
    for name in names:
        p = safe_name(name)
        for i in range(1, len(p.parts)):
            check(canonical("/".join(p.parts[:i])) not in file_keys,
                  f"File/directory collision: {name}")

def parse_manifest(raw):
    rows = {}
    for line in raw.decode("utf-8").splitlines():
        if not line:
            continue
        m = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        check(m is not None, f"Malformed manifest line: {line!r}")
        digest, name = m.groups()
        check(name not in rows, f"Duplicate manifest entry: {name}")
        rows[name] = digest
    check(bool(rows), "Empty manifest")
    namespace(list(rows))
    return rows

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def local_file(root, name):
    p = root
    for part in safe_name(name).parts:
        p = p / part
        check(not p.is_symlink(), f"Symlink forbidden: {p}")
    check(p.is_file(), f"Missing file: {p}")
    return p

def zip_rows(path, detached=None):
    with zipfile.ZipFile(path) as z:
        members = z.infolist()
        names = [i.filename for i in members]
        namespace(names)
        for i in members:
            mode = (i.external_attr >> 16) & 0xffff
            check(not i.is_dir() and stat.S_IFMT(mode) in (0, stat.S_IFREG)
                  and not (i.flag_bits & 1) and i.orig_filename == i.filename,
                  f"Non-regular, encrypted or invalid zip member: {path.name}/{i.filename}")
        if detached is None:
            check(ZIP_MANIFEST in names, f"Manifest missing: {path.name}")
            rows = parse_manifest(z.read(ZIP_MANIFEST))
            check(set(rows) == set(names) - {ZIP_MANIFEST}, f"Archive coverage: {path.name}")
        else:
            # S52 checkpoint ZIPs are sealed prior to later results: never rewrite
            # their original bytes to add a new internal manifest. Instead the
            # separately SHA-pinned inventory names every member, including the
            # original manifest when present. Historical verification is unchanged.
            rows = parse_manifest("".join(f"{h}  {n}\n" for n,h in detached.items()).encode("utf-8"))
            check(set(rows) == set(names), f"Detached archive coverage: {path.name}")
            if ZIP_MANIFEST in names:
                embedded = parse_manifest(z.read(ZIP_MANIFEST))
                check(set(embedded) == set(names)-{ZIP_MANIFEST}, f"Embedded archive coverage: {path.name}")
                check(all(rows[n] == h for n,h in embedded.items()), f"Embedded/detached mismatch: {path.name}")
        for name, expected in rows.items():
            with z.open(name) as f:
                actual = hashlib.file_digest(f, "sha256").hexdigest()
            # Reading to EOF also checks CRC (ZipExtFile raises BadZipFile).
            check(actual == expected, f"Archive hash mismatch: {path.name}/{name}")
        return rows

def s53_inventory(root, rows):
    """Exact detached manifests for original S53 checkpoint and final ZIPs only."""
    index = "AUDIT_PUBLICATION_S53.json"
    names = {n for n in rows if re.fullmatch(r"S53_[A-Za-z0-9_]+\.zip", n)}
    if not names:
        check(index not in rows, "S53 inventory exists without S53 bundles")
        return {}
    check(index in rows, "Missing S53 detached inventory")
    path = local_file(root, index)
    check(sha(path) == rows[index], "S53 detached inventory SHA mismatch")
    record = json.loads(path.read_text(encoding="utf-8"))
    check(record.get("format") == "TLOG_S53_DETACHED_V1", "Invalid S53 inventory format")
    detached = {}
    for item in record["bundles"]:
        name = item["name"]
        check(name in names and name not in detached, f"Invalid S53 bundle: {name}")
        check(item["sha256"] == rows[name] and item["bytes"] == local_file(root, name).stat().st_size,
              f"S53 bundle metadata mismatch: {name}")
        detached[name] = item["member_sha256"]
    check(set(detached) == names, "S53 detached inventory incomplete")
    return detached

def verify(root):
    rows = parse_manifest(local_file(root, MANIFEST).read_bytes())
    baseline = (Path(__file__).parent / "historical_paths.txt").read_text(encoding="utf-8").splitlines()
    check(set(baseline) <= set(rows), "Known published files missing from manifest")
    actual = set()
    for p in root.rglob("*"):
        rel = p.relative_to(root)
        if rel.parts[0] == ".git" or ("__pycache__" in rel.parts and (p.is_dir() or p.suffix == ".pyc")):
            continue
        check(not p.is_symlink(), f"Symlink forbidden: {rel}")
        if p.is_file() and rel.as_posix() != MANIFEST:
            actual.add(rel.as_posix())
    check(actual == set(rows), f"Inventory differs: missing={sorted(set(rows)-actual)}, unlisted={sorted(actual-set(rows))}")
    archives = {}
    index = "AUDIT_PUBLICATION_S52.json"
    detached = {}
    if index in rows:
        index_path = local_file(root,index)
        check(sha(index_path) == rows[index], "Detached S52 index SHA mismatch")
        record = json.loads(index_path.read_text(encoding="utf-8"))
        check(record.get("format") == "TLOG_S52_DETACHED_V1", "Invalid S52 inventory format")
        for item in record["bundles"]:
            name=item["name"]
            check(re.fullmatch(r"S52_[A-Za-z0-9_]+\.zip", name) and name in rows and name not in detached, f"Invalid S52 bundle: {name}")
            check(item["sha256"] == rows[name] and item["bytes"] == local_file(root,name).stat().st_size, f"S52 bundle metadata mismatch: {name}")
            detached[name] = item["member_sha256"]
        check(set(detached) == {n for n in rows if re.fullmatch(r"S52_[A-Za-z0-9_]+\.zip",n)}, "S52 detached inventory incomplete")
    # S53 adds a separately sealed inventory without altering any S52/historical expectations.
    detached.update(s53_inventory(root, rows))
    for name, expected in rows.items():
        path = local_file(root, name)
        check(sha(path) == expected, f"SHA-256 mismatch: {name}")
        if path.suffix == ".zip":
            archives[name] = zip_rows(path,detached=detached.get(name))
    print(f"PASS: {len(rows)} public files, {sum(map(len, archives.values()))} archive entries, SHA-256 and CRC")
    return rows, archives

def prepare(root, work, supplementary=False):
    rows, archives = verify(root)
    check(not work.exists(), f"Work directory must not exist: {work}")
    check(not work.is_relative_to(root), "Work directory must be outside repository")
    selected = BUNDLES + (SUPPLEMENTARY if supplementary else ())
    combined = []
    for name in selected:
        check(name in archives, f"Missing S45 bundle: {name}")
        combined.extend(archives[name])
    namespace(combined)
    check(all(n.startswith("S45/") for b in BUNDLES for n in archives[b]), "Unexpected S45 bundle prefix")
    if supplementary:
        check(all(re.match(r"S(?:2[5-9]|3[0-9]|4[0-5])/", n) for b in SUPPLEMENTARY for n in archives[b]),
              "Unexpected supplemental evidence prefix")
    for name, (_, digest) in SOURCES.items():
        check(rows.get(name) == digest, f"Unexpected frozen source hash: {name}")
    work.mkdir(parents=True)
    for name in selected:
        with zipfile.ZipFile(local_file(root, name)) as z:
            retained = work / "archive_manifests" / name / ZIP_MANIFEST
            retained.parent.mkdir(parents=True)
            raw = z.read(ZIP_MANIFEST)
            check(parse_manifest(raw) == archives[name], f"Retained manifest changed: {name}")
            retained.write_bytes(raw)
            for entry, digest in archives[name].items():
                dest = work / entry
                dest.parent.mkdir(parents=True, exist_ok=True)
                with z.open(entry) as f, dest.open("xb") as g:
                    shutil.copyfileobj(f, g)
                check(sha(dest) == digest, f"Extracted hash mismatch: {entry}")
    for name, (directory, digest) in SOURCES.items():
        p = work / directory / name
        p.parent.mkdir(parents=True, exist_ok=True)
        with local_file(root, name).open("rb") as f, p.open("xb") as g:
            shutil.copyfileobj(f, g)
        check(sha(p) == digest, f"Copied hash mismatch: {name}")
    print(f"Prepared {len(combined)} archive files + {len(SOURCES)} frozen sources; preserved {len(selected)} separate archive manifests: {work}")

def execute(work, argv, env):
    print("+", " ".join(argv), flush=True)
    subprocess.run([sys.executable, *argv], cwd=work, env=env, check=True)

def smoke(root, work, native_full=False):
    prepare(root, work)
    env = dict(os.environ, PYTHONHASHSEED="0", PYTHONOPTIMIZE="", PYTHONDONTWRITEBYTECODE="1",
               OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")
    for script, output in (("S45/root/c4_exact.py", "S45/root/c4_exact.json"),
                           ("S45/relations/analytic_contract.py", "S45/relations/analytic_contract.json"),
                           ("S45/blackbox/replay_saved_panels.py", "S45/blackbox/saved_panels_replay.json")):
        expected = sha(work / output)
        execute(work, [script], env)
        check(sha(work / output) == expected, f"Replay differs: {output}")
        print(f"Exact replay: {output} ({expected})")
    u = "S45/universal/TLog_V2_6_1_Candidate_Pipeline_Universel.py"
    b = "S45/blackbox/Tlog_Blackbox_V7_1_Candidate.py"
    execute(work, [u, "--verify"], env)
    execute(work, [u, "--selftest-fast"], env)
    execute(work, [b, "--selftest"], env)
    if native_full:
        execute(work, [u, "--self-test", "--output", "native_selftest_replay.json"], env)
        report = json.loads((work / "native_selftest_replay.json").read_text())
        check(report.get("all_passed") is True, "Native full selftest failed")
        print(f"Native full self-test passed: {report.get('passed')}/{report.get('total')}")
    # Actual fresh-bank computations: independently regenerate the fast synthetic helper/rank bank.
    out = work / "smoke_new"
    execute(work, ["S45/blackbox/bench_s45.py", "fast", "--out", str(out), "--workers", "1"], env)
    files = sorted(out.glob("*.json"))
    check(files, "Synthetic bank produced no JSON")
    for p in files:
        archived = work / "S45/blackbox/results" / p.name
        check(archived.is_file() and sha(archived) == sha(p), f"Synthetic bank differs: {p.name}")
        print(f"Exact fresh synthetic calculation: {p.name} ({sha(p)})")
    # Full observed feature extraction and 3 x 20 newly generated null draws,
    # on one original frozen trajectory (not an additional inferential test).
    one_case = (
        "from pathlib import Path; import sys; "
        "sys.path.insert(0,'S45/blackbox'); "
        "from bench_s45 import run_one,dump; "
        "dump(Path('smoke_new/white_00.json'),run_one((0,0)))"
    )
    execute(work, ["-c", one_case], env)
    trace = out / "white_00.json"
    check(sha(trace) == sha(work / "S45/blackbox/results/traces/white_00.json"),
          "Fresh frozen trajectory differs")
    print(f"Exact fresh synthetic trajectory: white_00.json ({sha(trace)})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=ROOT)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("verify")
    for op in ("prepare", "smoke"):
        a = sub.add_parser(op)
        a.add_argument("--work-dir", required=True, type=Path)
        if op == "smoke":
            a.add_argument("--native-full", action="store_true")
        else:
            a.add_argument("--with-supplementary", action="store_true", help="Include six audited synthetic-evidence bundles")
    args = parser.parse_args()
    try:
        root = args.repo.resolve()
        if args.cmd == "verify":
            verify(root)
        elif args.cmd == "prepare":
            prepare(root, args.work_dir.resolve(), args.with_supplementary)
        else:
            smoke(root, args.work_dir.resolve(), args.native_full)
    except (VerificationError, zipfile.BadZipFile, OSError, ValueError, UnicodeError, subprocess.CalledProcessError) as e:
        print(f"FAIL: {e}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
