#!/usr/bin/env python3
"""Verify exact S136 candidate from the checked-out source in an isolated directory."""
from pathlib import Path
import argparse, hashlib, json
from verify_published_candidate import (
    LOCK_SHA, require, load_json, validate_config, check_source, validate_verification,
    run_candidate, count_tests,
)
def main():
    here=Path(__file__).resolve().parent
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--full",action="store_true")
    args=parser.parse_args()
    cfg=load_json((here/"candidate_ci_s136.json").read_bytes());validate_config(cfg)
    require(hashlib.sha256((here/"requirements-linux-x86_64-cp312.sha256.txt").read_bytes()).hexdigest()==LOCK_SHA,"Dependency lock changed")
    out=args.out.resolve();require(not out.exists(),"New output directory required")
    parent=here.parent/"research"/"S136"/"E"/cfg["filename"]
    raw=parent.read_bytes();check_source(raw,cfg)
    out.mkdir(parents=True)
    standalone=out/"standalone";standalone.mkdir()
    source=standalone/cfg["filename"];source.write_bytes(raw)
    validate_verification(run_candidate(source,"--verify",out),cfg)
    unified=count_tests(run_candidate(source,"--selftest-unified",out),cfg,False)
    full=count_tests(run_candidate(source,"--selftest-all",out),cfg,True) if args.full else None
    check_source(source.read_bytes(),cfg);check_source(parent.read_bytes(),cfg)
    report={"source":cfg["filename"],"sha256":cfg["sha256"],"mode":"CHECKOUT_EXACT_BYTES","verified":True,"unified_tests":unified,"all_tests":full,"physical_validation":False}
    (out/"candidate_evidence.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps(report,sort_keys=True))
if __name__=="__main__": main()
