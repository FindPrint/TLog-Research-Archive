"""S104-E deterministic software audit against independently evaluated Decimal log ratios."""
import ast, copy, decimal, hashlib, importlib.util, json, math, os, pathlib, random, subprocess, sys
from collections import Counter
from decimal import Decimal
from fractions import Fraction
import numpy as np

BASE=pathlib.Path(__file__).resolve().parent
PARENT=BASE.parent/'frozen'/'TLog_V3_4_5_Universel_Candidate.py'
CAND=BASE/'TLog_V3_5_0_Universel_Candidate.py'
OUT=pathlib.Path(os.environ.get("TLOG_AUDIT_OUTPUT",str(BASE/"audit_evidence"))).resolve()
OUT.mkdir()
assert hashlib.sha256(PARENT.read_bytes()).hexdigest()=='45a3bcef40910374855a9bab8c056e0fe4353e393354a05bf5f39878288d8880'

def module(path,name):
    s=importlib.util.spec_from_file_location(name,path)
    mod=importlib.util.module_from_spec(s);sys.modules[name]=mod;s.loader.exec_module(mod)
    return mod
p=module(PARENT,'parent_s104')
c=module(CAND,'candidate_s104')
checks=Counter()
def ck(category,predicate):
    if not bool(predicate): raise AssertionError(category)
    checks[category]+=1

def norm(x):
    return json.loads(json.dumps(c.clean_json(x),allow_nan=False,sort_keys=True))

rng=np.random.default_rng(10429)
n=96
base={"schema":"tlog-h8-v1","values":rng.normal(size=n).tolist(),"axis":list(range(n)),
      "axis_kind":"time","axis_unit":"s","value_unit":"V","source":"independent synthetic fixture","order":"ordered",
      "backend":"f3","expected_step":1,"clock_provenance":"fixture","cutoff":n,
      "windows":[{"name":name,"start":start,"stop":n} for name,start in (("micro",32),("meso",16),("macro",0))],
      "proxies":True}
ordinary=copy.deepcopy(base)
ordinary["nulls"]=[{"model":"permutation","hypothesis":"declared exchangeability fixture","B":3,"seed":52},
                   {"model":"external","hypothesis":"supplied fixture only","series":[{"axis":list(range(n)),"values":rng.normal(size=n).tolist(),"provenance":"synthetic fixture"}],"provenance":"synthetic","exchangeability_declared":False}]
po=norm(p.h8_analyze(ordinary)); co=norm(c.h8_analyze(ordinary))
po.pop("candidate");co.pop("candidate")
ck("all_29_C1_C8_and_C7_parity",po==co)
ck("ordinary_fields_count",sum(len(w["representations"]["raw"]["fields"]) for w in co["windows"])==3*29)
# Test unified report from the same qualified fixture for low-cost direct contract validation.
reference=co
prototype={"schema":"tlog-h8-scale-v1","scale_definition":"external fixture","scale_unit":"m",
           "scale_relation":"independent_declared","quantity":"Q","quantity_unit":"V","reference_unit":"V",
           "provenance":"fixture Q","reference_provenance":"fixture reference"}

def cd(x):
    return Decimal.from_float(float(x))

def oracle(points):
    with decimal.localcontext() as ctx:
        ctx.prec=150
        xx=[cd(b) for b,q,r in points]
        yy=[cd(q)/cd(r) for b,q,r in points]
        vals=[float(y.ln()) for y in yy]
        widths=[float((v/u).ln()) for u,v in zip(xx,xx[1:])]
        changes=[float((v/u).ln()) for u,v in zip(yy,yy[1:])]
        # Exact ratio comparison avoids treating Decimal division rounding as actual difference.
        ex=[Fraction.from_float(float(q))/Fraction.from_float(float(r)) for b,q,r in points]
        changes=[0. if u==v else d for u,v,d in zip(ex,ex[1:],changes)]
        net=0. if ex[0]==ex[-1] else float((yy[-1]/yy[0]).ln())
        return vals,widths,changes,net

def make(points):
    return {**prototype,"points":[{"window":name,"b":b,"observed":q,"reference":r,"available_at_exclusive":n}
                                 for name,(b,q,r) in zip(("micro","meso","macro"),points)]}

