#!/usr/bin/env python3
"""Independent C8 regression, S115 frozen witnesses, CLI, atlas and SVG."""
from pathlib import Path
import argparse
import ast
import collections
import copy
import csv
import gzip
import hashlib
import importlib.util
import json
import math
import os
import subprocess
import sys
import tempfile
import warnings
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor
os.environ.update(OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",NUMEXPR_NUM_THREADS="1",PYTHONHASHSEED="0")
import numpy as np

HERE=Path(__file__).resolve().parent
PARENT_SHA="8c5293e6cbb758c1d6ed498fdcf310a94547f7009aaaf76e4727dd33066673be"
PARENT=HERE.parent.parent/"s110/D/R1/TLog_V3_5_0_Universel_Candidate.py"
CANDIDATE=HERE/"TLog_V3_5_1_Universel_Candidate.py"
S115=HERE.parent.parent/"s115/root"
FIELDS=("TwoNN","LevinaBickel")
CHECKS=collections.Counter()

def sha(b):
    return hashlib.sha256(b).hexdigest()

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);sys.modules[name]=m
    spec.loader.exec_module(m)
    return m

def check(v, label):
    if not bool(v):
        raise AssertionError(label)
    CHECKS[label]+=1

def erase_metadata(data):
    if isinstance(data,list):
        return [erase_metadata(q) for q in data]
    if isinstance(data,tuple):
        return tuple(erase_metadata(q) for q in data)
    if isinstance(data,dict):
        return {k:erase_metadata(v) for k,v in data.items()
                if k not in ("embedding_dimension_check","embedding_dimension_diagnostics","candidate")}
    return data

def strict(s):
    return json.loads(s,parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))

def call(path,flags):
    r=subprocess.run([sys.executable,str(path),*map(str,flags)],capture_output=True,timeout=180)
    if r.returncode:
        raise ValueError((flags,r.returncode,r.stderr[-1800:]))
    return r.stdout

def dump(path,x):
    path.write_text(json.dumps(x,sort_keys=True,allow_nan=False,ensure_ascii=False)+"\n")

def reconstruct(key):
    d,l,k,n,mode=key
    if mode=="space":
        return np.exp(-np.arange(n)*.25*math.sqrt(l/k))
    t=np.arange(n)*.125
    if mode=="uniform":
        return np.exp(-l*t)
    return np.exp(-l*t-(d/2)*np.log1p(t))

def compare_record(row,m_expected):
    checks=row["embedding_dimension_check"]
    d=row["value"]
    assert checks["ambient_dimension"]==m_expected
    assert checks["physical_qualification"]=="NOT_ESTABLISHED"
    assert not checks["value_clipped"] and not checks["historical_status_changed"]
    if d is None or not row["status"].startswith("AVAILABLE"):
        assert checks["status"]=="NOT_ASSESSED_VALUE_UNAVAILABLE"
        assert checks["numerical_bound_conflict"] is None
        assert checks["excess"] is None
        return False
    action=("ABOVE_EMBEDDING_AMBIENT_BOUND" if d>m_expected else
            "EQUAL_EMBEDDING_AMBIENT_BOUND" if d==m_expected else "BELOW_EMBEDDING_AMBIENT_BOUND")
    assert checks["status"]==action
    assert checks["numerical_bound_conflict"]==(d>m_expected)
    assert checks["excess"]==max(0.0,d-m_expected)
    return d>m_expected

def actual_m(module,v,backend,m=6,tau=None):
    if backend=="f3":
        z=module.f3_zscore_1d(v)
        tau=int(tau) if tau is not None else max(1,min(module.f3_estimate_delay_lag(z,12),10))
        return {f: module.f3_takens_embed(z,min(m,cap),tau)[0].shape[1] for f,cap in zip(FIELDS,(6,8))}
    z=module._zscore(v)
    return {f:module.takens_embedding(z,*module._choose_embed_params(z,m_target=cap))[0].shape[1] for f,cap in zip(FIELDS,(6,8))}

