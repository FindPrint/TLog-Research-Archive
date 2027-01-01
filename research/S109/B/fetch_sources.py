#!/usr/bin/env python3
"""Retrieve only the five compact, attributed CC-BY-4.0 source files, then verify."""
import argparse
import hashlib
from pathlib import Path
import subprocess

from analysis_s109_b import SOURCES

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for name, (uid, expected) in SOURCES.items():
        target = args.out / name
        if target.exists():
            assert hashlib.sha256(target.read_bytes()).hexdigest() == expected, f"Original exists with wrong digest: {target}"
        else:
            tmp = args.out / (name + ".download")
            assert not tmp.exists(), f"Remove or preserve partial download first: {tmp}"
            subprocess.run(["curl", "-fLsS", "--max-time", "120", f"https://datashare.ed.ac.uk/bitstreams/{uid}/download", "-o", str(tmp)], check=True)
            assert hashlib.sha256(tmp.read_bytes()).hexdigest() == expected, f"SHA256 mismatch: {tmp}"
            tmp.rename(target)
        print(name, "SHA256 OK")
