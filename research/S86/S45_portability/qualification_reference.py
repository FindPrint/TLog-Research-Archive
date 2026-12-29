"""S45 reference qualification, fail-closed, runs the unchanged full frozen smoke."""
import argparse
import hashlib
import json
import os
import pathlib
import platform
import subprocess
import sys

PIN = "efae97b02e8db79891c33d49a8e00188cff0c6e1"
INPUTS = {
    "reproduce/reproduce.py": "a35ca40f0a6eb79eb94d9ce50b7efd694facefb091c2a74d4f9bbda8a3b33fe8",
    "MANIFEST_PUBLICATION.sha256": "b2fcd4801fbedb941e397ad1baa1bd2c3d3034a3a7ae24db38401ce6e2bca199",
    "reproduce/requirements-linux-x86_64-cp312.sha256.txt": "3f0c6cc5c2c4b8062ed7628b8bc9883bd766cc046c97ff148670006e4c6e17ab",
}
REFERENCES = {
    "helpers.json": "a4c2d03a6f13a8ca0d10d2fe959cfeb3d42f6c01ccad6bf7d333de8bbb7c913a",
    "ranks.json": "b46d478dd5262e445f5bd4a75df8d712a1aee639fa2485523dfcefb3e2981773",
    "white_00.json": "1b9e769dd37b88efadfd44af74bdffb1bda6c72de0763fc16425e15fc36eaafc",
}
def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--history",type=pathlib.Path,required=True)
    p.add_argument("--out",type=pathlib.Path,required=True)
    a=p.parse_args(); history=a.history.resolve(); out=a.out.resolve()
    if out.exists() or out.is_relative_to(history):
        raise SystemExit("New output directory outside historical checkout required")
    for name,digest in INPUTS.items():
        if sha(history/name)!=digest:
            raise SystemExit(f"Historical input pin mismatch: {name}")
    for k in ("OPENBLAS_CORETYPE","NPY_DISABLE_CPU_FEATURES","NPY_ENABLE_CPU_FEATURES"):
        if os.environ.get(k):
            raise SystemExit(f"Refusing inherited dispatch override {k}")
    out.mkdir(parents=True)
    env=dict(os.environ,OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",
             NUMEXPR_NUM_THREADS="1",PYTHONHASHSEED="0",PYTHONDONTWRITEBYTECODE="1",PYTHONOPTIMIZE="")
    def cmd(name, args):
        with (out/name).open("wb") as log:
            return subprocess.run([sys.executable,*args],cwd=history,env=env,stdout=log,stderr=subprocess.STDOUT).returncode
    meta=cmd("runtime.log",["-c","import platform,numpy,scipy; print(platform.python_version()); print(numpy.__version__,scipy.__version__); numpy.show_runtime(); numpy.show_config(); scipy.show_config()"])
    tests=cmd("test_reproduce.log",["-O","tests/test_reproduce.py"])
    # This is the exact historical CI entry point; no profile-specific outputs accepted.
    replay=cmd("smoke.log",["reproduce/reproduce.py","smoke","--work-dir",str(out/"smoke")])
    paths={n:out/"smoke"/"smoke_new"/n for n in REFERENCES}
    hashes={n:sha(q) if q.is_file() else None for n,q in paths.items()}
    exact=hashes==REFERENCES
    passed=meta==tests==replay==0 and exact
    record={"historical_pin":PIN,"historical_input_digests":INPUTS,"runtime_exit":meta,
            "test_reproduce_exit":tests,"historical_smoke_exit":replay,
            "expected":REFERENCES,"observed":hashes,"exact":exact,"passed":passed,
            "status":"QUALIFIED_REFERENCE_EXACT" if passed else "NOT_QUALIFIED_NO_PASS",
            "system":platform.system(),"architecture":platform.machine(),
            "scope":"actual run only; no assertion that other CPUs or future jobs are qualified"}
    (out/"qualification.json").write_text(json.dumps(record,indent=2,sort_keys=True)+"\n")
    print(json.dumps(record,indent=2,sort_keys=True))
    return 0 if passed else 1
if __name__=="__main__":
    raise SystemExit(main())
