#!/usr/bin/env bash
set -euo pipefail
core="$(realpath "$1")";out="$(realpath -m "$2")";mkdir -p "$out"
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
sha256sum -c GEL_PROTOCOL.sha256
python generate.py "$out/raw.npz"
python measure.py "$core" "$out/raw.npz" "$out/measurements.json" "$out/measurement_summary.json" --workers 2
python analyze.py "$out/measurements.json" "$out/models.json" --workers 2
python conditional_mc.py "$core" "$out/raw.npz" "$out/conditional_mc.json"
python audit.py "$core" "$out/raw.npz" "$out/measurements.json" "$out/models.json" "$out/conditional_mc.json" "$out/audit.json" "$out/aggregate.json"
