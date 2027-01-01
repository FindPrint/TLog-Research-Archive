#!/usr/bin/env python3
"""Prepare reproducible adaptations of historical tests, preserving their original assertions where applicable.

S94 numerical tests compare to immediate S104 parent rather than historical
scale_tension primitive, as S104 corrected signed logarithms. No hidden
assumption that S94's two old near-resolution refusal expectations survived S104.
The original scripts and fixtures are retrieved byte-for-byte from pinned S109.
"""
from pathlib import Path
from zipfile import ZipFile
import argparse, hashlib, json, re

HERE=Path(__file__).resolve().parent
PARENT_SHA='1d2e15c6c97559083a6dd50e5cf5cfb5cedd947bbaafd8905038df4a4f4f9cbb'
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--archive',type=Path,default=HERE.parent.parent/'s109/root/s109_merged.zip')
p.add_argument('--parent',type=Path,default=HERE.parent.parent/'s104/E/TLog_V3_4_6_Universel_Candidate.py')
p.add_argument('--prior',type=Path,default=HERE.parent.parent/'s104/frozen/TLog_V3_4_5_Universel_Candidate.py')
p.add_argument('--candidate',type=Path,default=HERE/'TLog_V3_5_0_Universel_Candidate.py')
p.add_argument('--out',type=Path,default=HERE/'legacy')
args=p.parse_args()
assert hashlib.sha256(args.parent.read_bytes()).hexdigest()==PARENT_SHA
assert hashlib.sha256(args.prior.read_bytes()).hexdigest()=='45a3bcef40910374855a9bab8c056e0fe4353e393354a05bf5f39878288d8880'
a=args.out.resolve()
z=ZipFile(args.archive)
prefix='TLog-Research-Archive-708ecc4d495b60f0c674aada85bf9092300b17b2/'
source_hashes={}
def src(name):
    b=z.read(prefix+name); source_hashes[name]=hashlib.sha256(b).hexdigest()
    return b
def wr(arm,name,data):
    d=a/arm;d.mkdir(parents=True,exist_ok=True)
    target=d/name
    if target.exists():raise ValueError('Refusing overwrite: '+str(target))
    target.write_bytes(data.encode() if isinstance(data,str) else data)
def one(s,old,new):
    if s.count(old)!=1:raise ValueError('patch anchor '+repr(old))
    return s.replace(old,new,1)
def paths(s):
    return s.replace('TLog_V3_4_0_Universel_Candidate.py','TLog_V3_4_6_Universel_Candidate.py').replace('TLog_V3_4_1_Universel_Candidate.py','TLog_V3_5_0_Universel_Candidate.py')
# Reproducer stores absolute source paths only as runtime arguments/environment:
# use staged sibling copies for candidate/pinned previous sources, no network.
for arm in ('S94','S95','S104'):
    d=a/arm;d.mkdir(parents=True,exist_ok=True)
    (d/'TLog_V3_5_0_Universel_Candidate.py').write_bytes(args.candidate.read_bytes())
(a/'TLog_V3_4_6_Universel_Candidate.py').write_bytes(args.parent.read_bytes())
(a/'frozen').mkdir(exist_ok=True)
(a/'frozen/TLog_V3_4_5_Universel_Candidate.py').write_bytes(args.prior.read_bytes())
s=src('research/S94/A/test_s94.py').decode()
s=paths(s).replace('e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e',PARENT_SHA)
s=s.replace('3.4.0-candidate-s91','3.4.6-candidate-s104-scale-metrology').replace('3.4.1-candidate-s94','3.5.0-candidate-s110-c8-observability')
s=one(s,'def derived(values,ref,scales,subset=(0,1,2),**kw):','def derived(values,ref,scales,subset=(0,1,2),mod=m,**kw):')
s=one(s,'return m._h8_scale_contract(m._h8_scale_definition(d,ws),r)','return mod._h8_scale_contract(mod._h8_scale_definition(d,ws),r)')
s=one(s,'''    expect=old.scale_tension(scales,q,r)
    check(f"statement_{i}_old_primitive",out2["net"]==expect["cumulative"] and
          [s["local_log_slope"] for s in out2["segments"]]==expect["local"])''',
'''    # S104 deliberately superseded S94's old unguarded primitive comparison;
    # preserve the exact output of the immediate parent, and separately test
    # signed mass, units and slope identity in the original assertions.
    expect=derived(q,r,scales,mod=old)
    check(f"statement_{i}_s104_qualified_scale_parity",out2==expect)''')
