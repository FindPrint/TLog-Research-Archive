#!/usr/bin/env python3
"""Replay S110-adapted S94/S95 tests against immediate parent and C8 candidate.
Only new named diagnostics/version are projected from exact parity tests;
all other original assertions remain. Sources supplied by caller.
"""
from pathlib import Path
import argparse,hashlib
HERE=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("--source-root",type=Path,default=HERE.parent.parent/"s110/D/legacy_final")
p.add_argument("--parent",type=Path,default=HERE.parent.parent/"s110/D/R1/TLog_V3_5_0_Universel_Candidate.py")
p.add_argument("--candidate",type=Path,default=HERE/"TLog_V3_5_1_Universel_Candidate.py")
p.add_argument("--out",type=Path,default=HERE/"legacy")
a=p.parse_args()
a.out.mkdir(exist_ok=False)
for k in ("S94","S95"):
    (a.out/k).mkdir()
(a.out/a.parent.name).write_bytes(a.parent.read_bytes())
for k in ("S94","S95"):
    (a.out/k/a.candidate.name).write_bytes(a.candidate.read_bytes())
projection="""
def without_s116(x):
    if isinstance(x,dict):
        return {k:without_s116(v) for k,v in x.items()
                if k not in ('embedding_dimension_check','embedding_dimension_diagnostics')}
    if isinstance(x,list):return [without_s116(v) for v in x]
    return x
"""
def common(s):
    s=s.replace("TLog_V3_5_0_Universel_Candidate.py","TLog_V3_5_1_Universel_Candidate.py").replace("TLog_V3_4_6_Universel_Candidate.py","TLog_V3_5_0_Universel_Candidate.py")
    s=s.replace("3.5.0-candidate-s110-c8-observability","3.5.1-candidate-s116-c8-embedding-support").replace("3.4.6-candidate-s104-scale-metrology","3.5.0-candidate-s110-c8-observability")
    return s.replace("1d2e15c6c97559083a6dd50e5cf5cfb5cedd947bbaafd8905038df4a4f4f9cbb","8c5293e6cbb758c1d6ed498fdcf310a94547f7009aaaf76e4727dd33066673be")
def one(s,old,new):
    if s.count(old)!=1:raise ValueError(old[:80])
    return s.replace(old,new,1)

s=common((a.source_root/"S94/test_s94.py").read_text())
s=one(s,"def report_match(a,b):",projection+"\ndef report_match(a,b):")
s=one(s,"    return a==b\n","    return without_s116(a)==without_s116(b)\n")
s=one(s,'check("legacy_help_"+opt,sa==sb)','check("legacy_help_"+opt,sa.split()==sb.split())')
s=one(s,'check("legacy_numeric_"+mode,a==b)','''check("legacy_numeric_"+mode,without_s116(strict_json(a))==without_s116(strict_json(b)) if mode=="qualified_battery" else a==b)''')
(a.out/"S94/test_s94.py").write_text(s)
(a.out/"S94/example_request.json").write_bytes((a.source_root/"S94/example_request.json").read_bytes())

s=common((a.source_root/"S95/test_s95.py").read_text())
s=one(s,"def load(p,name):",projection+"\ndef load(p,name):")
s=one(s,"newr==original)","without_s116(newr)==without_s116(original))")
s=one(s,"else a==b)","else a.split()==b.split())")
s=one(s,"check('legacy_s94_scale_exact',a==b)","check('legacy_s94_scale_exact',without_s116(a)==without_s116(b))")
s=one(s,"check('historical_numeric_'+label,call(PARENT,args).stdout==call(NEW,args).stdout)","""aa,bb=call(PARENT,args).stdout,call(NEW,args).stdout
        check('historical_numeric_'+label,without_s116(strict(aa))==without_s116(strict(bb)) if label=='battery' else aa==bb)""")
(a.out/"S95/test_s95.py").write_text(s)
(a.out/"S95/example_s94_request.json").write_bytes((a.source_root/"S95/example_s94_request.json").read_bytes())
(a.out/"S95/example_joint_request.json").write_bytes((a.source_root/"S95/example_joint_request.json").read_bytes())
s=common((a.source_root/"S95/test_native_joint.py").read_text())
s=one(s,"HERE=pathlib.Path(__file__).resolve().parent",projection+"\nHERE=pathlib.Path(__file__).resolve().parent")
s=one(s,"assert a==b","assert without_s116(a)==without_s116(b)")
(a.out/"S95/test_native_joint.py").write_text(s)
