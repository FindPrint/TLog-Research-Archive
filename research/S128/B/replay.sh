#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
core=$(realpath "$1")
dest=$(realpath -m "$2")
mkdir -p "$dest"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c GEL_PROTOCOL.sha256
python generate.py "$dest/raw.npz"
python measure.py "$core" "$dest/raw.npz" "$dest/measurements.json" "$dest/measurement_summary.json" --workers 2
python analyze.py "$dest/measurements.json" "$dest/results.json" --workers 2
python diagnostic.py "$dest/measurements.json" "$dest/diagnostic.json"
python ar_control.py "$core" "$dest/ar_control.json"
python audit.py "$core" "$dest/raw.npz" "$dest/measurements.json" "$dest/results.json" "$dest/diagnostic.json" "$dest/ar_control.json" "$dest/audit.json"
for f in measurement_summary.json results.json diagnostic.json ar_control.json audit.json; do cmp "$f" "$dest/$f"; done
