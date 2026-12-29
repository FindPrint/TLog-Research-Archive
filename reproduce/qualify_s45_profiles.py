#!/usr/bin/env python3
"""Independent exact S45 profile qualification. No historical baseline is overwritten.

This is a candidate companion, not the historical smoke entry point and not a
replacement for a required GitHub control without explicit governance approval.
The reference values were previously sealed in S66 and S84, before this script.
"""
from __future__ import annotations
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import subprocess
import sys

PIN = "efae97b02e8db79891c33d49a8e00188cff0c6e1"
INPUTS = {
    "reproduce/reproduce.py":"a35ca40f0a6eb79eb94d9ce50b7efd694facefb091c2a74d4f9bbda8a3b33fe8",
    "MANIFEST_PUBLICATION.sha256":"b2fcd4801fbedb941e397ad1baa1bd2c3d3034a3a7ae24db38401ce6e2bca199",
    "reproduce/requirements-linux-x86_64-cp312.sha256.txt":"3f0c6cc5c2c4b8062ed7628b8bc9883bd766cc046c97ff148670006e4c6e17ab",
}
EARLY = (
    ("S45/root/c4_exact.py","S45/root/c4_exact.json","8370d0ab62fd1d5be0bd31a6365bc67c425096d7d563a58e9939690403b167dc"),
    ("S45/relations/analytic_contract.py","S45/relations/analytic_contract.json","506d56153133bb2829695b62482781aa8078f7c9f90e7d53b5ac71c4bb03ef50"),
    ("S45/blackbox/replay_saved_panels.py","S45/blackbox/saved_panels_replay.json","1b90af141ccc35fb770671743b81a2aacb2d25fbe82931008ede4c8d0bbd4b16"),
)
HIST = {"helpers.json":"a4c2d03a6f13a8ca0d10d2fe959cfeb3d42f6c01ccad6bf7d333de8bbb7c913a","ranks.json":"b46d478dd5262e445f5bd4a75df8d712a1aee639fa2485523dfcefb3e2981773","white_00.json":"1b9e769dd37b88efadfd44af74bdffb1bda6c72de0763fc16425e15fc36eaafc"}
# From S84 private capture and public audit, not fitted to S85 or S86 CI.
AVX2 = {"helpers.json":"51ba2739684a0f16930e9c57861e60bd9dc8bf0883c88dc66a8c1ebbd7503104","ranks.json":HIST["ranks.json"],"white_00.json":"6a51ad85147d709296917be9cc6e23feceb45a9307958b9ec0776998d4d5d7d5"}
OVERRIDES=("OPENBLAS_CORETYPE","NPY_DISABLE_CPU_FEATURES","NPY_ENABLE_CPU_FEATURES","LD_PRELOAD")
DISPATCH="AVX512F,AVX512CD,AVX512_SKX,AVX512_CLX,AVX512_CNL,AVX512_ICL"
PROBE = r"""
import json, platform
import numpy as np, scipy, scipy.linalg
from threadpoolctl import threadpool_info
from numpy._core._multiarray_umath import __cpu_features__ as f, __cpu_dispatch__ as d
np.dot(np.ones((3,3)),np.ones((3,3))); scipy.linalg.blas.dgemm(1.,np.ones((3,3)),np.ones((3,3)))
print(json.dumps(dict(python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,cpu_features=f,cpu_dispatch=list(d),pools=[dict(architecture=p.get('architecture'),internal_api=p.get('internal_api'),num_threads=p.get('num_threads'),version=p.get('version')) for p in threadpool_info()]),sort_keys=True))
"""
def sha(p:Path)->str:
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def require(cond,msg):
    if not cond:raise RuntimeError(msg)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--history",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--profile",choices=("historical-native","haswell-avx2-s84"),required=True)
    a=p.parse_args(); hist=a.history.resolve(); out=a.out.resolve()
    require(not out.exists() and not out.is_relative_to(hist),"New output outside immutable history required")
    require(all(not os.environ.get(k) for k in OVERRIDES),"Inherited dispatch or preload override forbidden")
    for n,h in INPUTS.items():require(sha(hist/n)==h,"Historical input hash mismatch: "+n)
    out.mkdir(parents=True)
    env=dict(os.environ,OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",NUMEXPR_NUM_THREADS="1",PYTHONHASHSEED="0",PYTHONDONTWRITEBYTECODE="1",PYTHONOPTIMIZE="")
    result={"profile":a.profile,"historical_pin":PIN,"expected":HIST if a.profile=="historical-native" else AVX2,"historical_expected":HIST,"historical_expected_unchanged":True,"observed":{},"early_observed":{},"status":"FAILED","historical_exact":False,"profile_exact":False}
    def probe(e):
        r=subprocess.run([sys.executable,"-c",PROBE],env=e,cwd=hist,capture_output=True,text=True,check=True)
        return json.loads(r.stdout)
    def run(label,argv,cwd=hist):
        with (out/(label+".log")).open("wb") as f:
            c=subprocess.run([sys.executable,*argv],env=env,cwd=cwd,stdout=f,stderr=subprocess.STDOUT)
        require(c.returncode==0,f"{label} failed (exit {c.returncode})")
    try:
        pre=probe(env)
        result["pre_dispatch"]=pre
        require(pre["python"].startswith("3.12.") and pre["numpy"]=="2.3.5" and pre["scipy"]=="1.17.0","Unsupported runtime version")
        if a.profile=="haswell-avx2-s84":
            require(platform.system()=="Linux" and platform.machine()=="x86_64","Linux x86_64 required")
            # Never force an unsupported ISA. Validate every exposed logical CPU and NumPy's OS-aware feature flags.
            flags=[set(v.partition(":")[2].split()) for v in Path("/proc/cpuinfo").read_text().splitlines() if v.startswith("flags")]
            req={"avx","avx2","fma","f16c","bmi1","bmi2"}
            require(flags and all(req<=f for f in flags),"Haswell ISA not exposed")
            require(all(pre["cpu_features"].get(f,False) for f in ("AVX","AVX2","FMA3","F16C")),"NumPy does not expose required CPU features")
            env["OPENBLAS_CORETYPE"]="Haswell"
            # Disable all available NumPy-dispatched AVX512 families. Avoid setting an unsupported feature string.
            disable=[v for v in pre["cpu_dispatch"] if v.startswith("AVX512") and pre["cpu_features"].get(v,False)]
            if disable:env["NPY_DISABLE_CPU_FEATURES"]=",".join(disable)
            result["disabled_features"]=disable
        post=probe(env);result["effective_dispatch"]=post
        pools=[o for o in post["pools"] if o["internal_api"]=="openblas"]
        require(len(pools)>=2 and all(q["num_threads"]==1 for q in pools),"Both OpenBLAS pools must be single-threaded")
        if a.profile=="haswell-avx2-s84":
            require(all(q["architecture"]=="Haswell" for q in pools),"Haswell dispatch did not take effect")
            require(not any(post["cpu_features"].get(v,False) for v in post["cpu_dispatch"] if v.startswith("AVX512")),"Unexpected active AVX512 dispatch")
        run("test_reproduce",["-O","tests/test_reproduce.py"])
        work=out/"work"
        # Original historical prepare verifies all manifests and extracts the exact locked assets.
        run("prepare",["reproduce/reproduce.py","prepare","--work-dir",str(work)])
        for i,(script,output,expected) in enumerate(EARLY):
            require(sha(work/output)==expected,"Historical early reference mismatch before execution")
            run(f"early_{i}",[script],cwd=work)
            result["early_observed"][output]=sha(work/output)
            require(result["early_observed"][output]==expected,"Early result differs: "+output)
        u="S45/universal/TLog_V2_6_1_Candidate_Pipeline_Universel.py";b="S45/blackbox/Tlog_Blackbox_V7_1_Candidate.py"
        for label,args in (("universal_verify",[u,"--verify"]),("universal_selftest",[u,"--selftest-fast"]),("blackbox_selftest",[b,"--selftest"])):
            run(label,args,cwd=work)
        # Original computational entrypoints, complete, with the profile hashes frozen independently in S84.
        computed=work/"smoke_new"
        run("fresh_bank",["S45/blackbox/bench_s45.py","fast","--out",str(computed),"--workers","1"],cwd=work)
        require({x.name for x in computed.glob("*.json")}=={"helpers.json","ranks.json"},"Unexpected bank file set")
        run("fresh_white",["-c","from pathlib import Path; import sys; sys.path.insert(0,'S45/blackbox'); from bench_s45 import run_one,dump; dump(Path('smoke_new/white_00.json'),run_one((0,0)))"],cwd=work)
        require({x.name for x in computed.glob("*.json")}==set(HIST),"Unexpected final file set")
        result["observed"]={n:sha(computed/n) for n in HIST}
        result["historical_exact"]=result["observed"]==HIST
        result["profile_exact"]=result["observed"]==result["expected"]
        require(result["profile_exact"],"Exact profile hashes differ; never accept by tolerance")
        result["status"]="HISTORICAL_BYTE_EXACT" if result["historical_exact"] else "DISTINCT_AVX2_BYTE_EXACT_NOT_HISTORICAL"
    except (RuntimeError,OSError,ValueError,subprocess.CalledProcessError) as exc:
        result["error"]=str(exc)
    (out/"qualification.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(result["status"])
    return 0 if result["profile_exact"] and result["status"]!="FAILED" else 1
if __name__=="__main__":raise SystemExit(main())
