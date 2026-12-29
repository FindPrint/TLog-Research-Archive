#!/usr/bin/env python3
"""Approved two-profile CI contract. Run the unmodified historical smoke AND
an independently frozen AVX2 full replay. Do not equate alternate hashes
with historical byte identity. Unknown native failures are fatal.
"""
from __future__ import annotations
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
import qualify_s45_profiles as q

QUALIFIER_SHA = "f3b7cc99614630bc8c59b70fc9301dd25824fb90fb14be5ac70afd870b4b9c3a"
EXPECTED_KNOWN_FAILURE = "FAIL: Synthetic bank differs: helpers.json"

def recognized_avx2_native(runtime):
    pools = [p for p in runtime.get("pools", []) if p.get("internal_api") == "openblas"]
    flags = runtime.get("cpu_features", {})
    dispatch = runtime.get("cpu_dispatch", [])
    return (
        runtime.get("python", "").startswith("3.12.")
        and runtime.get("numpy") == "2.3.5" and runtime.get("scipy") == "1.17.0"
        and len(pools) == 2 and all(p.get("architecture") == "Haswell" and p.get("num_threads") == 1 for p in pools)
        and all(flags.get(name, False) for name in ("AVX","AVX2","FMA3","F16C"))
        and not any(flags.get(name, False) for name in dispatch if name.startswith("AVX512"))
    )

def classify_native(exit_code, runtime, early, observed, log):
    expected_early = {path: digest for _,path,digest in q.EARLY}
    if early != expected_early:
        return "FAIL_EARLY_HISTORY"
    if exit_code == 0 and observed == q.HIST:
        return "HISTORICAL_BYTE_EXACT"
    # Exact old command stops after the first mismatch on this lower ISA.
    # A different step, hash, exit code, file set or runtime cannot qualify.
    if (
        exit_code == 1 and recognized_avx2_native(runtime)
        and observed == {k:q.AVX2[k] for k in ("helpers.json","ranks.json")}
        and log.rstrip().splitlines()[-1:] == [EXPECTED_KNOWN_FAILURE]
        and [line for line in log.splitlines() if line.startswith("FAIL:")] == [EXPECTED_KNOWN_FAILURE]
    ):
        return "HISTORICAL_NOT_BYTE_EXACT_KNOWN_AVX2"
    return "FAIL_UNQUALIFIED_NATIVE_RESULT"

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--history",required=True,type=Path)
    p.add_argument("--out",required=True,type=Path)
    a=p.parse_args();hist=a.history.resolve();out=a.out.resolve()
    q.require(not out.exists() and not out.is_relative_to(hist),"New output directory outside immutable history required")
    q.require(all(not os.environ.get(k) for k in q.OVERRIDES),"Inherited dispatch override forbidden")
    q.require(q.sha(Path(q.__file__))==QUALIFIER_SHA,"Qualifier pin mismatch")
    for path,digest in q.INPUTS.items():
        q.require(q.sha(hist/path)==digest,"Historical input pin mismatch: "+path)
    env=dict(os.environ,OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",NUMEXPR_NUM_THREADS="1",PYTHONHASHSEED="0",PYTHONDONTWRITEBYTECODE="1",PYTHONOPTIMIZE="")
    out.mkdir()
    record={"contract":"S45_TWO_EXACT_PROFILES_V1","historical_pin":q.PIN,"historical_reference_unchanged":True,"accepted":False}
    try:
        runtime=json.loads(subprocess.run([sys.executable,"-c",q.PROBE],env=env,cwd=hist,capture_output=True,text=True,check=True).stdout)
        q.require(runtime["python"].startswith("3.12.") and runtime["numpy"]=="2.3.5" and runtime["scipy"]=="1.17.0","Unqualified runtime versions")
        record["native_runtime"]=runtime
        work=out/"historical"
        with (out/"historical.log").open("wb") as f:
            code=subprocess.run([sys.executable,"reproduce/reproduce.py","smoke","--work-dir",str(work)],cwd=hist,env=env,stdout=f,stderr=subprocess.STDOUT).returncode
        log=(out/"historical.log").read_text(encoding="utf8",errors="strict")
        early={path:q.sha(work/path) for _,path,_ in q.EARLY if (work/path).is_file()}
        observed={p.name:q.sha(p) for p in (work/"smoke_new").glob("*.json") if p.is_file()}
        state=classify_native(code,runtime,early,observed,log)
        record.update(native_status=state,native_exit=code,native_early=early,native_observed=observed,historical_exact=state=="HISTORICAL_BYTE_EXACT")
        print(f"Original immutable S45 execution: {state}, original exit={code}",flush=True)
        # Run independent *complete* pinned AVX2 profile even if historical
        # succeeded. Native unknown failures cannot be rescued by its result.
        with (out/"avx2.log").open("wb") as f:
            replay_code=subprocess.run([sys.executable,str(Path(q.__file__).resolve()),"--history",str(hist),"--out",str(out/"avx2"),"--profile","haswell-avx2-s84"],env=env,cwd=hist,stdout=f,stderr=subprocess.STDOUT).returncode
        proof=json.loads((out/"avx2"/"qualification.json").read_text()) if (out/"avx2"/"qualification.json").is_file() else {}
        alt_ok=(replay_code==0 and proof.get("status")=="DISTINCT_AVX2_BYTE_EXACT_NOT_HISTORICAL" and proof.get("observed")==q.AVX2 and proof.get("early_observed")=={path:h for _,path,h in q.EARLY} and proof.get("profile_exact") is True and proof.get("historical_exact") is False)
        record.update(avx2_exit=replay_code,avx2_exact=alt_ok,avx2_status=proof.get("status"),avx2_observed=proof.get("observed"))
        print(f"Independent full AVX2 profile: {record['avx2_status']}, exit={replay_code}",flush=True)
        record["accepted"]=state in ("HISTORICAL_BYTE_EXACT","HISTORICAL_NOT_BYTE_EXACT_KNOWN_AVX2") and alt_ok
    except (RuntimeError, ValueError, OSError, subprocess.CalledProcessError, KeyError) as exc:
        record["error"]=str(exc)
    (out/"ci_result.json").write_text(json.dumps(record,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:record.get(k) for k in ("contract","native_status","historical_exact","avx2_status","avx2_exact","accepted","error")},sort_keys=True))
    return 0 if record["accepted"] else 1
if __name__=="__main__":raise SystemExit(main())