def run(mod,points):
    return mod._h8_scale_contract(mod._h8_scale_definition(make(points),base["windows"]),reference)

def errs(result,expected):
    vals,widths,changes,net=expected
    data=[[v for v in result["log_ratio_at_points"]],
          [z["delta_log_b"] for z in result["segments"]],
          [z["delta_log_ratio"] for z in result["segments"]],[result["net"]]]
    return [(a,b) for group,expect in zip(data,[vals,widths,changes,[net]]) for a,b in zip(group,expect)]

randoms=random.Random(104857)
def randrange():
    return math.ldexp(randoms.uniform(0.5,1),randoms.randrange(-1000,1001))
def nexts(x,num):
    for _ in range(num): x=math.nextafter(x,math.inf)
    return x
def special(group):
    if group=="close_b_q":
        origin=math.ldexp(randoms.uniform(.65,.95),randoms.randrange(-800,801))
        x=[origin,nexts(origin,randoms.randint(1,64)),0.]
        x[2]=nexts(x[1],randoms.randint(1,64))
        y0=math.ldexp(randoms.uniform(.65,.95),randoms.randrange(-800,801))
        y1=nexts(y0,randoms.randint(1,64));y2=nexts(y1,randoms.randint(1,64))
        return list(zip(x,[y0,y1,y2],[y0,y0,y0]))
    if group=="close_quotient_not_point":
        # Background log ratios are huge, increments small but nonzero.
        origin=math.ldexp(randoms.uniform(.6,.95),randoms.randrange(-500,501))
        y0=math.ldexp(randoms.uniform(.65,.95),randoms.randrange(-800,801))
        y1=nexts(y0,randoms.randint(1,24));y2=nexts(y0,randoms.randint(1,24))
        ref0=math.ldexp(.75,randoms.randrange(-800,801))
        return list(zip([origin,2*origin,4*origin],[y0,y1,y2],[ref0]*3))
    if group=="independent_wide":
        return [(b,randrange(),randrange()) for b in sorted([randrange(),randrange(),randrange()])]
    if group=="exact_equal_ratios":
        v=math.ldexp(randoms.uniform(.65,.9),randoms.randrange(-500,501))
        r=math.ldexp(randoms.uniform(.65,.9),randoms.randrange(-500,501))
        return [(1.,v,r),(2.,2*v,2*r),(3.,4*v,4*r)]
    raise ValueError(group)
    
summary={}
worst=[]
for group in ("close_b_q","close_quotient_not_point","independent_wide","exact_equal_ratios"):
    s=Counter()
    parent_errors=[]; candidate_errors=[]
    for i in range(350):
        points=special(group)
        expect=oracle(points)
        old,new=run(p,points),run(c,points)
        s["cases"]+=1
        old_ok=old["status"].startswith("AVAILABLE");new_ok=new["status"].startswith("AVAILABLE")
        s["old_available"]+=old_ok;s["new_available"]+=new_ok
        s["old_only"]+=old_ok and not new_ok;s["new_only"]+=new_ok and not old_ok
        for result,available,bucket in ((old,old_ok,parent_errors),(new,new_ok,candidate_errors)):
            if not available: continue
            pairs=errs(result,expect)
            for a,b in pairs:
                rel=abs(a-b)/abs(b) if b else (0 if a==0 else math.inf)
                bucket.append(rel)
                if result is new:
                    ck("decimal_oracle_all_available_components",math.isclose(a,b,rel_tol=1e-13,abs_tol=0))
            if result is new:
                ck("slope_quotient",all(math.isclose(z["local_log_slope"],d/w,rel_tol=1e-13,abs_tol=0)
                                       for z,d,w in zip(new["segments"],expect[2],expect[1])))
                ck("mass_orientation",math.isclose(new["positive_mass"],math.fsum(max(0,d) for d in expect[2]),rel_tol=1e-13,abs_tol=0)
                   and math.isclose(new["negative_mass"],math.fsum(min(0,d) for d in expect[2]),rel_tol=1e-13,abs_tol=0))
                ck("scope_no_physical",new["C7"]["p_value"] is None and not new["C8"]["physical_scale_verified"] and new["reference_4_unchanged"])
                ck("strict_json_scope",isinstance(new["exact_decoded_ratio_ties_canonicalized"],int))
        if old_ok:
            err=max(abs(a-b)/abs(b) if b else 0 for a,b in errs(old,expect))
            if err>.01: s["old_relative_error_gt1pct"]+=1
            worst.append((err,group,points))
    summary[group]={**s,"old_max_relative_error":max(parent_errors,default=None),"new_max_relative_error":max(candidate_errors,default=None)}
    assert s["old_only"]==0
