#!/usr/bin/env python3
"""S116-adapted historical tests replayed against V3.6.0.

Changes restricted to paths, version/parent identity, old-route inventory
(allow only the new inverse CLI), and no new C8 projection: existing
diagnostic records must now match exactly.
"""
from pathlib import Path
import argparse
HERE=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("--source-root",type=Path,default=HERE.parent.parent/"s116/E/public/legacy_replays")
p.add_argument("--parent",type=Path,default=HERE.parent.parent/"s116/E/public/TLog_V3_5_1_Universel_Candidate.py")
p.add_argument("--candidate",type=Path,default=HERE/"TLog_V3_6_0_Universel_Candidate.py")
p.add_argument("--out",type=Path,default=HERE/"legacy")
a=p.parse_args();a.out.mkdir(exist_ok=False)
(a.out/a.parent.name).write_bytes(a.parent.read_bytes())
for k in ("S94","S95"):
    (a.out/k).mkdir();(a.out/k/a.candidate.name).write_bytes(a.candidate.read_bytes())
def common(s):
    return (s.replace("TLog_V3_5_1_Universel_Candidate.py","TLog_V3_6_0_Universel_Candidate.py")
             .replace("TLog_V3_5_0_Universel_Candidate.py","TLog_V3_5_1_Universel_Candidate.py")
             .replace("3.5.1-candidate-s116-c8-embedding-support","3.6.0-candidate-s117-finite-inverse-catalog")
             .replace("3.5.0-candidate-s110-c8-observability","3.5.1-candidate-s116-c8-embedding-support")
             .replace("8c5293e6cbb758c1d6ed498fdcf310a94547f7009aaaf76e4727dd33066673be","d221539f811ad866bb6b75ebd41e17f7b725100894f22bf4ce515369561723f5"))
def one(s,old,new):
    if s.count(old)!=1:raise ValueError(old[:80])
    return s.replace(old,new,1)
for name in ("S94/test_s94.py","S95/test_s95.py","S95/test_native_joint.py"):
    s=common((a.source_root/name).read_text())
    if "assert len(aliases)==27" in s:
        s=one(s,"    assert len(aliases)==27","    assert set(m.V30_ROUTES)-set(old.V30_ROUTES)=={'--inverse-catalog'}\n    assert set(old.V30_ROUTES)<=set(m.V30_ROUTES)\n    aliases.remove('--inverse-catalog')\n    assert len(aliases)==27")
    # Retain all S116 diagnostics in parity. Function name historical only.
    start=s.index("def without_s116(x):")
    # following function or HERE assignment
    rest=s[start+len("def without_s116(x):"):]
    import re
    match=re.search(r"(?m)^def |^HERE=",rest)
    end=start+len("def without_s116(x):")+match.start()
    s=s[:start]+"def without_s116(x):\n    return x\n\n"+s[end:]
    (a.out/name).write_text(s)
for n in ("S94/example_request.json","S95/example_s94_request.json","S95/example_joint_request.json"):
    (a.out/n).write_bytes((a.source_root/n).read_bytes())
