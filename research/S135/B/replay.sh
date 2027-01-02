#!/usr/bin/env bash
set -euo pipefail
core="$(realpath "$1")";out="$(realpath -m "$2")";mkdir -p "$out"
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
sha256sum -c GEL_PROTOCOL.sha256
sha256sum -c GEL_ANALYZE.sha256
python generate.py "$out/raw.npz"
python measure.py "$core" "$out/raw.npz" "$out/measurements.json" --workers 2
python analyze.py "$out/measurements.json" "$out/results.json"
python oracle.py "$core" "$out/raw.npz" "$out/measurements.json" "$out/results.json" "$out/oracle.json"
python aligned_active.py "$core" "$out/raw.npz" "$out/aligned_active.json"
python entrypoints.py "$core" "$out/raw.npz" "$out/entrypoints.json"
python tie_diagnostic.py "$out/raw.npz" "$out/oracle.json" "$out/tie_diagnostic.json"
