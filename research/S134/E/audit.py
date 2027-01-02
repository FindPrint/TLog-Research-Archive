"""S134 E synthetic software audit. Parent and candidate required, no domain data."""
import argparse,copy,hashlib,importlib.util,json,math,subprocess,sys,tempfile
from pathlib import Path
from collections import Counter
import numpy as np
PARENT='6f022d1f9b4152a7476b99f6595702e4814e49656b646dfe536c37bd0e2827ca'
CHECK=Counter()
def ck(key,x):
    assert bool(x),key
    CHECK[key]+=1
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p,name):
    spec=importlib.util.spec_from_file_location(name,p); m=importlib.util.module_from_spec(spec); sys.modules[name]=m;spec.loader.exec_module(m);return m
def stable(x):
    if isinstance(x,dict):return {k:stable(v) for k,v in x.items() if k!="candidate"}
    if isinstance(x,list):return [stable(v) for v in x]
    return x
def strip(x):
    z=copy.deepcopy(x); z.pop('observability',None)
    return stable(z)
def req_mono(x):
    n=len(x)
    return {"schema":"tlog-h8-v1","axis":list(range(n)),"values":x.tolist(),"axis_kind":"time",
            "axis_unit":"s","value_unit":"V","order":"ordered","expected_step":1,"clock_provenance":"fixture clock",
            "backend":"f3","source":"fixture","cutoff":n,"windows":[{"name":"macro","start":0,"stop":n}]}
def req_joint(n=96):
    rng=np.random.default_rng(134); axis=list(range(n))
    return {"schema":"tlog-h8-multiflux-v1","axis":axis,"axis_kind":"time","axis_unit":"s",
        "axis_provenance":"fixture clock","expected_step":1,"group":"fixture","order":"ordered",
        "backend":"f3","cutoff":n,"roles":{"axis":"a","target":"y","controls":["c"],"fluxes":["z"]},
        "windows":[{"name":"macro","start":0,"stop":n}],
        "members":[{"name":name,"values":rng.normal(size=n).tolist(),"axis":axis.copy(),"axis_unit":"s",
            "axis_provenance":"fixture clock","source":"synthetic "+name,"group":"fixture",
            "value_unit":"V","available_at_exclusive":list(range(1,n+1))} for name in ("a","y","c","z")]}
def packet(n,role='signal',cloud=False):
    spec={"schema":"tlog-h8-metrology-alignment-v1","available_at_exclusive":n,
          "expected":{"m":8,"tau":2,"theiler":2},"f3_probe":{"role":role,"m_embed":8,"tau_override":2},
          "reference_grid":True}
    if cloud:
        spec["joint_cloud"]={"roles":["y","c","z"],"representation":"unordered_simultaneous_raw_rows",
                      "metric":"column_standardized_euclidean","max_points":72,"seed":134,"k":10}
    return {"schema":"tlog-h8-observability-v1","metrology_alignment":spec}
