#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum -c FROZEN.sha256 DEV.sha256 HELD.sha256
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python run.py DEV --out "$tmp"
python run.py HELD --out "$tmp"
for f in DEV/{BATTERIES,FITS,MODEL,RESULTS}.json DEV/SCALE.csv HELD/{BATTERIES,FITS,RESULTS}.json HELD/SCALE.csv; do
  cmp "$f" "$tmp/$f"
  echo "$f EXACT"
done
python audit.py