# Explicit exact scalar witness: integers, extended floating, and ordinary values.
for v in [2**53+1,2**53+3,10**20+1,np.longdouble(1)+np.finfo(np.longdouble).eps]:
    try: c._v33_real(v,"test"); refused=False
    except ValueError: refused=True
    ck("lossy_scalar_refusal",refused)
for v in [2**53,2**54,10**20,.25,np.longdouble(.25)]:
    ck("representable_scalar",c._v33_real(v,"test")==float(v))

def cli(modpath,request,name,*,fig=False,alias=False):
    inputpath=OUT/(name+'_request.json')
    inputpath.write_text(json.dumps(request,sort_keys=True))
    command=[sys.executable,str(modpath),"--analyze" if alias else "--h8","--input",str(inputpath)]
    if fig:
        command += ["--figures-dir",str(OUT/(name+"_svg"))]
    r=subprocess.run(command,capture_output=True,text=True)
    (OUT/(name+"_stdout.txt")).write_text(r.stdout)
    (OUT/(name+"_stderr.txt")).write_text(r.stderr)
    return r.returncode,json.loads(r.stdout) if r.returncode==0 else None

def common(request):
    raw=copy.deepcopy(request)
    raw["scale_contract"]=make([(1.,1.,1.),(2.,2.,1.),(4.,4.,1.)])
    return raw
wrong=copy.deepcopy(base);wrong.update(expected_step=2**53+1,axis=[i*2**53 for i in range(n)],axis_tolerance=0)
oldcode,old=cli(PARENT,wrong,"old_integer")
newcode,new=cli(CAND,wrong,"new_integer")
ck("parent_cli_wrong_cadence_available",oldcode==0 and old["windows"][0]["support"]["regular"] and old["windows"][0]["representations"]["raw"]["classes"]["C4"]["proxies"])
ck("candidate_cli_wrong_cadence_refused",newcode==2 and new is None)
spell=common(base);spell["axis"]=[str(Decimal(i)/10) for i in range(n)]
spell["expected_step"]=.1
spell["scale_contract"]["scale_relation"]="observed_axis_span";spell["scale_contract"]["scale_unit"]="s"
for pt,span in zip(spell["scale_contract"]["points"],[6.3,7.9,9.5]):pt["b"]=span
rc,old=cli(PARENT,spell,"old_decimal_span")
rc2,new=cli(CAND,spell,"new_decimal_span")
ck("parent_accepts_false_exact_b_span",rc==0 and old["scale_contract"]["status"].startswith("AVAILABLE"))
ck("candidate_refuses_rounded_b_span",rc2==0 and new["scale_contract"]["status"]=="REFUSED" and
   "micro:AXIS_SPAN_NOT_EXACT_BINARY64" in new["scale_contract"]["reasons"])
# Test true exact equality and directly inspect the figure-manifest parity.
exact=common(base)
exact["scale_contract"]["scale_relation"]="observed_axis_span";exact["scale_contract"]["scale_unit"]="s"
for pt,span in zip(exact["scale_contract"]["points"],[63,79,95]):pt["b"]=span
rc,report=cli(CAND,exact,"candidate_exact_span",fig=True)
rc2,report2=cli(CAND,exact,"candidate_exact_span_alias",alias=True)
ck("qualified_exact_span_and_CLI_alias",rc==rc2==0 and report==report2 and report["scale_contract"]["status"].startswith("AVAILABLE"))
folder=OUT/"candidate_exact_span_svg"
manifest=json.loads((folder/"MANIFEST.json").read_bytes())
payload=(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False,sort_keys=True)+"\n").encode()
ck("SVG_preserves_authoritative_JSON",manifest["report_sha256"]==hashlib.sha256(payload).hexdigest())
for record in manifest["files"]:
    data=(folder/record["name"]).read_bytes()
    ck("SVG_manifest_integrity",len(data)==record["bytes"] and hashlib.sha256(data).hexdigest()==record["sha256"])
    import xml.etree.ElementTree as ET
    root=ET.fromstring(data)
    ck("SVG_xml_strict",root.tag.endswith("svg"))