OLD=load(PARENT,"s116_old")
NEW=load(CANDIDATE,"s116_new")
REG=OLD.h8_registry()["fields"]
CACHE=strict(gzip.decompress((S115/"batteries.json.gz").read_bytes()))

def replay(i):
    v=reconstruct(i["key"])
    mode=i["key"][-1]
    assert sha(mode.encode()+v.astype("<f8").tobytes())==i["hash"]
    kw=dict(backend="f3",order="undeclared" if mode=="space" else "ordered_time",
            dt=None if mode=="space" else .125,clock_provenance=None if mode=="space" else "exact synthetic temporal mesh")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        old=OLD.s57_qualified_battery(v,**kw);new=NEW.s57_qualified_battery(v,**kw)
    assert erase_metadata(new)==old
    vals={k:{"v":q["value"],"status":q["status"],"class":REG[k]["h8_class"],
             "support":q.get("support_qualification"),"temporal":q["temporal_qualification"]} for k,q in new["fields"].items()}
    assert vals==CACHE[i["hash"]]["29"]
    assert {k for k,q in new["fields"].items() if "embedding_dimension_check" in q}==set(FIELDS)
    sizes=actual_m(OLD,v,"f3")
    flags=[f for f in FIELDS if compare_record(new["fields"][f],sizes[f])]
    return {"key":i["key"],"hash":i["hash"],"flags":flags,
            "diagnostics":{f:new["fields"][f]["embedding_dimension_check"] for f in FIELDS}}

def astdefs(raw):
    return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}

