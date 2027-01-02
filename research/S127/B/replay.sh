#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
core=$(realpath "$1")
dest=$(realpath -m "$2")
mkdir -p "$dest"
sha256sum -c GEL_PROTOCOL.sha256
python generate.py "$dest/raw.npz"
python measure.py "$core" "$dest/raw.npz" "$dest/measurements.json" "$dest/measurement_summary.json" --workers 2
python analyze.py "$dest/measurements.json" "$dest/results.json" --workers 2
python diagnostic.py "$dest/raw.npz" "$dest/measurements.json" "$dest/diagnostic.json"
python numeric_diagnostic.py "$dest/measurements.json" "$dest/numeric_diagnostic.json"
python scaling_sensitivity.py "$dest/measurements.json" "$dest/scaling_sensitivity.json"
python audit.py "$core" "$dest/raw.npz" "$dest/measurements.json" "$dest/results.json" "$dest/diagnostic.json" "$dest/audit.json"
for f in measurement_summary.json results.json diagnostic.json numeric_diagnostic.json scaling_sensitivity.json audit.json; do cmp "$f" "$dest/$f"; done