# Joint cadence refusal through public API, and existing joint signs/nulls through base fixture.
joint={"schema":"tlog-h8-multiflux-v1","axis":base["axis"],"axis_kind":"time","axis_unit":"s","axis_provenance":"fixture",
       "order":"ordered","expected_step":1,"backend":"f3","cutoff":n,"windows":base["windows"][:2],
       "roles":{"axis":"X","target":"Y","controls":["Z"],"fluxes":["W"]},"group":"synthetic","members":[]}
for name in ("X","Y","Z","W"):
    joint["members"].append({"name":name,"axis":base["axis"],"values":rng.normal(size=n).tolist(),"axis_unit":"s","axis_provenance":"fixture",
      "value_unit":"V","source":"synthetic","available_at_exclusive":list(range(1,n+1)),"group":"synthetic"})
joint["members"][0]["nulls"]=ordinary["nulls"]
a,b=norm(p.h8_analyze(joint)),norm(c.h8_analyze(joint))
for k in (a,b):
    k.pop("candidate")
    for member in k["role_reports"].values(): member["analysis"].pop("candidate")
ck("joint_all_sign_vectors_C7_Holm_parity",a==b and b["status"].startswith("AVAILABLE"))
ck("joint_29_fields",sum(len(w["representations"]["raw"]["fields"]) for m in b["role_reports"].values() for w in m["analysis"]["windows"])==232)
jwrong=copy.deepcopy(joint)
jwrong.update(axis=wrong["axis"],expected_step=wrong["expected_step"],axis_tolerance=0)
for member in jwrong["members"]: member["axis"]=wrong["axis"]
rc,old=cli(PARENT,jwrong,"parent_joint_integer")
rc2,new=cli(CAND,jwrong,"candidate_joint_integer")
ck("joint_lossy_cadence_refusal",rc==0 and old["status"].startswith("AVAILABLE") and rc2==2)

def defs(path):
    return {node.name:ast.dump(node,include_attributes=False) for node in ast.parse(path.read_text()).body if isinstance(node,(ast.FunctionDef,ast.ClassDef))}
pdefs,cdefs=defs(PARENT),defs(CAND)
changed=sorted(k for k in pdefs.keys()&cdefs.keys() if pdefs[k]!=cdefs[k])
# S110 adds only static C8/atlas helpers and modifies the existing H8
# dispatcher, CLI/SVG help and provenance. No original top-level function
# is removed; the immediate-parent AST audit is a separate S110 gate.
ck("no_removed_historical_top_level_functions",pdefs.keys()<=cdefs.keys())
ck("expected_function_deltas",set(changed)=={"_h8_axis_support","_h8_scale_contract","_h8_scale_selftest","_v33_real","v25_manifest","v30_capabilities","h8_analyze","h8_multiflux_analyze","_h8_svg_pages","h8_cli","main"})
ck("theory_and_registry_unchanged",p.THEORY_ORIGINAL==c.THEORY_ORIGINAL and p.THEORY_V24==c.THEORY_V24 and p.h8_registry()==c.h8_registry())
data={"schema":"s104-e-technical-audit-v1","checks":dict(sorted(checks.items())),"total_assertions":sum(checks.values()),
      "groups":summary,"parent_sha":hashlib.sha256(PARENT.read_bytes()).hexdigest(),"candidate_sha":hashlib.sha256(CAND.read_bytes()).hexdigest(),
      "changed_top_level_functions":changed,"unchanged_top_level_functions":len(pdefs)-len(changed),"worst_parent_examples":sorted(worst,reverse=True)[:3],
      "physical_claim":False}
(OUT/"audit_results.json").write_text(json.dumps(data,indent=2,allow_nan=False,sort_keys=True)+"\n")
print(json.dumps(data,indent=2,allow_nan=False,sort_keys=True))
