#!/usr/bin/env python3
"""Independent finite-catalog oracles, all 29 fields, CLI/H8 and work bounds."""
import argparse,ast,collections,copy,hashlib,importlib.util,json,math,os,random,subprocess,sys,tempfile,warnings
from fractions import Fraction
from pathlib import Path
import xml.etree.ElementTree as ET
os.environ.update(OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",NUMEXPR_NUM_THREADS="1",PYTHONHASHSEED="0")
import numpy as np
HERE=Path(__file__).resolve().parent
OLD_PATH=HERE.parent.parent/"s117/E/TLog_V3_6_0_Universel_Candidate.py"
NEW_PATH=Path(os.environ.get("TLOG_V361",str(HERE/"TLog_V3_6_1_Universel_Candidate.py")))
EXPECTED="4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a"
COUNTS=collections.Counter()
def sha(raw):return hashlib.sha256(raw).hexdigest()
def require(v,k):
    if not bool(v):raise AssertionError(k)
    COUNTS[k]+=1
def load(p,name):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
OLD,NEW=load(OLD_PATH,"s117_old"),load(NEW_PATH,"s117_new")
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False,ensure_ascii=False)+"\n")
def strict(b):return json.loads(b,parse_constant=lambda k:(_ for _ in ()).throw(ValueError(k)))
def number(v):
    # Independent exact oracle: decoded binary64 and string decimals are
    # deliberately distinct quantities; no tolerance/rounding.
    return Fraction(v)
def coordinate(cid,level,kind="numeric",**extra):
    return dict(id=cid,level=level,scale="declared "+level,role="probe",field=None,
                backend="external",quantity_type="declared fixture",unit="arb",
                kind=kind,support="synthetic reference support",**extra)
def packet(bounds,kind="numeric",obs=False,**extra):
    q={"status":"declared_bound","provenance":"fixture",
       ("bounds" if kind=="numeric" else "categories"):bounds}
    if obs:q.update(available_at_exclusive=128,resolution_declared=True,independence_declared=False)
    q.update(extra)
    return q
def unknown(obs=False):
    q={"status":"not_established","provenance":"fixture no bound"}
    if obs:q.update(available_at_exclusive=128,resolution_declared=False,independence_declared=False)
    return q
def base(coords,observations,hypotheses,views,questions=("mechanism","transport","acquisition")):
    return {"schema":"tlog-finite-inverse-v1","cutoff_exclusive":128,
            "questions":list(questions),"coordinates":coords,"observations":observations,"views":views,
            "catalog":{"id":"fixture","provenance":"explicit finite synthetic grid",
                       "available_at_exclusive":4,"frozen_before_observation_declared":True,"hypotheses":hypotheses}}
def h(hid,pred,labels):
    return dict(id=hid,predictions=pred,labels=dict(zip(("mechanism","transport","acquisition"),labels)))
def bound(q,kind,obs=False):
    if q is None or q["status"]!="declared_bound":return None
    if obs and (q["available_at_exclusive"]>128 or not q["resolution_declared"]):return None
    return tuple(map(number,q["bounds"])) if kind=="numeric" else set(q["categories"])
def overlap(a,b,kind):
    if kind=="numeric":
        # Case-wise disjointness, independently implemented.
        return not (a[1]<b[0] or b[1]<a[0])
    return bool(a&b)
