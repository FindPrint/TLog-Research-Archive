"""Adversarial witnesses for typed *diagnostic* comparator, not historical CI."""
import copy,json,sys
from pathlib import Path
from compare_s45 import compare_obj,load
ref=Path(sys.argv[1]);h=load(ref/"helpers.json");r=load(ref/"ranks.json");w=load(ref/"white_00.json")
tests={}
def test(name,filename,x,mut,expected):
    y=copy.deepcopy(x);mut(y);tests[name]=(compare_obj(filename,x,y)["diagnostic_numeric_qualified"]==expected)
# Alter actual continuous helper, no discrete fields.
i=next(i for i,row in enumerate(h["rows"]) if row["field"]=="_box_counting_fd" and type(row["new"])==float)
test("helper_numeric_roundoff","helpers.json",h,lambda z:z["rows"][i].update(new=z["rows"][i]["new"]+1e-14),True)
test("helper_material_change","helpers.json",h,lambda z:z["rows"][i].update(new=z["rows"][i]["new"]+.001),False)
test("helper_flag_change","helpers.json",h,lambda z:z["rows"][i].update(new_invariant=not z["rows"][i]["new_invariant"]),False)
test("helper_gain_change","helpers.json",h,lambda z:z["rows"][i].update(gain=z["rows"][i]["gain"]*1.00000000000001),False)
test("helper_null_change","helpers.json",h,lambda z:z["rows"][i].update(new=None),False)
test("helper_type_change","helpers.json",h,lambda z:z["rows"][i].update(new=int(z["rows"][i]["new"])),False)
test("helper_missing_row","helpers.json",h,lambda z:z["rows"].pop(),False)
test("helper_rank_change","ranks.json",r,lambda z:z["direct"]["direct"][1].update(p_new=z["direct"]["direct"][1]["p_new"]-1e-14),False)
test("trace_input_hash","white_00.json",w,lambda z:z.update(input_hash="0"*64),False)
test("trace_p_change_tiny","white_00.json",w,lambda z:z["models"]["iaaft"].update(p_new=z["models"]["iaaft"]["p_new"]-1e-14),False)
test("trace_rejection_flip","white_00.json",w,lambda z:z.update(new_reject=not z["new_reject"]),False)
test("trace_model_qualification","white_00.json",w,lambda z:z["models"]["iaaft"].update(qualified=False),False)
test("trace_rho_small_drift","white_00.json",w,lambda z:z["gate"].update(rho1=z["gate"]["rho1"]+1e-14),True)
test("trace_n_eff_material","white_00.json",w,lambda z:z["gate"].update(n_eff=z["gate"]["n_eff"]+1e-5),False)
def crossing_d(l):l["all_rows"]["iaaft"][0]["field:TwoNN"]=4+1e-14
q=copy.deepcopy(w);q["all_rows"]["iaaft"][0]["field:TwoNN"]=4-1e-14
test("trace_near4_crossing","white_00.json",q,crossing_d,False)
q=copy.deepcopy(w);q["gate"]["rho1"]=-1e-15
test("trace_zero_crossing","white_00.json",q,lambda z:z["gate"].update(rho1=1e-15),False)
print(json.dumps(dict(tests=tests,passed=sum(tests.values()),total=len(tests),all_passed=all(tests.values())),sort_keys=True,indent=2))
if not all(tests.values()):raise SystemExit(1)
