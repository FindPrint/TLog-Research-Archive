#!/usr/bin/env bash
set -euo pipefail
core="$(realpath "$1")";out="$(realpath -m "$2")";mkdir -p "$out"
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
sha256sum -c GEL_PROTOCOL.sha256
python generate.py "$out/raw.npz"
python measure.py "$core" "$out/raw.npz" "$out/measurements.json" "$out/measurement_summary.json" --workers 2
python analyze.py "$out/measurements.json" "$out/raw.npz" "$out/models.json" --workers 2
python audit.py "$core" "$out/raw.npz" "$out/measurements.json" "$out/models.json" "$out/audit.json" "$out/aggregate.json"
python return_control.py "$out/return_control.json"
python diagnostic.py "$out/raw.npz" "$out/models.json" "$out/aggregate.json" "$out/diagnostic.json"
python diagnostic_families.py "$out/measurements.json" "$out/diagnostic_families.json"
