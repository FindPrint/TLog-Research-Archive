"""Verify exact parent lineage, deterministic build, and limited source changes."""
from pathlib import Path
import ast, hashlib, json, re, subprocess, sys

here=Path(__file__).resolve().parent
parent=here.parent/'TLog_V3_4_1_Universel_Candidate.py'
candidate=here/'TLog_V3_4_2_Universel_Candidate.py'
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(parent)=='38fe9c94a17772270d29a05120bf5115a256ea5e98e2983203de7940bb443ba2'
before=sha(candidate)
# Build into a temporary directory to avoid touching the delivered candidate.
import tempfile,shutil
with tempfile.TemporaryDirectory() as td:
    root=Path(td)
    d=root/'A';d.mkdir()
    shutil.copy2(parent,root/parent.name)
    for n in ('build_candidate.py','multiflux_impl.txt','multiflux_selftest.txt'):
        shutil.copy2(here/n,d/n)
    subprocess.run([sys.executable,str(d/'build_candidate.py')],check=True,capture_output=True)
    assert sha(d/candidate.name)==before
def functions(f):
    t=ast.parse(f.read_text())
    return {x.name:ast.dump(x,include_attributes=False) for x in t.body
            if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
def sections(f):
    raw=f.read_bytes()
    out={}
    for m in re.finditer(rb"(?m)^# === BEGIN TLOG ([^\r\n]+) ===\n",raw):
        label=m.group(1).decode();end=("# === END TLOG "+label+" ===\n").encode()
        out[label]=hashlib.sha256(raw[m.end():raw.index(end,m.end())]).hexdigest()
    return out
a,b=functions(parent),functions(candidate)
s,t=sections(parent),sections(candidate)
res={"original_function_class_count":len(a),"new_function_class_count":len(b),
     "unchanged":len([n for n in a if b.get(n)==a[n]]),
     "removed":sorted(set(a)-set(b)),"added":sorted(set(b)-set(a)),
     "changed":sorted(n for n in a if n in b and a[n]!=b[n]),
     "unchanged_sections":[k for k in s if s[k]==t[k]],
     "changed_sections":[k for k in s if s[k]!=t[k]],
     "section_count":len(s),"deterministic_build":True,
     "parent_sha256":sha(parent),"candidate_sha256":sha(candidate)}
assert not res["removed"] and list(s)==list(t)
assert res["changed"]==["h8_analyze","h8_cli","main","v25_manifest","v30_capabilities"]
assert res["added"]==["_h8_joint_signed_profiles","_h8_multiflux_selftest","h8_multiflux_analyze"]
assert res["changed_sections"]==["01 THEORIE_ET_CONTRATS","03A H8_ANALYSE_PRINCIPALE","08 TESTS_LOGICIELS_ET_INTERFACE","10 INTERFACE_UNIFIEE","23 TABLE_UNIQUE_DES_INTERFACES"]
assert sha(candidate)==before
(here/'ast_audit.json').write_text(json.dumps(res,indent=2,sort_keys=True)+"\n")
print(json.dumps(res,indent=2,sort_keys=True))
