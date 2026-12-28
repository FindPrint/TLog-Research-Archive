#!/bin/sh
# Rejeu complet à partir de la source officielle, dans une copie privée.
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$here"
mono=${1:-TLog_V3_2_7_Universel_Candidate.py}
if [ ! -e "$mono" ]; then
  curl -fsSL 'https://github.com/FindPrint/TLog-Research-Archive/releases/download/s81-conditional-contract-visual-human-audit/TLog_V3_2_7_Universel_Candidate.py' -o "$mono"
fi
printf '%s  %s\n' 'c4e57f77765be01bc916511a8594363372b2fee77524cb815d8f1f5c23a5bdd7' "$mono" | sha256sum -c -
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python run.py selftest
python run.py dev --raw raw --mono "$mono" --out dev_full_replay --workers 2
python run.py held --raw raw --mono "$mono" --out held_full_replay --fit dev_full_replay/fit.json --workers 2 --permit REMOTE_PREHELD_EXACT_READBACK_GO
python - <<'PY'
from pathlib import Path
import json,hashlib
source=Path('replay_verification.json')
for r in json.loads(source.read_text()):
    p=Path(r['path']); q=Path(p.parts[0]+'_full_replay') / Path(*p.parts[1:])
    actual=hashlib.sha256(q.read_bytes()).hexdigest()
    if actual != r['sha256']:raise SystemExit('replay mismatch: '+str(q))
    print(q,'OK')
PY
echo "Source and all scientific result files verified. Complete endpoint labels remain local."
