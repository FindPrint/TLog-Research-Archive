#!/usr/bin/env python3
"""S57E: explicit exact profile certification plus limited cross-profile diagnostic."""
import argparse, collections, hashlib, io, json, math, pathlib, zipfile
import qualification_s54 as q
R=pathlib.Path(__file__).resolve().parent
POL=R/"POLICY_S57E.json";KNOWN="7e4193a7b63ee91c18435dfd2c0ca3a5f76c8b92b6b6acb2a0d91b10e1d8db9c"
def sha(b):return hashlib.sha256(b).hexdigest()
def req(b,s):
    if not b:raise ValueError(s)
req(sha(POL.read_bytes())==KNOWN,"policy changed")
P=json.loads(POL.read_text());NUM=P["cross_profile_numeric_policy"]
def read(b):
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d:raise ValueError("duplicated key")
            d[k]=v
        return d
    def bad(x):raise ValueError("nonfinite JSON")
    return json.loads(b,object_pairs_hook=unique,parse_constant=bad)
def tol(filename,root,p):
    if filename=="helpers.json" and len(p)>=3 and p[0]=="rows" and type(p[1])==int and p[2] in NUM["helpers_rows_values"]:
        field=root["rows"][p[1]]["field"];cfg=NUM["helpers_field_abs"].get(field)
        if isinstance(cfg,dict) and len(p)==4 and type(p[3])==int:return cfg.get(str(p[3]))
        if isinstance(cfg,(int,float)) and len(p)==3:return cfg
    if filename=="white_00.json":
        if len(p)==4 and p[0]=="all_rows" and p[1] in NUM["white_all_rows_lanes"] and type(p[2])==int:return NUM["white_fields_abs"].get(p[3])
        if len(p)==2 and p[0]=="gate":return NUM["white_gate_continuous_abs"].get(p[1])
    return None
def compare(filename,a,b):
    if filename=="ranks.json":return {"filename":filename,"byte_equal":a==b,"passed":a==b,"changes":0 if a==b else 1,"failures":[] if a==b else [{"path":[],"reason":"rank_file_bytes_not_equal"}],"max_abs":0.,"by_field":{}}
    x=read(a);y=read(b);errors=[];deltas=[];leaves=0;mx=0.;by=collections.defaultdict(lambda:{"count":0,"max_abs":0.,"bound":0.})
    def bad(p,reason):errors.append({"path":p,"reason":reason})
    def walk(u,v,p):
        nonlocal leaves,mx
        if type(u)!=type(v):bad(p,"type_changed");return
        if type(u)==dict:
            if set(u)!=set(v):bad(p,"keys_changed");return
            for k in sorted(u):walk(u[k],v[k],p+[k])
            return
        if type(u)==list:
            if len(u)!=len(v):bad(p,"length_changed");return
            for i,(r,s) in enumerate(zip(u,v)):walk(r,s,p+[i])
            return
        leaves+=1
        if type(u)==float:
            if not math.isfinite(u) or not math.isfinite(v):bad(p,"nonfinite_leaf");return
            sign_equal=math.copysign(1,u)==math.copysign(1,v)
            if u==v and sign_equal:return
            budget=tol(filename,x,p)
            diff=abs(u-v);mx=max(mx,diff)
            if budget is None:bad(p,"unlisted_float_changed")
            elif not sign_equal or (u==0)!=(v==0):bad(p,"zero_or_sign_changed")
            elif diff>budget:bad(p,"field_budget_exceeded")
            else:
                label=(x["rows"][p[1]]["field"]+(":"+str(p[3]) if len(p)==4 else "")) if filename=="helpers.json" else p[-1]
                row=by[label];row["count"]+=1;row["max_abs"]=max(row["max_abs"],diff);row["bound"]=budget
                deltas.append({"path":p,"old":u,"new":v,"abs":diff,"bound":budget})
            return
        if u!=v:bad(p,"exact_leaf_changed")
    walk(x,y,[])
    return {"filename":filename,"byte_equal":a==b,"passed":not errors,"leaf_count":leaves,"changes":len(deltas),"failed_count":len(errors),"max_abs":mx,"by_field":dict(by),"accepted_deltas":deltas,"failures":errors}
def references(p):
    req(q.sha_file(p)==q.S53_ARCHIVE_SHA,"S53 archive sha")
    with zipfile.ZipFile(p) as z:
        req(z.testzip() is None,"S53 CRC")
        out={name:{f:z.read(f"{name}/smoke_new/{f}") for f in q.PORTABLE} for name in ["candidate_historical","candidate_portable_final"]}
    for f in q.PORTABLE:
        req(sha(out["candidate_historical"][f])==q.HISTORICAL[f][1],"historic "+f)
        req(sha(out["candidate_portable_final"][f])==q.PORTABLE[f],"portable "+f)
    return out
