"""Separate software-only H8 C7/C8 audit: masks, refusal and suffix invariance."""
import pathlib,sys,importlib.util,json,copy,hashlib,math,os
import numpy as np
B=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('candidate_c7',B/'TLog_V3_4_6_Universel_Candidate.py')
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
g=np.random.default_rng(104104)
n=64
base={"schema":"tlog-h8-v1","values":g.normal(size=n).tolist(),"axis":list(range(n)),"axis_kind":"time","axis_unit":"s","value_unit":"V","source":"synthetic C7 fixture","order":"ordered","backend":"native","expected_step":1,"clock_provenance":"declared software fixture","cutoff":n,"windows":[{"name":"micro","start":0,"stop":n}],"proxies":True}
external={"model":"external","hypothesis":"explicit caller exchangeability","series":[{"axis":list(range(n)),"values":g.normal(size=n).tolist(),"provenance":"independent synthetic"} for _ in range(3)],"provenance":"software only","exchangeability_declared":True}
checks={}
def check(name,ok):
    checks[name]=bool(ok); assert ok,name
def read(request):
    rep=m.h8_analyze(request)
    return rep,rep["windows"][0]["representations"]["raw"]
ordinary={**base,"nulls":[external]}
report,rep=read(ordinary)
family=rep["classes"]["C7"]["families"][0]
check("family_conditional_only",family["status"]=="DESCRIPTIVE_RANK_CONDITIONAL" and report["multiplicity"]["dependence_and_exchangeability_not_verified"])
check("all_prespecified_numeric_fields",report["multiplicity"]["family_size"]==28 and len(family["fields"])==29)
ranks=0
for field,data in family["fields"].items():
    check(field+"_rank_contract",data["p_rank"] is None or math.isclose(data["p_rank"],min(1,2*min((1+data["n_ge_observed"])/4,(1+data["n_le_observed"])/4))))
    check(field+"_holm_contract",data["p_rank"] is None or data["p_rank"]<=data["p_holm"]<=1)
    check(field+"_scope",not data["rejection_certifies_physical"] and not data["fixed_internal_support_certified"] and data["fixed_internal_support_p"] is None)
    ranks+=data["p_rank"] is not None
check("all_ranked_fields_count",ranks==report["multiplicity"]["available"])
for case,reason in (("missing_observed","OBSERVED_EXTERNAL_SUPPORT_UNQUALIFIED"),("missing_external","NULL_FINITE_MASK_DIFFERS"),("external_axis","EXTERNAL_REFERENCE_AXIS_MISMATCH")):
    fixture=copy.deepcopy(ordinary)
    if case=="missing_observed":fixture["values"][23]=None
    elif case=="missing_external":fixture["nulls"][0]["series"][2]["values"][23]=None
    else:fixture["nulls"][0]["series"][2]["axis"][23]=23.25
    rep,raw=read(fixture)
    fam=raw["classes"]["C7"]["families"][0]
    check(case+"_family_refusal",fam["status"]=="REFUSED_NULL_FAMILY" and reason in fam["reasons"])
    check(case+"_rank_all_unavailable",all(x["p_rank"] is None and x["p_holm"] is None for x in fam["fields"].values()))
    check(case+"_family_still_counted",rep["multiplicity"]["family_size"]==28 and rep["multiplicity"]["available"]==0)
suffix=copy.deepcopy(ordinary)
suffix["axis"] += [None, "invalid"]
suffix["values"] += ["undefined suffix",None]
for series in suffix["nulls"][0]["series"]:
    series["axis"] += ["undefined suffix",None]
    series["values"] += ["undefined suffix",None]
check("prefix_suffix_exact_invariance",read(suffix)[0]==report)
data={"checks":checks,"passed":sum(checks.values()),"total":len(checks),"available_ranks":ranks}
out=pathlib.Path(os.environ.get("TLOG_C7_OUTPUT",str(B/'c7_results.json')))
with out.open("x",encoding="utf-8",newline="\n") as fp:
    fp.write(json.dumps(data,sort_keys=True,indent=2)+"\n")
print(json.dumps(data,sort_keys=True,indent=2))