s=one(s,'''check("log_ratio_sign_collapse_refused",near["status"]=="REFUSED" and "LOG_RATIO_SIGN_RESOLUTION_COLLAPSE" in near["reasons"])''',
'''check("s104_stable_close_ratio_preserved",near==derived([1e300,np.nextafter(1e300,np.inf),1e300],[1,1,1],[1,2,4],mod=old)
      and near["status"].startswith("AVAILABLE") and near["segments"][0]["delta_log_ratio"]>0)''')
s=one(s,'''check("log_scale_collapse_refused",near_scale["status"]=="REFUSED" and "LOG_SCALE_RESOLUTION_COLLAPSE" in near_scale["reasons"])''',
'''check("s104_stable_close_scale_preserved",near_scale==derived([1,2,4],[1,1,1],[1e300,np.nextafter(1e300,np.inf),2e300],mod=old)
      and near_scale["status"].startswith("AVAILABLE") and near_scale["segments"][0]["delta_log_b"]>0)''')
wr('S94','test_s94.py',s)
wr('S94','example_request.json',src('research/S94/A/example_request.json'))
s=src('research/S95/D/test_s95.py').decode()
s=s.replace('TLog_V3_4_1_Universel_Candidate.py','TLog_V3_4_6_Universel_Candidate.py').replace('TLog_V3_4_2_Universel_Candidate.py','TLog_V3_5_0_Universel_Candidate.py')
s=s.replace('38fe9c94a17772270d29a05120bf5115a256ea5e98e2983203de7940bb443ba2',PARENT_SHA)
s=s.replace('3.4.1-candidate-s94','3.4.6-candidate-s104-scale-metrology').replace('3.4.2-candidate-s95','3.5.0-candidate-s110-c8-observability')
wr('S95','test_s95.py',s)
wr('S95','example_s94_request.json',src('research/S95/D/example_s94_request.json'))
s=src('research/S95/D/test_native_joint.py').decode().replace('TLog_V3_4_1_Universel_Candidate.py','TLog_V3_4_6_Universel_Candidate.py').replace('TLog_V3_4_2_Universel_Candidate.py','TLog_V3_5_0_Universel_Candidate.py')
wr('S95','test_native_joint.py',s)
s=src('research/S104/E/audit.py').decode().replace("CAND=BASE/'TLog_V3_4_6_Universel_Candidate.py'","CAND=BASE/'TLog_V3_5_0_Universel_Candidate.py'")
s=one(s,'''ck("no_new_or_removed_top_level_functions",pdefs.keys()==cdefs.keys())
ck("expected_function_deltas",set(changed)=={"_h8_axis_support","_h8_scale_contract","_h8_scale_selftest","_v33_real","v25_manifest","v30_capabilities"})''',
'''# S110 adds only static C8/atlas helpers and modifies the existing H8
# dispatcher, CLI/SVG help and provenance. No original top-level function
# is removed; the immediate-parent AST audit is a separate S110 gate.
ck("no_removed_historical_top_level_functions",pdefs.keys()<=cdefs.keys())
ck("expected_function_deltas",set(changed)=={"_h8_axis_support","_h8_scale_contract","_h8_scale_selftest","_v33_real","v25_manifest","v30_capabilities","h8_analyze","h8_multiflux_analyze","_h8_svg_pages","h8_cli","main"})''')
wr('S104','audit.py',s)
(a/'historical_source_hashes.json').write_text(json.dumps(source_hashes,sort_keys=True,indent=2)+'\n')
print(json.dumps(source_hashes,indent=2))
