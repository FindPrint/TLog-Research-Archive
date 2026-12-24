#!/usr/bin/env python3
"""Retrieve one explicitly listed, SHA-256 pinned source archive. Never unzip or publish."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import urllib.request

REGISTRY = Path(__file__).with_name("SOURCES.json")

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("id", nargs="?")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--output-dir", type=Path, default=None)
    parser.add_argument("--accept-source-terms", action="store_true", help="Confirm review of source terms; does not grant rights")
    parser.add_argument("--timeout", type=int, default=90)
    args = parser.parse_args()
    rows = {r["id"]: r for r in json.loads(REGISTRY.read_text(encoding="utf-8"))}
    if args.list:
        for k, r in rows.items():
            print(f"{k}: {'pinned file' if r['direct_download_url'] else 'see campaign'} | {r['title']}")
        return
    if args.id not in rows:
        parser.error("unknown source id (use --list)")
    r = rows[args.id]
    print(r["primary_url"], r["license"], r["license_evidence"], sep="\n")
    if not r["direct_download_url"] or not re.fullmatch(r"[0-9a-f]{64}", r["sha256"]):
        parser.error(f"not a single pinned file; consult {r['public_archive']} / {r['reproduction_reference']}")
    if not args.accept_source_terms:
        parser.error("review source conditions, then pass --accept-source-terms")
    if args.output_dir is None:
        parser.error("--output-dir required (private storage outside public repository)")
    out = args.output_dir.resolve()
    repo = REGISTRY.parent.parent.resolve()
    if out == repo or repo in out.parents:
        parser.error("raw source storage inside public repository is disallowed")
    out.mkdir(mode=0o700, parents=True, exist_ok=True)
    ext = ".csv" if r["direct_download_url"].endswith(".csv") else ".zip"
    dest = out / (args.id + ext)
    if dest.exists():
        if digest(dest) == r["sha256"]:
            print(f"VERIFIED {dest.name} {r['sha256']}")
            return
        raise SystemExit("existing file has incorrect checksum; will not overwrite")
    fd, tmpname = tempfile.mkstemp(dir=out, prefix=".partial-")
    tmp = Path(tmpname)
    try:
        with os.fdopen(fd, "wb") as f, urllib.request.urlopen(r["direct_download_url"], timeout=args.timeout) as response:
            while (block := response.read(1024 * 1024)):
                f.write(block)
        actual = digest(tmp)
        if actual != r["sha256"]:
            raise SystemExit(f"checksum mismatch: expected {r['sha256']} got {actual}; file discarded")
        # Hard link is atomic and will fail if a competing retrieval created dest.
        os.link(tmp, dest)
        print(f"VERIFIED {dest.name} {actual}")
    finally:
        tmp.unlink(missing_ok=True)

if __name__ == "__main__":
    main()