def oracle(req,out):
    # Build exact resolved constraints independently by recursive closure.
    coord={c["id"]:c["kind"] for c in req["coordinates"]}
    view={v["id"]:v for v in req["views"]}
    rows={p["id"]:p for p in req["catalog"]["hypotheses"]}
    def closure(vid):
        item=view[vid];s=set(item["coordinates"])
        for parent in item["extends"]:s |= closure(parent)
        return s
    for vid,v in out["views"].items():
        cids=closure(vid)
        compatible=[];fully=[];unresolved=[]
        ids=[r["id"] for r in v["all_hypotheses"]]
        require(sorted(ids)==sorted(rows),"all candidate rows retained")
        oracle_rows={}
        for hid,p in sorted(rows.items()):
            disjoint=[];missing=[];overlaps=0
            for cid in sorted(cids):
                k=coord[cid]
                a=bound(req["observations"].get(cid),k,True);b=bound(p["predictions"].get(cid),k)
                if a is None:
                    missing.append({"id":cid,"reason":"OBSERVATION_UNRESOLVED"})
                elif b is None:
                    missing.append({"id":cid,"reason":"PREDICTION_UNRESOLVED"})
                elif overlap(a,b,k): overlaps+=1
                else:disjoint.append(cid)
            oracle_rows[hid]=(disjoint,missing,overlaps)
            if not disjoint:
                compatible.append(hid)
                (unresolved if missing else fully).append(hid)
        for r in v["all_hypotheses"]:
            require((r["disjoint_coordinates"],r["unresolved_coordinates"],r["overlap_count"])==oracle_rows[r["id"]],"independent ternary coordinate oracle")
        require(v["included_coordinates"]==sorted(cids),"explicit view closure")
        require(v["not_excluded_ids"]==compatible,"exact not-excluded set")
        require(v["fully_tested_compatible_ids"]==fully and v["unresolved_not_excluded_ids"]==unresolved,"separate full and unresolved sets")
        expected_status=("OUT_OF_CATALOG_GIVEN_QUALIFIED_CONSTRAINTS" if not compatible else
                         "ABSTAIN_INCOMPLETE_SUPPORT" if unresolved else
                         "CONDITIONAL_SINGLETON_NOT_CERTIFIED" if len(compatible)==1 else "AMBIGUOUS_FINITE_COMPATIBILITY_SET")
        require(v["status"]==expected_status,"view status independent")
        for par in view[vid]["extends"]:
            require(set(v["not_excluded_ids"])<=set(out["views"][par]["not_excluded_ids"]),"declared nested sets")
        for q,res in v["questions"].items():
            labels=sorted({rows[hid]["labels"][q] for hid in compatible})
            require(res["labels"]==labels and res["physical_certification"] is False,"same set question projections")
            want=("OUT_OF_CATALOG_GIVEN_QUALIFIED_CONSTRAINTS" if not compatible else
                  "ABSTAIN_INCOMPLETE_SUPPORT" if unresolved else
                  "CONDITIONAL_SINGLE_LABEL_NOT_CERTIFIED" if len(labels)==1 else "AMBIGUOUS_LABEL_SET")
            require(res["status"]==want,"question labels never forced")
        mc=out["mc_diagnostic"]
        if mc is not None:
            sample=set(mc["sampled_catalog_ids"]);r=mc["views"][vid]
            require(r["sample_not_excluded_ids"]==sorted(sample&set(compatible)),"MC hit audit")
            require(r["missed_exact_not_excluded_ids"]==sorted(set(compatible)-sample),"MC missed aliases explicit")
            require(mc["used_to_prune"] is False and mc["probability_estimated"] is False,"MC diagnostic only")
        acq=out["acquisition_diagnostic"]
        if acq is not None and acq["status"]=="AVAILABLE_CONDITIONAL_PAIR_COUNTS":
            for a in acq["views"][vid]["candidates"]:
                cid=a["coordinate"];kind=coord[cid]
                if bound(req["observations"].get(cid),kind,True) is not None:
                    require(a["status"]=="ALREADY_QUALIFIED_OBSERVATION","observed coordinate excluded from menu");continue
                counts=[0,0,0]
                qcounts={q:[0,0,0] for q in req["questions"]}
                for i,x in enumerate(compatible):
                    for y in compatible[:i]:
                        p=bound(rows[x]["predictions"].get(cid),kind)
                        r=bound(rows[y]["predictions"].get(cid),kind)
                        miss=p is None or r is None
                        disjoint=not miss and not overlap(p,r,kind)
                        counts[0]+=1;counts[1]+=int(disjoint);counts[2]+=int(miss)
                        for q in qcounts:
                            if rows[x]["labels"][q]!=rows[y]["labels"][q]:
                                qcounts[q][0]+=1;qcounts[q][1]+=int(disjoint);qcounts[q][2]+=int(miss)
                require(counts==[a["candidate_pairs"],a["disjoint_pairs"],a["unresolved_pairs"]],"acquisition pair count oracle")
                for q,c in qcounts.items():require(c==[a["by_question"][q]["different_label_pairs"],a["by_question"][q]["disjoint_pairs"],a["by_question"][q]["unresolved_pairs"]],"acquisition question oracle")
    require(out["posterior_probability"] is None and out["automatic_regime"] is None and out["causal_inference"]=="NOT_ESTABLISHED" and out["physical_qualification"]=="NOT_ESTABLISHED","no posterior causality or regime")