def verify_atlas(report):
    atlas=report["observability"]["atlas"]
    roles=(report["role_reports"] if report["schema"]=="tlog-h8-multiflux-result-v1" else {"single":{"analysis":report}})
    seen={}
    for rv in atlas["roles"]:
        name=rv["role_name"]
        for w in rv["windows"]:
            windows={q["name"]:q for q in roles[name]["analysis"]["windows"]}
            rep=windows[w["window"]]["representations"][w["representation"]]
            check(w["C8"]["embedding_dimension_diagnostics"]==rep["classes"]["C8"]["embedding_dimension_diagnostics"],"atlas class diagnostic exact")
            for f,q in w["fields"].items():
                if f in FIELDS:
                    d=rep["fields"][f]["embedding_dimension_check"]
                    check(q["C8"]["embedding_dimension_check"]==d,"atlas field diagnostic exact")
                    seen[name,w["window"],w["representation"],f]=d
                else:
                    check("embedding_dimension_check" not in q["C8"],"atlas unrelated field excluded")
    for p in atlas["profiles"]:
        if p["field"] not in FIELDS:continue
        for end in p["endpoints"]:
            k=(p["role_name"],end["window"],p["representation"],p["field"])
            check(end["C8"]["embedding_dimension_check"]==seen[k],"atlas profile endpoint qualified")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=5)
    parser.add_argument("--output",type=Path,default=HERE/"regression.json")
    opts=parser.parse_args()
    check(sha(PARENT.read_bytes())==PARENT_SHA,"parent hash")
    old,new=astdefs(PARENT.read_text()),astdefs(CANDIDATE.read_text())
    changed=sorted(n for n in old.keys()&new if old[n]!=new[n])
    added=sorted(new.keys()-old.keys())
    check(old.keys()<=new.keys(),"functions preserved")
    check(set(changed)=={"_h8_window_report","_h8_response_atlas","_h8_svg_pages","s57_qualified_battery","v30_capabilities","v25_manifest","main"},"only diagnostic integration changed")
    check(set(added)=={"_s116_embedding_dimension_check","_s116_embedding_selftest"},"only diagnostic and tests added")
    check(OLD.THEORY_ORIGINAL==NEW.THEORY_ORIGINAL and OLD.THEORY_V24==NEW.THEORY_V24,"theory exact")
    check(OLD.h8_registry()==NEW.h8_registry(),"registry exact")
    unique={}
    for i in strict((S115/"profile_index.json").read_bytes()):
        unique.setdefault(i["hash"],i)
    check(len(unique)==111,"unique frozen profiles")
    with ProcessPoolExecutor(max_workers=opts.jobs) as ex:
        rows=list(ex.map(replay,unique.values()))
    counts=collections.Counter(f for r in rows for f in r["flags"])
    check(dict(counts)=={"TwoNN":64,"LevinaBickel":1},"S115 flags reproduced")
    witness=next(r for r in rows if r["key"]==[2,.08,.5,512,"point"])
    check(witness["flags"]==["TwoNN"],"S115 nominated witness")
    # Compare actual reconstructed m, including F3 reduced dimension and
    # very large overrides; no implementation-specific nominal m assumption.
    rng=np.random.default_rng(116)
    fixtures=[rng.normal(size=48),np.exp(-np.arange(96)/20),np.sin(np.arange(128)*.24)+.0001*rng.normal(size=128),rng.normal(size=193)]
    for v in fixtures:
        for m,tau in [(2,None),(4,2),(8,30),(6,None)]:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                kw={"backend":"f3","m_embed":m,"tau_override":tau}
                a=OLD.s57_qualified_battery(v,**kw);b=NEW.s57_qualified_battery(v,**kw)
            check(a==erase_metadata(b),"f3 varied actual embedding full parity")
            sizes=actual_m(OLD,v,"f3",m,tau)
            for f in FIELDS:
                compare_record(b["fields"][f],sizes[f]);check(True,"f3 actual cloud bound")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            a,b=OLD.s57_qualified_battery(v),NEW.s57_qualified_battery(v)
        check(a==erase_metadata(b),"native full parity")
        for f in FIELDS:
            compare_record(b["fields"][f],actual_m(OLD,v,"native")[f]);check(True,"native actual cloud bound")
    for bad in [np.ones(100), np.r_[np.arange(64),np.nan], np.arange(4)]:
        for backend in ("native","f3"):
            r=NEW.s57_qualified_battery(bad,backend=backend)
            check(r["status"]=="REFUSED_PREFLIGHT","preflight refusal")
            for f in FIELDS:
                d=r["fields"][f]["embedding_dimension_check"]
                check(d["status"]=="NOT_ASSESSED_VALUE_UNAVAILABLE" and d["ambient_dimension"] is None and d["numerical_bound_conflict"] is None,"refusal neither below nor above")

    # Use the user's actual entry points, not internal helpers. Work in a
    # directory containing only the candidate plus the explicitly generated inputs.
    with tempfile.TemporaryDirectory() as tmp:
        t=Path(tmp);standalone=t/CANDIDATE.name;standalone.write_bytes(CANDIDATE.read_bytes())
        check(list(t.iterdir())==[standalone],"autonomous isolated copy")
        v=reconstruct([2,.08,.5,512,"point"])
        csv_path=t/"synthetic.csv"
        with csv_path.open("w") as fh:
            writer=csv.writer(fh);writer.writerow(["signal"]);writer.writerows((float(x),) for x in v)
        args=["--qualified-battery","--input",csv_path,"--column","signal","--backend","f3","--order","ordered_time","--dt",".125","--clock-provenance","fixture exact"]
        q=strict(call(standalone,args));oldq=strict(call(PARENT,args))
        check(erase_metadata(q)==oldq,"qualified-battery cli numeric parity")
        check(q["fields"]["TwoNN"]["embedding_dimension_check"]["numerical_bound_conflict"] and q["fields"]["TwoNN"]["value"]>6,"qualified-battery cli S115 witness")
        n=len(v);axis=list(range(n))
        req=dict(schema="tlog-h8-v1",values=v.tolist(),axis=axis,
            axis_kind="time",axis_unit="s",value_unit="arb",order="ordered",expected_step=1,
            windows=[{"name":name,"start":n-size,"stop":n} for name,size in zip(("micro","meso","macro"),(128,256,512))],
            backend="f3",source="synthetic recovery fixture",cutoff=n,clock_provenance="fixture exact",
            observability={"schema":"tlog-h8-observability-v1","atlas":{"schema":"tlog-h8-response-atlas-v1"}})
        # Direct CLI fixture and report-only exporter.
        p=t/"h8.json";dump(p,req);fig=t/"svg"
        args=["--h8","--input",p]
        bare=call(standalone,args);r=strict(bare);oldr=strict(call(PARENT,args))
        check(erase_metadata(r)==erase_metadata(oldr),"H8 CLI exact old numeric and all remaining output")
        check(bare==call(standalone,["--analyze","--input",p,"--figures-dir",fig]),"H8 SVG no recomputation")
        for w in r["windows"]:
            rep=w["representations"]["raw"]
            for f in FIELDS:
                check(rep["classes"]["C8"]["embedding_dimension_diagnostics"][f]==rep["fields"][f]["embedding_dimension_check"],"C8 window exposes stored diagnostic")
        verify_atlas(r)
        svg=[x for x in fig.glob("*.svg") if x.name.endswith("_champs.svg")]
        check(len(svg)==1,"field SVG page")
        XML=svg[0].read_text()
        ET.fromstring(XML)
        check("#ffe3bd" in XML and "C8: d &gt; m=6" in XML,"amber SVG and explicit conflict")
        for f in fig.glob("*.svg"):
            ET.fromstring(f.read_text());check(True,"all SVG XML parses")
        # Smaller joint witness to reduce runtime.
        n=128;axis=list(range(n));values={"a":rng.normal(size=n).tolist(),"y":v[:n].tolist(),"c":rng.normal(size=n).tolist(),"f":np.exp(-np.arange(n)/15).tolist()}
        joint={"schema":"tlog-h8-multiflux-v1","axis":axis,"axis_kind":"time","axis_unit":"s",
            "axis_provenance":"fixture","group":"g","expected_step":1,"order":"ordered","backend":"f3","cutoff":n,
            "roles":{"axis":"a","target":"y","controls":["c"],"fluxes":["f"]},
            "windows":[{"name":"micro","start":64,"stop":n},{"name":"macro","start":0,"stop":n}],
            "members":[{"name":name,"values":v,"axis":axis,"axis_unit":"s","axis_provenance":"fixture","source":"synthetic","group":"g","value_unit":"arb","available_at_exclusive":list(range(1,n+1))} for name,v in values.items()],
            "profile_pairs":[{"from_role":"a","from_field":"Higuchi","to_role":"y","to_field":"TwoNN"}],
            "observability":req["observability"]}
        jp=t/"joint.json";dump(jp,joint)
        jr=strict(call(standalone,["--h8","--input",jp]));jo=strict(call(PARENT,["--h8","--input",jp]))
        check(erase_metadata(jr)==erase_metadata(jo),"joint CLI exact historical numeric/metadata parity")
        verify_atlas(jr)
        # Verify original source and section inventory.
        manifest=strict(call(standalone,["--verify"]));oldm=strict(call(PARENT,["--verify"]))
        check(all(manifest[k] for k in ("theory_verified","registry_verified","sections_verified")) and manifest["full_source_seal"]["verified"],"source seals")
        check(set(manifest["sections"])==set(oldm["sections"]),"section inventory")
        check(manifest["theory_texts"]==oldm["theory_texts"] and manifest["registry"]==oldm["registry"],"theory and registry hashes")
    # Independent per-battery assertions (not counts of reused cases).
    o={"candidate_sha256":sha(CANDIDATE.read_bytes()),"parent_sha256":PARENT_SHA,"changed_functions":changed,"added_functions":added,
       "checks_by_category":dict(CHECKS),"explicit_assertions":sum(CHECKS.values()),"S115_unique_full_output_parity":len(rows),
       "S115_fields_exact_replayed":29*len(rows),"S115_actual_bound_checks":2*len(rows),"S115_conflicts":dict(counts),"witness":witness,
       "S115_diagnostics":rows,"scientific_certification":False}
    dump(opts.output,o)
    print(json.dumps({k:v for k,v in o.items() if k!="S115_diagnostics"},indent=2))

if __name__=="__main__":main()
