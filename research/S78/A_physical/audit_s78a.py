#!/usr/bin/env python3
"""Independent score/portfolio audit. No fitted model or monolith execution."""
import json, hashlib, itertools, collections, pathlib, argparse
import numpy as np
from scipy.special import expit
B=pathlib.Path(__file__).resolve().parent
def load(n):return json.loads((B/n).read_text())
def main():
    q=argparse.ArgumentParser();q.add_argument("--raw",action="store_true");a=q.parse_args()
    P=load("protocol.json"); DEV=load("DEV.json");HELD=load("HELD.json");fit=load("FIT.json");pr=load("predictions.json");metrics=load("results.json")
    n=0
    def check(v):
        nonlocal n
        assert v, n
        n+=1
    check(set(r["config"] for r in DEV)==set(P["dev"]));check(set(r["config"] for r in HELD)==set(P["held"]))
    check(set(P["dev"]).isdisjoint(P["held"]));check(len(DEV)==144);check(len(HELD)==72)
    for r in DEV+HELD:
        check(r["status"]=="OK");check(r["row_count"]==16384);check(r["time_max_grid_error_s"]<=8e-9)
        check(128<=r["peak_index"]<=511);check(r["peak_force_N"]>20);check(r["absolute_impulse_Ns"]>0)
        for w,d in r["windows"].items():
            check(d["battery"]["n_raw"]==int(w)//16);check(len(d["battery"]["fields"])==29)
            check(d["battery"]["classes_aggregated"] is False);check(d["battery"]["physical_qualification"]=="NOT_ESTABLISHED")
    # independently reconstruct row membership and matched budgets from row indices
    d={(r["config"],r["e"],r["s"],r["r"]):r for r in HELD}
    cnt=collections.defaultdict(collections.Counter)
    events=collections.Counter()
    pairs=[]
    keys=set()
    for o in pr["row_index"]:
        cfg=o["config"]; k=o["design"];e,s,r1,r2,ee,ss=o["index"];check(r1!=r2 and e!=ee and s!=ss)
        check(o["label"]==int("-" in cfg))
        key=(cfg,k,tuple(o["index"]));check(key not in keys);keys.add(key)
        b=(ee if k in ["EXC","JOINT"] else e,ss if k in ["SENS","JOINT"] else s,r2)
        aa=d[(cfg,e,s,r1)];bb=d[(cfg,*b)];check(aa["member"]!=bb["member"])
        check((aa["e"],aa["r"])!=(bb["e"],bb["r"]))
        for t in [aa,bb]:cnt[cfg,k][t["member"]]+=1
        events[cfg,k]+=1;pairs.append((aa,bb))
    check(len(keys)==2*4*432)
    for cfg in P["held"]:
        for k in P["designs"]:
            check(cnt[cfg,k]==cnt[cfg,"REP"]);check(events[cfg,k]==432)
        for e,r in itertools.product(range(1,5),range(1,4)):
            rr=[d[cfg,e,s,r] for s in range(1,4)]
            check(len({(a["time_sha256"],a["force_sha256"]) for a in rr})==1)
    def get(rec,w,name):
        rr=rec["windows"][str(w)]
        if name.startswith("input_"):return float(rec["e"]==int(name.split("_")[1]))
        if name.startswith("response_"):return float(rec["s"]==int(name.split("_")[1]))
        if not name.startswith("TLog:"):return rr["physical"][name]
        fieldname=name.split(":")[1];f=rr["battery"]["fields"][fieldname]
        v=f["value"]
        if fieldname=="SpectralRegime":return float(v==name.split(":")[2]) if v is not None else None
        if f["status"] not in ("AVAILABLE_POINT","AVAILABLE_ZERO"):return None
        if fieldname=="MaxLyapunov" and f["support_qualification"]!="AVAILABLE_LOCAL_DESCRIPTIVE":return None
        if fieldname=="LevinaBickel" and f["known_support"]["qualification"]["status"]!="AVAILABLE_DESCRIPTIVE":return None
        return v
    total_predictions=0
    ym=np.array([o["label"] for o in pr["row_index"]]);cs=np.array([o["config"] for o in pr["row_index"]]);ds=np.array([o["design"] for o in pr["row_index"]])
    for w,ff in fit.items():
        for rep,m in ff.items():
            cols=[]
            for name in m["names"]:
                side,feature=name.split(":",1);i=0 if side=="a" else 1
                v=np.array([get(p[i],w,feature) for p in pairs],dtype=float);cols.append(v)
            X=np.column_stack(cols); X=np.column_stack([X,~np.isfinite(X)])
            Z=[]
            for i in m["transform"]["indices"]:
                lo,hi,med,center,scale=m["transform"]["prep"][str(i)]
                z=np.array([min(hi,max(lo,v)) if np.isfinite(v) else med for v in X[:,i]])
                Z.append((z-center)/scale)
            # independent vector sum avoids using implementation's matrix multiplication; allow machine rounding only.
            pp=expit(np.sum(np.column_stack(Z)*np.array(m["coef"]),axis=1)+m["intercept"])
            orig=np.array(pr["probabilities"][w][rep]);check(np.max(abs(pp-orig))<1e-12);total_predictions+=len(pp);n+=len(pp)
            for g in ["ALL_CONFIGS",*P["held"]]:
                for k in P["designs"]:
                    each=[]
                    for cfg in P["held"] if g=="ALL_CONFIGS" else [g]:
                        zz=(cs==cfg)&(ds==k)
                        each.append([np.mean((orig[zz]-ym[zz])**2),np.mean(abs(orig[zz]-ym[zz])),np.mean((orig[zz]>=.5)==ym[zz])])
                    target=np.mean(each,axis=0);record=metrics[w][rep][g][k]
                    check(np.max(np.abs(target-[record["brier"],record["mae"],record["accuracy"]]))<1e-12)
    if a.raw:
        from read_archive import files
        raw_hash={r["member"]:r["file_sha256"] for r in DEV+HELD}
        for line in (B/"SOURCE_ARCHIVES.sha256").read_text().splitlines():
            h,p=line.split(maxsplit=1);check(hashlib.sha256((B/p).read_bytes()).hexdigest()==h)
            for member,b in files(B/p):check(raw_hash[member]==hashlib.sha256(b).hexdigest())
    print(json.dumps({"checks":n,"configurations_held":2,"predictions_reconstructed":total_predictions,"archive_hash_and_member_check":a.raw,"passed":True}))
if __name__=="__main__":main()