def make_world(seed):
    r=random.Random(seed)
    coords=[coordinate(f"d{i}",("micro","meso","macro")[i%3],"categorical" if i%4==0 else "numeric") for i in range(11)]
    obs={}
    for c in coords:
        cid,k=c["id"],c["kind"]
        if r.random()<.15:continue
        if r.random()<.15:obs[cid]=unknown(True);continue
        lo=r.randint(-6,6);hi=lo+r.randint(0,5)
        bounds=[str(lo/2),str(hi/2)] if k=="numeric" else r.sample(["x","y","z"],r.randint(1,3))
        obs[cid]=packet(bounds,k,True,resolution_declared=r.random()>.13,available_at_exclusive=129 if r.random()<.13 else 128)
    hypotheses=[]
    for j in range(19):
        pred={}
        for c in coords:
            cid,k=c["id"],c["kind"]
            if r.random()<.13:continue
            if r.random()<.1:pred[cid]=unknown();continue
            lo=r.randint(-6,6);hi=lo+r.randint(0,5)
            bounds=[str(lo/2),str(hi/2)] if k=="numeric" else r.sample(["x","y","z"],r.randint(1,3))
            pred[cid]=packet(bounds,k)
        hypotheses.append(h(f"H{j:02}",pred,(f"M{j%4}",f"T{j%3}",f"A{j%2}")))
    q=base(coords,obs,hypotheses,[{"id":"micro","coordinates":["d0","d1","d2"],"extends":[]},
         {"id":"macro_only","coordinates":["d3","d4"],"extends":[]},
         {"id":"joint","coordinates":["d5","d6"],"extends":["micro","macro_only"]},
         {"id":"full","coordinates":["d7","d8","d9","d10"],"extends":["joint"]}])
    q["mc"]={"draws":3,"seed":seed};q["acquisition_candidates"]=["d8","d10"]
    return q

def exact_fixture():
    coords=[coordinate("d","micro"),coordinate("q","meso"),coordinate("r","macro"),coordinate("p","future")]
    obs={"d":packet(["1","1"],obs=True),"q":packet([2,2],obs=True),"r":packet([0,0],obs=True),
         "p":packet({"not":"decoded"},obs=True,available_at_exclusive=129)}
    rows=[
        h("alias-A",{"d":packet([1,1]),"q":packet([2,2]),"r":packet([0,0]),"p":packet([0,1])},("M1","T1","A1")),
        h("alias-B",{"d":packet([1,1]),"q":packet([2,2]),"r":packet([0,0]),"p":packet([2,3])},("M2","T1","A2")),
        h("other",{"d":packet([3,4]),"q":packet([2,2]),"r":packet([0,0])},("M3","T2","A3")),
        h("unresolved",{"d":packet([1,1]),"q":packet([2,2]),"r":unknown()},("M4","T2","A3")),
    ]
    views=[{"id":"micro","coordinates":["d"],"extends":[]},{"id":"meso","coordinates":["q"],"extends":["micro"]},
           {"id":"macro","coordinates":["r"],"extends":["meso"]},{"id":"macro_only","coordinates":["r"],"extends":[]}]
    req=base(coords,obs,rows,views);req["mc"]={"draws":1,"seed":17};req["acquisition_candidates"]=["p"]
    return req

def run(path,flags,ok=True):
    p=subprocess.run([sys.executable,str(path),*map(str,flags)],capture_output=True,timeout=180)
    require((p.returncode==0)==ok,"CLI outcome")
    if not ok:require(not p.stdout,"CLI error stdout remains empty")
    return p.stdout,p.stderr
