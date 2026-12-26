#!/usr/bin/env bash
set -euo pipefail
profile=$1
vendor=$2
candidate=$3
digest=$4
out=$5
dir=$(cd "$(dirname "$0")" && pwd)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
if [[ "$profile" == portable_haswell_avx2 ]]; then
 export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F,AVX512CD,AVX512_SKX,AVX512_CLX,AVX512_CNL,AVX512_ICL,AVX512_SPR
elif [[ "$profile" == historical_skylakex ]]; then
 export OPENBLAS_CORETYPE=SkylakeX; unset NPY_DISABLE_CPU_FEATURES
else
 echo "Unknown explicit profile" >&2; exit 2
fi
python "$dir/candidate_cases.py" --candidate "$candidate" --expected-sha "$digest" --profile "$profile" --require-vendor "$vendor" --out "$out"
