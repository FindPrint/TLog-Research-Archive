#!/usr/bin/env python3
"""Replay only the historical S45 fast synthetic bank + white_00, unchanged source.
A restricted dispatch is a controlled diagnostic, never an alternate acceptance gate.
Do not force a higher ISA; Haswell is only selected for CPU capability already exposed.
"""
import argparse, hashlib, json, os, pathlib, platform, subprocess, sys
from compare_s45 import sha, compare_file, S45_HASH
P=pathlib.Path
HERE=P(__file__).resolve().parent
FROZEN=HERE/'frozen'
SOURCES={
    'S45/blackbox/bench_s45.py':'ca323011f3e94bb5062e21e978777f16cb1e8d306397b0be5175585802ae2fd5',
    'S45/blackbox/Tlog_Blackbox_V7_1_Candidate.py':'942aa3a1cd36bc2860f5a9dcb48c8a1cbc8e457fd184acd50555f734cfac03f4',
    'S44_recovered/Tlog_Blackbox_V7_Candidate.py':'42f36bb75fa2ef17af4d9e4821538ceae53193699af184acdc8f1968e56ba13b',
}
DISABLE="AVX512F,AVX512CD,AVX512_SKX,AVX512_CLX,AVX512_CNL,AVX512_ICL"
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',required=True,type=P)
    p.add_argument('--profile',choices=('native','coreonly','simdonly','match-ci'),default='native');a=p.parse_args()
    out=a.out.resolve()
    if out.exists():raise ValueError("new output directory required")
    for k,v in SOURCES.items():
        if sha(FROZEN/k)!=v:raise ValueError("historical source mismatch "+k)
    for k,v in S45_HASH.items():
        if sha(HERE/'reference'/k)!=v:raise ValueError("historical reference mismatch "+k)
    env=dict(os.environ,OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",NUMEXPR_NUM_THREADS="1",PYTHONHASHSEED="0",PYTHONDONTWRITEBYTECODE="1",PYTHONOPTIMIZE="")
    # Refuse inherited dispatch overrides so each profile is exactly documented.
    for k in ('OPENBLAS_CORETYPE','NPY_DISABLE_CPU_FEATURES','NPY_ENABLE_CPU_FEATURES'):
        if env.get(k):raise ValueError(f"remove inherited {k}")
    if a.profile!='native':
        if platform.system()!="Linux" or platform.machine()!="x86_64":raise ValueError("diagnostic profiles require Linux x86_64")
        from numpy._core._multiarray_umath import __cpu_features__ as features
        if a.profile in ('coreonly','match-ci'):
            required=("AVX","AVX2","FMA3","F16C")
            if not all(features.get(k,False) for k in required):
                raise ValueError("Haswell profile refused: ISA not exposed")
            # Linux CPU capability witness for every participating logical CPU.
            flags=[set(s.partition(':')[2].split()) for s in P('/proc/cpuinfo').read_text().splitlines() if s.startswith("flags")]
            if not flags or not all({"avx","avx2","fma","f16c","bmi1","bmi2"}<=f for f in flags):raise ValueError("CPU flags insufficient for Haswell diagnostic")
            env["OPENBLAS_CORETYPE"]="Haswell"
        if a.profile in ('simdonly','match-ci'):
            env["NPY_DISABLE_CPU_FEATURES"]=",".join(s for s in DISABLE.split(",") if features.get(s,False))
    out.mkdir()
    cmd=[sys.executable,'-c', 'import json, platform, numpy, scipy; from numpy._core._multiarray_umath import __cpu_features__; from threadpoolctl import threadpool_info; print(json.dumps({"python":platform.python_version(),"numpy":numpy.__version__,"scipy":scipy.__version__,"machine":platform.machine(),"system":platform.system(),"cpu_features":__cpu_features__,"pools":[{"architecture":v.get("architecture"),"version":v.get("version"),"num_threads":v.get("num_threads"),"internal_api":v.get("internal_api")} for v in threadpool_info()]},sort_keys=True))']
    config=json.loads(subprocess.check_output(cmd,env=env,text=True))
    if a.profile in ('coreonly','match-ci') and not any(v.get('architecture')=='Haswell' for v in config["pools"]):
        raise ValueError("requested Haswell profile not observed")
    if a.profile in ('simdonly','match-ci') and any(config["cpu_features"].get(s,False) for s in DISABLE.split(",")):
        raise ValueError("requested reduced SIMD profile not observed")
    if not config["pools"] or any(v["num_threads"]!=1 for v in config["pools"] if v["internal_api"]=="openblas"):
        raise ValueError("single-thread OpenBLAS qualification failed")
    config['profile']=a.profile
    config['native_strict_reference_environment_candidate']=(a.profile=='native' and any(v.get('architecture')=='SkylakeX' for v in config["pools"]) and all(config["cpu_features"].get(s,False) for s in DISABLE.split(",")) and config["numpy"]=="2.3.5" and config["scipy"]=="1.17.0" and config["python"]=="3.12.16")
    (out/'profile_runtime.json').write_text(json.dumps(config,indent=2,sort_keys=True)+"\n")
    subprocess.run([sys.executable,'S45/blackbox/bench_s45.py','fast','--out',str(out),'--workers','1'],cwd=FROZEN,env=env,check=True)
    one_case="from pathlib import Path; import sys; sys.path.insert(0,'S45/blackbox'); from bench_s45 import run_one,dump; dump(Path(sys.argv[1]),run_one((0,0)))"
    subprocess.run([sys.executable,'-c',one_case,str(out/'white_00.json')],cwd=FROZEN,env=env,check=True)
    checks=[compare_file(k,HERE/'reference'/k,out/k) for k in S45_HASH]
    result=dict(profile=a.profile,strict_all_three_exact=all(v["strict_byte_exact"] for v in checks),files=checks,
      coverage="historical fast bank and one historical synthetic trajectory; not entire public smoke")
    (out/'comparison.json').write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+"\n")
    print(json.dumps({"strict_all_three_exact":result["strict_all_three_exact"],"profile":a.profile}))
    # Equal only when actual hashes equal. Diagnostics never amend the gate.
    return 0 if result["strict_all_three_exact"] else 1
if __name__=="__main__":raise SystemExit(main())