def remove_version(v):
    if isinstance(v,list):return [remove_version(q) for q in v]
    if isinstance(v,dict):return {k:remove_version(q) for k,q in v.items() if k!="candidate"}
    return v
def astfuncs(path):
    return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(path.read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}

def main():
    require(sha(OLD_PATH.read_bytes())==EXPECTED,"parent exact")
    a,b=astfuncs(OLD_PATH),astfuncs(NEW_PATH)
    changed=sorted(k for k in a.keys()&b if a[k]!=b[k]);added=sorted(b.keys()-a.keys())
    require(a.keys()<=b.keys(),"no historical function removed")
    require(set(changed)=={"_h8_observability_svg","_s117_packet","_s117_questions","finite_inverse_catalog","finite_inverse_cli","v25_manifest","v30_capabilities","main"},"only approved existing function changes")
    require(set(added)=={"_s117_decode_bound","_s120_certificate_contract","_s120_certificate_selftest","_s120_coordinate_evidence","_s120_project_certificate"},"added functions limited to certificate")
    require(OLD.THEORY_ORIGINAL==NEW.THEORY_ORIGINAL and OLD.THEORY_V24==NEW.THEORY_V24 and OLD.h8_registry()==NEW.h8_registry(),"both theory texts/29 registry exact")
    for i in range(80):
        req=make_world(i)
        out=NEW.finite_inverse_catalog(req);oracle(req,out);require(OLD.finite_inverse_catalog(req)==out,"legacy API exact parent parity")
        perm=copy.deepcopy(req);r=random.Random(i);r.shuffle(perm["coordinates"]);r.shuffle(perm["views"]);r.shuffle(perm["questions"]);r.shuffle(perm["catalog"]["hypotheses"])
        for v in perm["views"]:r.shuffle(v["coordinates"]);r.shuffle(v["extends"])
        require(NEW.finite_inverse_catalog(perm)==out,"permutation invariant named graph")
    witness=exact_fixture();result=NEW.finite_inverse_catalog(witness);oracle(witness,result)
    require(result["views"]["macro"]["not_excluded_ids"]==["alias-A","alias-B","unresolved"],"exact aliases and missing retained")
    require(result["views"]["macro"]["questions"]["transport"]["status"]=="ABSTAIN_INCOMPLETE_SUPPORT","unknown not falsely eliminates")
    tested=copy.deepcopy(witness);tested["catalog"]["hypotheses"].pop()
    r=NEW.finite_inverse_catalog(tested)
    require(r["views"]["macro"]["questions"]["transport"]["status"]=="CONDITIONAL_SINGLE_LABEL_NOT_CERTIFIED" and r["views"]["macro"]["questions"]["mechanism"]["status"]=="AMBIGUOUS_LABEL_SET","one question identifiable while another ambiguous")
    require(r["views"]["macro"]["status"]=="AMBIGUOUS_FINITE_COMPATIBILITY_SET","MC singleton cannot certify exact singleton")
    seeds=[]
    for seed in range(12):
        w=copy.deepcopy(tested);w["mc"]["seed"]=seed
        q=NEW.finite_inverse_catalog(w)
        require(q["views"]==r["views"],"seed cannot alter exact retained set")
        seeds.extend(q["mc_diagnostic"]["sampled_catalog_ids"])
    require(len(set(seeds))>1,"seed changes subset")
    dec=base([coordinate("a","micro")],{"a":packet(["0.1","0.1"],obs=True)},
             [h("decimal",{"a":packet(["0.1","0.1"])},("M","T","A")),h("binary",{"a":packet([.1,.1])},("B","T","A"))],
             [{"id":"one","coordinates":["a"],"extends":[]}])
    require(NEW.finite_inverse_catalog(dec)["views"]["one"]["not_excluded_ids"]==["decimal"],"no hidden float tolerance / exact decimal binary distinction")
    # The actual historical 29 are preserved and reusable as declared typed
    # packets. No inference that the point bounds are physically calibrated.
    rng=np.random.default_rng(117);fixtures=[rng.normal(size=65),np.exp(-np.arange(128)/12),np.sin(np.arange(128)*.25)]
    all_fields=[];observations={};predictions={}
    for backend in ("native","f3"):
        for i,x in enumerate(fixtures):
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                old=OLD.s57_qualified_battery(x,backend=backend)
                new=NEW.s57_qualified_battery(x,backend=backend)
            require(old==new,"full qualified battery parity including C8 overshoots")
            for f,row in old["fields"].items():
                require(NEW.s57_typed_field_contract(f,backend)==row["typed_contract"],"shared actual backend type contract exact")
                if i!=0:continue
                cid=backend+":"+f
                c=coordinate(cid,"micro" if backend=="native" else "macro")
                c.update(field=f,backend=backend,kind=row["kind"],unit=row["unit"],quantity_type=row["quantity_type"])
                all_fields.append(c)
                if row["value"] is None:
                    observations[cid]=unknown(True);predictions[cid]=unknown()
                else:
                    v=row["value"];bounds=[v,v] if row["kind"]=="numeric" else [v]
                    observations[cid]=packet(bounds,row["kind"],True);predictions[cid]=packet(bounds,row["kind"])
    fields_req=base(all_fields,observations,[h("reference",predictions,("M","T","A"))],
        [{"id":"all29both","coordinates":[c["id"] for c in all_fields],"extends":[]}])
    fr=NEW.finite_inverse_catalog(fields_req);oracle(fields_req,fr)
    require(len(all_fields)==58 and {c["field"] for c in all_fields}==set(OLD.V25_BATTERY_NAMES),"all 29 per both backends")
    def bad(req,label):
        try:NEW.finite_inverse_catalog(req)
        except ValueError:require(True,label)
        else:raise AssertionError(label)
    for label,fn in [
        ("duplicate coordinate",lambda q:q["coordinates"].append(q["coordinates"][0])),
        ("unknown observation",lambda q:q["observations"].update(zzz=packet([0,1],obs=True))),
        ("unknown prediction",lambda q:q["catalog"]["hypotheses"][0]["predictions"].update(zzz=packet([0,1]))),
        ("catalog future",lambda q:q["catalog"].update(available_at_exclusive=129)),
        ("inverted interval",lambda q:q["observations"]["d"].update(bounds=[2,1])),
        ("bool endpoint",lambda q:q["observations"]["d"].update(bounds=[True,True])),
        ("invalid bool independence",lambda q:q["observations"]["d"].update(independence_declared=1)),
        ("unknown packet qualification",lambda q:q["observations"]["d"].update(status="guess")),
        ("unqualified nonempty bound",lambda q:q["observations"]["d"].update(status="not_established")),
        ("duplicate hypothesis",lambda q:q["catalog"]["hypotheses"].append(q["catalog"]["hypotheses"][0])),
        ("missing question label",lambda q:q["catalog"]["hypotheses"][0]["labels"].pop("transport")),
        ("unknown view coordinate",lambda q:q["views"][0]["coordinates"].append("zzz")),
        ("cyclic view",lambda q:q["views"][0]["extends"].append("macro")),
        ("MC seed bool",lambda q:q["mc"].update(seed=True)),
        ("MC draw above cap",lambda q:q["mc"].update(draws=5)),
    ]:
        q=copy.deepcopy(witness);fn(q);bad(q,label)
    x=copy.deepcopy(fields_req);x["coordinates"][0]["quantity_type"]="wrong";bad(x,"historical type mismatch")
    x=copy.deepcopy(fields_req);x["coordinates"][0]["unit"]="wrong";bad(x,"historical unit mismatch")
    x=copy.deepcopy(fields_req);x["coordinates"][0]["field"]="unknown";bad(x,"unknown historical field")
    # Full 11,520-row benchmark comparable in cardinality to S117-A; this is
    # a new purely computational fixture, not a replay of scientific results.
    n=11520;coords=[coordinate("a","micro"),coordinate("b","meso"),coordinate("c","prospective")]
    hypotheses=[h(f"H{i:05}",{"a":packet([0,0]),"b":packet([i%2,i%2]),"c":packet([i%3,i%3])},(f"M{i%3}",f"T{i%4}",f"A{i%5}")) for i in range(n)]
    large=base(coords,{"a":packet([0,0],obs=True),"b":packet([1,1],obs=True)},hypotheses,
               [{"id":"micro","coordinates":["a"],"extends":[]},{"id":"joint","coordinates":["b"],"extends":["micro"]}])
    large["mc"]={"draws":32,"seed":117};large["acquisition_candidates"]=["c"]
    lg=NEW.finite_inverse_catalog(large)
    require(len(lg["views"]["micro"]["not_excluded_ids"])==n,"11520 catalog exact full view")
    require(lg==OLD.finite_inverse_catalog(large),"large legacy API exact parent parity")
    require(lg["views"]["joint"]["not_excluded_ids"]==[f"H{i:05}" for i in range(1,n,2)],"11520 catalog exact restrictive view")
    require(lg["acquisition_diagnostic"]["status"]=="REFUSED_PAIR_WORK_BUDGET" and lg["acquisition_diagnostic"]["exact_compatibility_retained"],"acquisition explicit budget refusal preserves exact")
    require(lg["mc_diagnostic"]["views"]["micro"]["missed_count"]==n-32,"large MC misses explicitly counted")
    oversized=copy.deepcopy(witness);oversized["catalog"]["hypotheses"]=[{}]*16385
    bad(oversized,"hypothesis cap")
    limit=copy.deepcopy(witness);limit["coordinates"]=[coordinate(f"J{i}","micro") for i in range(128)];limit["observations"]={}
    limit["views"]=[{"id":"huge","coordinates":["J0"],"extends":[]}]
    limit["catalog"]["hypotheses"]=[{}]*2050
    bad(limit,"matrix work budget")
    # Actual CLI including isolated source, strict JSON, no overwrite,
    # H8 opt-in attachment and figure export. Historical H8 without new option
    # must produce same canonical report modulo version (including S116).
    with tempfile.TemporaryDirectory() as tmp:
        t=Path(tmp);isolated=t/NEW_PATH.name;isolated.write_bytes(NEW_PATH.read_bytes())
        require(list(t.iterdir())==[isolated],"autonomous standalone")
        p=t/"catalog.json";dump(p,witness)
        flags=["--inverse-catalog","--input",p]
        raw=run(isolated,flags)[0];require(raw==run(OLD_PATH,flags)[0],"legacy actual CLI byte parity")
        require(strict(raw)==result,"standalone actual CLI exact API result")
        require(raw==run(isolated,flags)[0],"standalone CLI deterministic byte replay")
        output=t/"output.json";run(isolated,flags+["--output",output])
        require(output.read_bytes()==raw,"exclusive output exact")
        run(isolated,flags+["--output",output],False);require(output.read_bytes()==raw,"overwrite refused")
        prior=p.read_bytes();run(isolated,flags+["--output",p],False);require(p.read_bytes()==prior,"input overwrite refused")
        malformed=t/"malformed.json"
        malformed.write_text('{"schema":"x","schema":"y"}')
        run(isolated,["--inverse-catalog","--input",malformed],False)
        malformed.write_text('{"x":NaN}')
        run(isolated,["--inverse-catalog","--input",malformed],False)
        malformed.write_text('{"x":1e400}')
        run(isolated,["--inverse-catalog","--input",malformed],False)
        # Existing H8 standalone and opt-in preserve all raw outputs.
        n2=128;x=rng.normal(size=n2)
        req={"schema":"tlog-h8-v1","values":x.tolist(),"axis":list(range(n2)),
             "axis_kind":"time","axis_unit":"s","value_unit":"arb","order":"ordered","expected_step":1,
             "clock_provenance":"fixture","windows":[{"name":"micro","start":64,"stop":128},{"name":"macro","start":0,"stop":128}],
             "source":"synthetic conservation fixture","backend":"f3","cutoff":128}
        h8=t/"h8.json";dump(h8,req);oldreport=strict(run(OLD_PATH,["--h8","--input",h8])[0]);newreport=strict(run(isolated,["--h8","--input",h8])[0])
        require(remove_version(oldreport)==remove_version(newreport),"H8 no-opt report exact parity")
        req["observability"]={"schema":"tlog-h8-observability-v1","inverse_catalog":witness}
        dump(h8,req);fig=t/"figures";out=strict(run(isolated,["--h8","--input",h8,"--figures-dir",fig])[0])
        require(out["observability"]["inverse_catalog"]==result,"same inverse core H8 integrated")
        require(out["observability"]["external_support_link_to_h8_verified"] is False,"no inferred observation equivalence")
        bare=copy.deepcopy(out);bare.pop("observability")
        require(bare==newreport,"H8 opt-in does not change 29 report")
        sv=[f for f in fig.glob("*.svg") if "catalogue-inverse" in f.name]
        require(len(sv)==1,"inverse SVG exported")
        for f in fig.glob("*.svg"):ET.fromstring(f.read_text());require(True,"SVG strict XML")
        (HERE/"example_inverse.svg").write_bytes(sv[0].read_bytes())
        diff=copy.deepcopy(req);diff["observability"]["inverse_catalog"]["cutoff_exclusive"]=127
        dump(h8,diff);run(isolated,["--h8","--input",h8],False)
        diff=copy.deepcopy(req);diff.pop("cutoff");dump(h8,diff);run(isolated,["--h8","--input",h8],False)
        # Joint H8 with 4 actual roles retains same core, no implicit relation.
        n3=128;axis=list(range(n3));members=[]
        for name in ("ax","y","c","f"):
            members.append({"name":name,"values":rng.normal(size=n3).tolist(),"axis":axis,"axis_unit":"s",
                            "axis_provenance":"fixture","source":"synthetic","group":"g","value_unit":"arb","available_at_exclusive":list(range(1,n3+1))})
        joint={"schema":"tlog-h8-multiflux-v1","axis":axis,"axis_kind":"time","axis_unit":"s","axis_provenance":"fixture","group":"g","expected_step":1,"order":"ordered","backend":"f3","cutoff":n3,
               "roles":{"axis":"ax","target":"y","controls":["c"],"fluxes":["f"]},"windows":[{"name":"micro","start":64,"stop":128},{"name":"macro","start":0,"stop":128}],"members":members}
        j=t/"joint.json";dump(j,joint);oldj=strict(run(OLD_PATH,["--h8","--input",j])[0]);newj=strict(run(isolated,["--h8","--input",j])[0])
        require(remove_version(oldj)==remove_version(newj),"joint no-opt historical exact parity")
        joint["observability"]=req["observability"];dump(j,joint);integrated=strict(run(isolated,["--h8","--input",j])[0])
        require(integrated["observability"]["inverse_catalog"]==result,"joint same inverse core")
        integrated.pop("observability");require(integrated==newj,"joint existing outputs unchanged")
        # Readback cutoff mismatch and refusal remain safe, external result only.
        joint["members"][1]["available_at_exclusive"][0]=129;joint["members"][1]["values"][0]={"future":"not read"}
        dump(j,joint);refused=strict(run(isolated,["--h8","--input",j])[0])
        require(refused["status"]=="REFUSED_JOINT_SUPPORT" and refused["observability"]["inverse_catalog"]==result,"refused H8 and external catalog separate")
    dump(HERE/"example_inverse_catalog.json",witness);dump(HERE/"example_inverse_result.json",result)
    summary={"candidate_sha256":sha(NEW_PATH.read_bytes()),"parent_sha256":EXPECTED,
             "assertions":sum(COUNTS.values()),"checks_by_category":dict(COUNTS),"changed_functions":changed,"added_functions":added,
             "random_oracle_worlds":80,"all29_native_f3_coordinates":len(all_fields),"benchmark_hypotheses":n,
             "benchmark_joint_retained":len(lg["views"]["joint"]["not_excluded_ids"]),
             "benchmark_micro_retained":len(lg["views"]["micro"]["not_excluded_ids"]),
             "benchmark_acquisition_status":lg["acquisition_diagnostic"]["status"],
             "benchmark_MC_missed":lg["mc_diagnostic"]["views"]["micro"]["missed_count"],"physical_certification":False}
    dump(HERE/"regression.json",summary);print(json.dumps(summary,sort_keys=True,indent=2))
if __name__=="__main__":main()