def qualify(root,archive,profile,vendor):
    root=root.resolve();ref=references(archive);record=read((root/"qualification.json").read_bytes())
    exp_status="PASS_AMD_GUEST_REPORTED" if vendor=="AuthenticAMD" else "PASS_INTEL_LOCAL_ONLY"
    req(record["profile"]==profile and record["required_vendor"]==vendor,"profile/vendor mismatch")
    req(record["status"]==exp_status and record["engine_exit"]==0 and record["engine_executed"] and record["fallback"] is False,"engine failed")
    req(record["cpu"]["vendors"]==[vendor],"guest vendor mismatch")
    req(record["historical_golden_before"]==record["historical_golden_after"],"historic input changed")
    q.cpu_eligible(record["cpu"],vendor,profile)
    exact=q.checks_after  # own checksum pass below; no re-writing archived files.
    checked={};diag={}
    for f,(bundle,old) in q.HISTORICAL.items():
        p=root/"replay"/"work"/("smoke_new/"+f if f in q.TRACE_PATHS else f)
        raw=p.read_bytes();expect=q.PORTABLE[f] if profile=="portable_haswell_avx2" and f in q.PORTABLE else old
        actual=sha(raw);req(actual==expect,"exact profile mismatch: "+f)
        checked[f]={"actual":actual,"expected":expect,"historical":old,"same_as_historical":actual==old}
        if f in q.PORTABLE:
            row=compare(f,ref["candidate_historical"][f],raw);diag[f]=row;req(row["passed"],"numerical contract failed")
    return {"qualified":True,"guest_vendor":vendor,"profile":profile,"exact_six":checked,"field_specific_cross_profile_diagnostic":diag,"scope":"exact profile only, numeric tolerance never authorizes a different profile, no historical override"}
def provenance(archive,s55zip,s56zip):
    ref=references(archive);hist=ref["candidate_historical"]
    with zipfile.ZipFile(s55zip) as a,zipfile.ZipFile(s56zip) as b:
        req(a.testzip() is None and b.testzip() is None,"public wrapper CRC")
        witnesses={}
        for label,raw,expected,prefix in [
            ("S54_AMD",a.read("remote/S54_AMD_Postmerge_17908403130.zip"),"fc7bd182caf0e579c2de8c19baa497fbd43b5138ea91ad7ba77466902263f0b4","tlog-s45-smoke/smoke_new/"),
            ("S55_AMD",a.read("remote/S55_AMD_17917940637.zip"),"be3c51a3e23726d13c7efeca0fb8056563d38adffbf0b8a7096b4ecfeeaf65ea","s54-amd/replay/work/smoke_new/"),
            ("S56_AMD",b.read("S56_Main_S45_Diagnostic_51979491273.zip"),"dc17dc49b6424de18cc4c4beeafcdad5496cd3be5caa32b64d18418da4cea7f1","tlog-s45-smoke/smoke_new/")]:
            req(sha(raw)==expected,"artifact provenance")
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                req(z.testzip() is None,"nested CRC")
                dig={}
                for f in q.PORTABLE:
                    if prefix+f in z.namelist():
                        p=z.read(prefix+f);req(sha(p)==q.PORTABLE[f],"portable witness mismatch")
                        dig[f]={"sha256":sha(p),"historical_diag":compare(f,hist[f],p)}
                    else:dig[f]={"status":"MISSING_NOT_EXECUTED"}
                vendor=read(z.read("s54-amd/cpu.json"))["vendors"] if label=="S55_AMD" else ["AuthenticAMD"] if b"AuthenticAMD" in z.read("tlog-s45-diagnostic/cpu.txt") else []
                req(vendor==["AuthenticAMD"],"recorded guest identity")
                witnesses[label]={"archive_sha":expected,"guest_vendor":vendor,"files":dig}
    return {"scope":"archived AMD synthetic evidence, not new hardware execution","witnesses":witnesses}
def dump(p,d):p.write_text(json.dumps(d,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+"\n")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--s53",type=pathlib.Path,required=True);p.add_argument("--qualification-dir",type=pathlib.Path);p.add_argument("--profile",choices=q.PROFILES);p.add_argument("--vendor",choices=q.VENDORS);p.add_argument("--s55",type=pathlib.Path);p.add_argument("--s56",type=pathlib.Path);p.add_argument("--out",type=pathlib.Path,required=True);a=p.parse_args()
    if a.qualification_dir:
        data=qualify(a.qualification_dir,a.s53,a.profile,a.vendor)
    else:
        req(a.s55 and a.s56,"S55/S56 input required")
        data=provenance(a.s53,a.s55,a.s56)
    dump(a.out,data)
