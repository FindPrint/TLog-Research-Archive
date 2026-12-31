import copy, hashlib, importlib.util, json, os, sys
from pathlib import Path
import numpy as np
from contract import qualify,design
path=Path(__file__).resolve().parents[2]/"s101/D/TLog_V3_4_3_Universel_Candidate.py"
spec=importlib.util.spec_from_file_location("tlog_s102B",path);mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod)
req={"schema":"tlog-h8-v1","values":np.random.default_rng(102).normal(size=128).tolist(),"axis":list(range(128)),"axis_kind":"time","axis_unit":"s","value_unit":"V","source":"S102 synthetic fixture","order":"ordered","backend":"f3","expected_step":1,"clock_provenance":"fixture clock","cutoff":128,"windows":[{"name":name,"start":start,"stop":128} for name,start in (("micro",64),("meso",32),("macro",0))],"scale_contract":{"schema":"tlog-h8-scale-v1","scale_definition":"external fixture length","scale_unit":"m","scale_relation":"independent_declared","quantity":"external fixture Q","quantity_unit":"V","reference_unit":"V","provenance":"synthetic fixture","reference_provenance":"synthetic fixture constant","points":[{"window":name,"b":b,"observed":q,"reference":4,"available_at_exclusive":128} for name,b,q in (("micro",1,16),("meso",2,8),("macro",4,4))]}}
report=mod.h8_analyze(req);s=report["scale_contract"]
iv=[["3.9999","4.0001"],["1.9999","2.0001"],["0.9999","1.0001"]]
f=lambda r=s,i=iv,**kw:qualify(r,i,bounds_kind=kw.get("bounds_kind","simultaneous_declared_hard_bounds"),quantity=kw.get("quantity","Q/reference"))
ok=f()
checks={"power_only":ok["status"]=="POWER_ONLY","ref4":ok["reference_4_unchanged"] and not ok["physical_certified"],"all_29":all(len(w["representations"]["raw"]["fields"])==29 for w in report["windows"]),"n_b_distinct":ok["n_slots"]==[64,96,128] and ok["b"]==[1,2,4],"w_observed":ok["w_obs"]==[63,95,127],"marginal_ci_refused":f(bounds_kind="marginal_ci")["status"]=="REFUSED","wrong_quantity":f(quantity="D")["status"]=="REFUSED","bad_center":f(i=[["1","2"],*iv[1:]])["status"]=="REFUSED","reversed_bound":f(i=[["5","3"],*iv[1:]])["status"]=="REFUSED"}
for label,mut in [("raw_refused",lambda r:r.update(status="REFUSED")),("unit",lambda r:r["declarations"].update(quantity_unit="v")),("missing",lambda r:r["observation_support"][1].update(n_finite=95)),("cropped",lambda r:r["observation_support"][1].update(n_used_external=90)),("irregular",lambda r:r["observation_support"][1].update(axis_regular=False)),("non_nested",lambda r:r["observation_support"][1].update(source_window_half_open=[64,128],n_slots=64,n_finite=64,n_used_external=64)),("zero_cadence",lambda r:r["observation_support"][1].update(declared_expected_step=0)),("nonpositive_b",lambda r:r["observation_support"][1].update(b_declared=0)),("past_availability",lambda r:r["observation_support"][1].update(available_at_exclusive=127))]:
    r=copy.deepcopy(s);mut(r);checks[label]=f(r)["status"]=="REFUSED"
# Future availability is a refusal of the existing H8 contract itself, not inferred by sidecar.
future=copy.deepcopy(req["scale_contract"]);future["points"][1].update(available_at_exclusive=129,observed="DO_NOT_READ")
rejected=mod._h8_scale_contract(mod._h8_scale_definition(future,req["windows"]),report)
checks["future_refused_base"]=f(rejected)["status"]=="REFUSED"
assert all(checks.values()),checks
Path("INTEGRATION.json").write_text(json.dumps({"checks":checks,"result":ok,"source_sha256":hashlib.sha256(path.read_bytes()).hexdigest()},indent=2,sort_keys=True)+"\n")
