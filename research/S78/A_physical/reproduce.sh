#!/usr/bin/env bash
set -euo pipefail
# Usage: bash reproduce.sh /absolute/path/TLog_V3_2_5_Universel_Candidate.py fresh_directory
mono=$(realpath "$1")
dest=$2
test ! -e "$dest"
mkdir -p "$dest/raw"
here=$(dirname "$(realpath "$0")")
for f in protocol.json s78a.py read_archive.py SOURCE_ARCHIVES.sha256 PROTOCOL_FROZEN.sha256 FIT_FROZEN.sha256 SOURCE_FR.md audit_s78a.py;do cp "$here/$f" "$dest/$f";done
cd "$dest"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
for f in modified_M1 modified_M3 modified_M4 modified_M2-M5 modified_M3-M4 modified_M3-M5;do
  curl -fSL --retry 1 "https://info.ippt.gov.pl/~ljank/benchmark/$f.7z" -o "raw/$f.7z"
done
sha256sum -c SOURCE_ARCHIVES.sha256
python s78a.py dev --mono "$mono" --jobs 2
# Strict same-environment checks. Any mismatch stops; don't regenerate frozen fit or call it exact.
sha256sum -c FIT_FROZEN.sha256
token=$(sha256sum FIT_FROZEN.sha256 | cut -d' ' -f1)
python s78a.py held --mono "$mono" --jobs 2 --token "$token"
python s78a.py replay
python audit_s78a.py --raw
for f in HELD.json HELD_audit.json predictions.json results.json C7_HELD_ENVELOPE.json;do cmp "$f" "$here/$f";done
