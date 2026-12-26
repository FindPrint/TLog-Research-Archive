#!/usr/bin/env python3
"""Independent candidate seal + observation metadata cases in explicit CPU profile."""
import argparse, hashlib, importlib.util,json,math,pathlib,re,subprocess,sys
import numpy as np
import qualification_s54 as cpu
def req(x,msg):
    if not x:raise ValueError(msg)
def sha(x):return hashlib.sha256(x).hexdigest()
def norm(x):
    if isinstance(x,dict):return {k:norm(v) for k,v in x.items()}
    if isinstance(x,(tuple,list,np.ndarray)):return [norm(v) for v in x]
    if isinstance(x,np.generic):return norm(x.item())
    if isinstance(x,float) and not math.isfinite(x):return None
    return x
def save(p,x):
    p.write_text(json.dumps(norm(x),sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n")
def load(src):
    spec=importlib.util.spec_from_file_location("s57_candidate_checked",src);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);return m
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--candidate",type=pathlib.Path,required=True);ap.add_argument("--expected-sha",required=True);ap.add_argument("--require-vendor",choices=cpu.VENDORS,required=True);ap.add_argument("--profile",choices=cpu.PROFILES,required=True);ap.add_argument("--out",type=pathlib.Path,required=True);a=ap.parse_args();out=a.out;out.mkdir(parents=True,exist_ok=False)
    info=cpu.host_cpu();cpu.cpu_eligible(info,a.require_vendor,a.profile)
    from threadpoolctl import threadpool_info
    import scipy, scipy.linalg
    from numpy._core._multiarray_umath import __cpu_features__
    pools=[{k:v[k] for k in ("internal_api","version","architecture","num_threads","prefix") if k in v} for v in threadpool_info() if v.get("internal_api")=="openblas"]
    arch="Haswell" if a.profile=="portable_haswell_avx2" else "SkylakeX"
    req((sys.version_info.major,sys.version_info.minor,sys.version_info.micro)==(3,12,16) and np.__version__=="2.3.5" and scipy.__version__=="1.17.0","runtime versions")
    req(pools and all(v["architecture"]==arch and v["num_threads"]==1 and v["version"]=="0.3.30" for v in pools),"effective BLAS")
    flags={k for k,v in __cpu_features__.items() if v};required={"AVX2","FMA3"} if arch=="Haswell" else {"AVX512F","AVX512_SKX"};req(required<=flags,"SIMD")
    if arch=="Haswell":req(not(flags&{"AVX512F","AVX512CD","AVX512_SKX","AVX512_CLX","AVX512_CNL","AVX512_ICL","AVX512_SPR"}),"SIMD disabled")
    raw=a.candidate.read_bytes();req(sha(raw)==a.expected_sha,"external raw SHA not matched")
    seal=list(re.finditer(rb"(?m)^_TLOG_SOURCE_SEAL_SHA256 = '([0-9a-f]{64})'\n",raw));req(len(seal)==1,"unique canonical seal")
    start,end=seal[0].span(1);canon=sha(raw[:start]+b"0"*64+raw[end:]);req(canon==seal[0].group(1).decode(),"canonical full seal")
    # Independent literal section coverage check: verify reported hashes against bytes, not only flags.
    mod=load(a.candidate.resolve());man=mod.v25_manifest()
    verify=["theory_verified","sections_verified","registry_verified","legacy_static_verified","legacy_freeze_verified","extensions_static_verified","f3_registry_shared"]
    req(all(man.get(k) is True for k in verify),"manifest flags")
    req(man["full_source_seal"]["verified"] is True and man["full_source_seal"]["canonical_sha256"]==canon and man["monolith_sha256"]==a.expected_sha,"manifest seal cross-check")
    expected_sections=list(mod._TLOG_SECTION_SHA256)
    begins=re.findall(rb"(?m)^# === BEGIN TLOG ([^\r\n]+) ===\n",raw);ends=re.findall(rb"(?m)^# === END TLOG ([^\r\n]+) ===\n",raw)
    req([z.decode() for z in begins]==[z.decode() for z in ends]==expected_sections,"section namespace")
    for label in expected_sections:
        b=(f"# === BEGIN TLOG {label} ===\n").encode();e=(f"# === END TLOG {label} ===\n").encode();a0=raw.index(b)+len(b);a1=raw.index(e)
        req(sha(raw[a0:a1])==mod._TLOG_SECTION_SHA256[label]==man["sections"][label]["sha256"],"raw section")
    req(len(mod.V25_BATTERY_NAMES)==29 and len(set(mod.V25_BATTERY_NAMES))==29,"registry")
    x=np.sin(np.arange(96)*.19)+.2*np.cos(np.arange(96)*.71);gap=x.copy();gap[42]=np.nan
    cases=[("smooth",x,None,"ok",True),("constant",np.zeros(96),None,"constant",False),("gap",gap,None,"non_estimable_gap",False),("short",np.arange(8,dtype=float),None,"insufficient_data",False),("unresolved",np.arange(96)*.001,1.0,"unresolved_resolution",False)]
    rows=[]
    for name,s,res,status,allowed in cases:
        cadence={"unit":"sample_step","dt":.1,"test":"metadata_only"}
        metadata=mod.observation_support_metadata(s,resolution=res,cadence_metadata=cadence)
        req(metadata["execution_allowed"] is allowed and metadata["preflight"]["status"]==status,"preflight "+name)
        req(metadata["n_nominal"]==len(s) and list(metadata["fields"])==list(mod.V25_BATTERY_NAMES),"registry metadata "+name)
        req(len(metadata["fields"])==29 and metadata["cadence_metadata_not_used_by_estimators"]==cadence,"cadence metadata not consumed")
        for k,v in metadata["fields"].items():
            req(v["n_nominal"]==len(s) and v["n_finite"]==int(np.isfinite(s).sum()),"support counts")
            req(v["n_eff_independent"] is None and v["interval_per_field"] is None,"invented support/interval")
            req(v["validity_scope"]=="NUMERIC_SUPPORT_ONLY_NOT_PHYSICAL","validity scope")
            if not allowed:req(v["value"] is None and v["status"]=="NOT_EXECUTED_PREFLIGHT","refused field")
        if allowed:
            direct=mod.estimator_battery(s,resolution=res)
            req(all(norm(metadata["fields"][k]["value"])==norm(direct[k]) for k in direct),"metadata-only numeric parity")
        rows.append({"case":name,"status":status,"allowed":allowed,"fields":[{"name":k,"status":v["status"],"n_nominal":v["n_nominal"],"n_finite":v["n_finite"],"value":v["value"]} for k,v in metadata["fields"].items()]})
    extended=[]
    cli=lambda *args: subprocess.run([sys.executable,str(a.candidate.resolve()),*args],capture_output=True,text=True,timeout=180)
    # Candidate-specific tests required; no silent fallback to a prior route.
    req(all(k in mod.V30_ROUTES for k in ("--qualified-growth","--qualified-battery","--s57-multiflux")),"S57 routes")
    signal=out/"fixture.csv";rng=np.random.default_rng(573901);xx=rng.normal(size=160);signal.write_text("signal\n"+"".join(format(v,".17g")+"\n" for v in xx))
    def check_cli(flag,extra,target):
        dst=out/target
        p=cli(flag,"--input",str(signal),"--column","signal","--output",str(dst),*extra)
        req(p.returncode==0,flag+" failed: "+p.stderr[-500:]);return json.loads(dst.read_text())
    for backend in ("native","f3"):
        g=check_cli("--qualified-growth",["--backend",backend],"growth_"+backend+".json")
        direct=mod.s57_qualified_growth(xx,backend=backend)
        req(g["value_per_step"]==direct["value_per_step"],"growth direct parity")
        b=check_cli("--qualified-battery",["--backend",backend],"battery_"+backend+".json")
        raw=mod.estimator_battery(xx) if backend=="native" else mod.f3_compute_29_estimators(xx,6,None)
        req(b["registry_count"]==29 and all(norm(b["fields"][k]["value"])==norm(v) for k,v in raw.items()),"qualified battery raw parity")
        req(all(v["physical_qualification"]=="NOT_ESTABLISHED" and v["n_eff_independent"] is None for v in b["fields"].values()),"no physical promotion")
        req(b["fields"]["SpectralRegime"]["kind"]=="categorical","categorical not numeric")
        u=check_cli("--qualified-growth",["--backend",backend,"--order","unordered"],"unordered_"+backend+".json")
        req(u["status"]=="REFUSED_UNORDERED","unordered refusal")
        extended.append({"backend":backend,"growth_parity":True,"raw_fields_parity":29,"unordered_refusal":True})
    epoch=10**18
    fluxes=[{"name":"a","values":[1,None,3],"timestamps":[epoch,epoch+1,epoch+2],"timestamp_unit":"ns","ordered":True,"clock_id":"clock","unit":"V","acquisition_id":"source","acquired_count":4},{"name":"b","values":[5,7,None],"timestamps":[str(epoch+1),str(epoch+2),str(epoch+3)],"timestamp_unit":"ns","ordered":True,"clock_id":"clock","unit":"V","acquisition_id":"other","acquired_count":3}]
    fixture=out/"multiflux_fixture.json";save(fixture,{"fluxes":fluxes});dst=out/"multiflux.json";p=cli("--s57-multiflux","--input",str(fixture),"--output",str(dst));req(p.returncode==0,"multi-flux CLI")
    mf=json.loads(dst.read_text());req(mf==norm(mod.s57_multiflux_contract(fluxes)),"multi-flux direct parity")
    p,q=mf["pairs"];req(p["common_key_count"]==2 and p["common_valid_count"]==1 and p["signed_difference"]["mean"]==4 and q["signed_difference"]["mean"]==-4,"exact alignment and signed orientation")
    req(mf["budget"]["declared_unique_acquisition_count"]==7 and mf["causal_qualification"]=="NOT_ESTABLISHED","budget and inference scope")
    # Exact literal decimal seconds, not a Python float before serialization.
    for name,right,expected in (("decimal_distinct","1700000000.000000002",0),("decimal_equal","1700000000.000000001",1)):
        literal='{"fluxes":[{"name":"x","values":[1],"timestamps":[1700000000.000000001],"timestamp_unit":"s","ordered":true,"clock_id":"c","unit":"V"},{"name":"y","values":[2],"timestamps":['+right+'],"timestamp_unit":"s","ordered":true,"clock_id":"c","unit":"V"}]}'
        d=out/(name+"_fixture.json");d.write_text(literal);target=out/(name+".json")
        res=cli("--s57-multiflux","--input",str(d),"--output",str(target));req(res.returncode==0,"literal decimal CLI: "+res.stderr[-300:])
        result=json.loads(target.read_text());req(all(pair["common_key_count"]==expected for pair in result["pairs"]),"decimal token exact alignment "+name)
    extended.append({"multiflux_cli_parity":True,"epoch_ns":True,"orientations":2,"budget":7,"decimal_epoch_distinct":True,"decimal_epoch_equal":True})
    for flag in ("--verify","--selftest-fast","--selftest-all"):
        p=subprocess.run([sys.executable,str(a.candidate.resolve()),flag],capture_output=True,text=True,timeout=600)
        (out/(flag[2:]+".stdout")).write_text(p.stdout);(out/(flag[2:]+".stderr")).write_text(p.stderr);req(p.returncode==0,flag+" failed")
    req(sha(a.candidate.read_bytes())==a.expected_sha,"candidate modified")
    save(out/"candidate_qualification.json",{"status":"PASS_SOFTWARE_CASES_NOT_PHYSICS","candidate_sha":a.expected_sha,"canonical_sha":canon,"sections":len(expected_sections),"theory_verified":True,"profile":a.profile,"cpu_guest":info,"effective":{"openblas":pools,"simd":sorted(flags)},"cases":rows,"extended":extended})
if __name__=="__main__":main()
