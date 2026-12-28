#!/usr/bin/env python3
"""Extract only descriptive observations/DEV fit transform from siblings. Never reads HELD."""
import argparse, hashlib,json,sys,importlib.util
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
S=P.parent
def get(path):
    p=S/path
    return json.loads(p.read_text()),hashlib.sha256(p.read_bytes()).hexdigest()
def dump(path,obj):path.write_text(json.dumps(obj,allow_nan=False,sort_keys=True,indent=2)+"\n")
def clean(a):
    return [float(x) if np.isfinite(x) else None for x in a]
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,default=P/"inputs");a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    manifest={}
    def load(path):
        x,h=get(path);manifest[path]=h;return x
    A=load("A/dev/groups.json")
    groupA=[]
    for g in A:
        views=[]
        for v in g["views"]:
            if v["n"] in [419,420,421,422,768]:
                views.append(dict(n=v["n"],hist=v["original"]["hist_actual"],rev=v["orders"]["reverse"]["hist_actual"],perm=v["orders"]["permute"]["hist_actual"],canon=v["original"]["canon_std_pool"],canon_rev=v["orders"]["reverse"]["canon_std_pool"],canon_perm=v["orders"]["permute"]["canon_std_pool"]))
        groupA.append(dict(seed=g["seed"],views=views))
    dump(a.out/"A_boundary.json",groupA)
    B=load("B/dev/groups.json"); pb=load("B/protocol.json")
    b=B[0];t=np.asarray(pb["support_t_log_L_over_L0"])
    dump(a.out/"B_scale.json",{"order":"scale","source":f"S80-B DEV seed {b['seed']} • {b['family']}","units":"dimensionless","interpretation":"DESCRIPTIVE_ONLY","quantity":"d_log_Q_d_log_L","L":np.exp(t).tolist(),"local":b["support_dq"],"reference":b["support_dr"],"log_Q_over_R":(np.array(b["support_log_q"])-b["support_log_r"]).tolist()})
    C=load("C/DEV.json");f=load("C/fit.json");pc=load("C/protocol.json")
    cp=S/"C/run_s80c.py";manifest["C/run_s80c.py"]=hashlib.sha256(cp.read_bytes()).hexdigest()
    spec=importlib.util.spec_from_file_location("run_s80c_visual",cp);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    # First DEV group, first case, fixed before visualization; future and targets unused.
    g=C[0];case=g["cases"][0];rows=[];statuses=[];res=[];rs=[]
    for w in pc["windows"]:
        v=case["views"][pc["windows"].index(w)]
        qua=np.asarray([[[m.value(k,v[ch][k],True) for k in f["keys"]] for ch in ["a","b"]]])
        M={"qua":qua,"ctx":np.asarray([g["ctx"]])}
        d,r=m.contrast_eval(M,f["meta"][str(w)]["cond"])
        rows.append(clean(d[0]));res.append(clean(r[0]));statuses.append(["AVAILABLE" if np.isfinite(z) else "UNAVAILABLE" for z in d[0]]);rs.append(["AVAILABLE" if np.isfinite(z) else "UNAVAILABLE" for z in r[0]])
    for title,data,st in [("signed",rows,statuses),("conditional",res,rs)]:
        dump(a.out/f"C_{title}.json",{"order":"fields","source":f"S80-C DEV seed {g['seed']}, first case • {title}","units":"dimensionless","interpretation":"DESCRIPTIVE_ONLY","quantity":"signed_standardized_descriptive","rows":[f"w={w} slots" for w in pc["windows"]],"columns":f["keys"],"values":data,"status":st,"C8_status":{"provided":g["c8"],"scope":"S80-C existing probe qualification; not physical class"},"C7_status":{"provided":None,"scope":"not displayed; no null rank calculated by F"}})
    D=load("D/dev/groups.json");pd=load("D/PROTOCOL_D.json")
    ds=[]
    for fam in pd["split"]["DEV"]["families"]:
        for dim in pd["dimensions"]:
            g=next(x for x in D if x["family"]==fam and x["D"]==dim)
            ds.append({k:g[k] for k in ("D","family","group_id","initial_log_assay")} | {"scales":[{k:s[k] for k in ("b","assay_log_g","measured_tension")} | {"fluctuation":{"mean":s["fluctuation"]["mean"],"se":s["fluctuation"]["se"],"sample_n":s["fluctuation"]["sample_n"]}} for s in g["scales"]]})
    dump(a.out/"D_flow.json",ds)
    dump(a.out/"sources.json",manifest)
if __name__=="__main__":main()