def cli(path,args,ok=True):
    z=subprocess.run([sys.executable,str(path),*args],capture_output=True,text=True)
    ck("cli_expected_rc",(z.returncode==0)==ok)
    if ok:return json.loads(z.stdout,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
    ck("cli_refusal_no_stdout",not z.stdout.strip())
def main():
    p=argparse.ArgumentParser();p.add_argument('--parent',type=Path,required=True);p.add_argument('--candidate',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--examples',type=Path,required=True);a=p.parse_args()
    ck('parent_sha',sha(a.parent)==PARENT); old=load(a.parent,'old134'); new=load(a.candidate,'new134')
    ck('registry',old.V25_BATTERY_NAMES==new.V25_BATTERY_NAMES and old.h8_registry()==new.h8_registry())
    rng=np.random.default_rng(234)
    metric_records=[]
    for n,m,tau in [(48,8,47),(96,8,2),(96,2,3),(520,8,1),(520,6,None)]:
        x=rng.normal(size=n); opts=dict(backend='f3',m_embed=m,tau_override=tau)
        p=old.s57_qualified_battery(x,**opts); q=new.s57_qualified_battery(x,**opts)
        ck("all29_exact",p==q)
        f=new._s134_metrology_fields(q["fields"],"f3",{"m":m,"tau":tau,"theiler":2},m,tau)
        for name in f:
            ck("field_values",f[name]["value"]==q["fields"][name]["value"])
            ck("non_equivalence",f[name]["cross_backend_estimand_equivalence"]=="NOT_ESTABLISHED")
        for name,target in [('TwoNN',min(m,6)),('LevinaBickel',min(m,8)),('PCAIntrinsic95',min(m,8))]:
            tt=tau if tau is not None else max(1,min(old.f3_estimate_delay_lag(old.f3_zscore_1d(x),12),10))
            mm=target
            while mm>2 and n-(mm-1)*tt<28:
                if tt>1:tt=max(1,tt//2)
                else:mm-=1
            nn=n-(mm-1)*tt
            if nn<12:nn=0
            rr=f[name]; ck("m_effective",rr["constructed_m"]==mm);ck("tau_effective",rr["tau_effective"]==tt)
            ck("vectors",rr["n_vectors_before_row_cap"]==nn);ck("cap_flag",rr["requested_m_above_algorithmic_cap"]==(m>rr["algorithmic_m_cap_or_target"]))
            if rr["row_cap"] is not None:
                st=max(1,math.ceil(nn/rr["row_cap"]))
                ck("stride",rr["planned_stride"]==st and rr["planned_vectors_after_cap"]==math.ceil(nn/st))
                ck("row_cap_flag",rr["row_cap_exceeded"]==(nn>rr["row_cap"]))
        ck("d2_link",f["CorrelationD2"]["constructed_m"]==f["TwoNN"]["constructed_m"])
        ck("d2_cap",f["CorrelationD2"]["row_cap"]==220)
        ck("info_clip",f["InformationD1"]["historical_output_clip"]["bounds"]==[.1,1.5*f["InformationD1"]["constructed_m"]+2])
        for name in ("LocalPCA","GraphDimension","MFA_Dim","PCAIntrinsic95","SpectralBeta"):
            ck("no_theiler",f[name]["theiler_effective_original_slots"] is None)
        metric_records.append({"n":n,"m":m,"tau":tau,"C2_m":f["TwoNN"]["constructed_m"],"C3_m":f["LevinaBickel"]["constructed_m"],
                               "C2_tau":f["TwoNN"]["tau_effective"],"C3_tau":f["LevinaBickel"]["tau_effective"]})
    x=rng.normal(size=128)
    n=old.s57_qualified_battery(x); f=new._s134_metrology_fields(n["fields"],"native",{})
    ck("native_exact",n==new.s57_qualified_battery(x))
    ck("native_d2_all_m",[r["m"] for r in f["CorrelationD2"]["native_d2_per_m"]]==list(range(2,11)))
    ck("native_no_theiler",f["LevinaBickel"]["theiler_effective_original_slots"] is None and f["TwoNN"]["theiler_effective_original_slots"] is None)
    ck("native_pca_integer",f["PCAIntrinsic95"]["estimator_functional"]=="INTEGER_COMPONENT_THRESHOLD_95")
    ck("native_LB",f["LevinaBickel"]["estimator_functional"]=="MEDIAN_LOCAL_INVERSE_LOG_RADIUS_MEANS")
    # H8 baseline unchanged, actual extra probe exactly equals legacy explicit run.
    r=req_mono(x); base=old.h8_analyze(r); ck("inactive_H8",stable(base)==stable(new.h8_analyze(r)))
    r["observability"]=packet(len(x))
    z=new.h8_analyze(r); obs=z["observability"]["metrology_alignment"]
    ck("active_H8_base",strip(z)==stable(base))
    pr=obs["f3_probe"]["windows"][0]
    expected=old.s57_qualified_battery(x,backend="f3",m_embed=8,tau_override=2,order="ordered_time",dt=1,clock_provenance="fixture clock")
    ck("probe_all29_exact",pr["all29"]==expected["fields"])
    ck("legacy_not_overridden",obs["profiles"][0]["fields"]["PCAIntrinsic95"]["requested_m"]==6 and pr["fields"]["PCAIntrinsic95"]["requested_m"]==8)
    for name,grid in pr["reference_grid"].items():
        ck("grid_1_to_10",[v["R"] for v in grid]==list(range(1,11)))
        for row in grid:
            if row["offset_d_minus_R"] is not None:
                ck("grid_conditional",row["offset_d_minus_R"]==pr["fields"][name]["value"]-row["R"] and row["R"]<=pr["fields"][name]["constructed_m"])
    suffix=copy.deepcopy(r);suffix["values"].append("future");suffix["axis"].append("future")
    ck("prefix_future",z==new.h8_analyze(suffix))
    j=req_joint(); before=old.h8_analyze(j); j["observability"]=packet(96,"y",True)
    jz=new.h8_analyze(j);jo=jz["observability"]["metrology_alignment"]
    ck("joint_legacy_exact",strip(jz)==stable(before))
    ck("joint_all_roles",len(jo["profiles"])==4)
    matrix=np.column_stack([m["values"] for m in j["members"] if m["name"] in ("y","c","z")])
    d=old.s80_f3_cloud_detail(matrix, order="unordered",max_points=72,seed=134,k=10,theiler=0)
    ck("joint_existing_primitive",jo["joint_cloud"]["windows"][0]["geometry"]==d)
    perm=np.random.default_rng(134).permutation(len(matrix));ck("direct_cloud_permutation",old.s80_f3_cloud_detail(matrix[perm], order="unordered",max_points=72,seed=134,k=10,theiler=0)==d)
    current=copy.deepcopy(j)
    current["members"][1]["resolution"]=1000
    b=new.h8_analyze(current)["observability"]["metrology_alignment"]["joint_cloud"]
    ck("resolution_refused_before_standardize",b["windows"][0]["geometry"] is None and b["windows"][0]["status"]=="REFUSED_ROLE_NUMERIC_SUPPORT")
    current=copy.deepcopy(j);current["members"][1]["value_unit"]="A"
    b=new.h8_analyze(current)["observability"]["metrology_alignment"]["joint_cloud"]
    ck("mixed_units_refused",b["status"]=="REFUSED_MIXED_DECLARED_UNITS")
    current=copy.deepcopy(j);current["members"][1]["available_at_exclusive"][0]=97;current["members"][1]["values"][0]="future"
    b=new.h8_analyze(current)["observability"]["metrology_alignment"]["joint_cloud"]
    ck("future_joint_refused",b["status"]=="REFUSED_JOINT_SUPPORT")
    current=copy.deepcopy(j);current["members"][1]["values"]=[1.]*96
    b=new.h8_analyze(current)["observability"]["metrology_alignment"]["joint_cloud"]
    ck("constant_coordinate_explicit",b["windows"][0]["geometry"]["columns"][0]["status"]=="EXACT_CONSTANT_COLUMN_EXCLUDED")
    for key,val in [('expected',{'m':True,'tau':2,'theiler':0}),('f3_probe',{'role':'signal','m_embed':9,'tau_override':1}),('reference_grid',1),('joint_cloud',packet(96,'y',True)["metrology_alignment"]["joint_cloud"])]:
        bad=copy.deepcopy(r);bad["observability"]["metrology_alignment"][key]=val
        try:new.h8_analyze(bad)
        except ValueError:ck("malformed_refused",True)
        else:ck("malformed_refused",False)
    # Previous inverse contract tests unchanged; direct route witnesses.
    ck("parent_previous_selftest",new._s132_scope_alignment_selftest()["all_passed"])
    a.examples.mkdir(parents=True,exist_ok=True)
    for name,q,result in [('mono',r,z),('joint',j,jz)]:
        file=a.examples/(name+'_request.json');file.write_text(json.dumps(q,indent=2,allow_nan=False)+'\n')
        output=cli(a.candidate,['--h8','--input',str(file)])
        ck("CLI_H8_exact",output==json.loads(json.dumps(result,allow_nan=False)))
        (a.examples/(name+'_result.json')).write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    with tempfile.TemporaryDirectory() as td:
        csv=Path(td)/'signal.csv';csv.write_text('x\n'+'\n'.join(str(v) for v in x)+'\n')
        args=['--qualified-battery','--input',str(csv),'--column','x','--backend','f3','--m-embed','8','--tau-override','2']
        old_cli=cli(a.parent,args); new_cli=cli(a.candidate,args+['--metrology-alignment'])
        fields=new_cli.pop("metrology_alignment")
        ck("CLI_qualified_old_exact",old_cli==new_cli)
        ck("CLI_cap",fields["TwoNN"]["requested_m_above_algorithmic_cap"])
    a.out.write_text(json.dumps({"parent":sha(a.parent),"candidate":sha(a.candidate),"assertions":sum(CHECK.values()),
                    "counts":dict(CHECK),"configurations":metric_records,
                    "scientific_adoption":False},sort_keys=True,indent=2,allow_nan=False)+'\n')
    print(sum(CHECK.values()),"checks")
if __name__=="__main__":main()
