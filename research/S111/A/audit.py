"""Independent output audit: no generator or core import, reserved data are fixed."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import hashlib, gzip, json, math
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr,beta
P=json.loads(Path("protocol.json").read_text())
check_count=0
def ck(c):
    global check_count
    check_count+=1
    if not c:raise AssertionError(check_count)
def eq(a,b):ck(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12))
def load(p):return json.loads(gzip.decompress(Path(p+".json.gz").read_bytes()))
def pear(a,b):
    a=np.asarray(a);b=np.asarray(b);a=a-a.mean();b=b-b.mean()
    return float((a@b)/np.sqrt((a@a)*(b@b)))
rows={k:load(k) for k in P["groups"]}
r=json.loads(Path("results.json").read_text())
a=load("signed_atlas")
names=None
atlas_expected={}
opposition_expected=Counter()
for split,data in rows.items():
    ck(len(data)==P["groups"][split])
    ck(Counter(x['params']['family'] for x in data)=={f:P['groups'][split]//4 for f in P['families']})
    for i,w in enumerate(data):
        ck(w["i"]==i and w["split"]==split);ck(w["params"]["family"]==P["families"][i%4])
        ck(w["observations"]["P"]==w["observations"]["I"])
        for s in P["stages"]:
            ck(w["snapshots"][str(s)]["N"]==w["snapshots"][str(s)]["I"])
            if s==0:ck(w["snapshots"][str(s)]["P"]==w["snapshots"][str(s)]["I"])
        ck(w["arms"]["P"]["measurements"].keys()==w["arms"]["I"]["measurements"].keys())
        cache=set();requests=0
        for arm in ['N','P','I']:
            R=w["arms"][arm];x=np.asarray(w["observations"][arm],float)
            for st in P["stages"]:
                for n in P["scales"]:
                    z=x[:,192+st-n:192+st];v=np.asarray(w["snapshots"][str(st)][arm])[:,:n//2]
                    for role,vec in zip("XYUV",(*z,*v)):
                        key=f"{st}:{n}:{role}";meas=R["measurements"][key];s=meas["simple"]
                        eq(s["mean"],float(np.mean(vec)));eq(s["log_std"],float(np.log(np.std(vec))));eq(s["range"],float(np.max(vec)-np.min(vec)))
                        if role in "XY":
                            requests+=1;cache.add(vec.tobytes())
                            ck(meas["ordered"]);ck(len(meas["fields"])==29)
                            if names is None:names=set(meas["fields"])
                            ck(names==set(meas["fields"]))
                            for name,field in meas["fields"].items():
                                val=field["value"];ck(val is None or isinstance(val,str) or math.isfinite(val))
                                ck(set(field)=={'value','status','unit','class','temporal_qualification','model_use'} and field["model_use"])
                            eq(s["lag1"],pear(vec[:-1],vec[1:]));eq(s["lag2"],pear(vec[:-2],vec[2:]))
                            if arm=="P":ck(meas==w["arms"]["I"]["measurements"][key])
                        else:ck(meas["fields"]=={} and not meas["ordered"] and meas["C8"]=="UNORDERED_NO_TEMPORAL_QUALIFICATION");ck("lag1" not in s)
                        if split=="HELD" and st and role in "XY":
                            bef=R["measurements"][f"0:{n}:{role}"]["fields"]
                            pref=f"{w['params']['family']}:{arm}:{st}:{n}:{role}"
                            for name in names:
                                aa=bef[name]["value"];bb=meas["fields"][name]["value"]
                                if isinstance(aa,str) and isinstance(bb,str):
                                    t=aa+">"+bb;kind="category_transitions"
                                else:
                                    t="missing" if not isinstance(aa,(float,int)) or not isinstance(bb,(float,int)) else "+" if bb>aa else "-" if bb<aa else "0";kind="signs"
                                atlas_expected.setdefault(kind,{}).setdefault(pref+":"+name,Counter())[t]+=1
                            signs={}
                            for name in names:
                                pre=bef[name]["value"];post=meas["fields"][name]["value"]
                                if isinstance(pre,(float,int)) and isinstance(post,(float,int)) and pre!=post:
                                    signs[name]="+" if post>pre else "-"
                            for k,sgn in signs.items():
                                if sgn!="+":continue
                                for l,t in signs.items():
                                    if t=="-" and meas["fields"][k]["class"]!=meas["fields"][l]["class"]:
                                        opposition_expected[pref+":"+k+":up>"+l+":down"]+=1
                    for pair,arr in (("XY",z),("UV",v)):
                        stats=R["pairs"][f"{st}:{n}:{pair}"];u,q=arr
                        rho=pear(u,q);sr=float(spearmanr(u,q).statistic)
                        eq(stats["pearson"],rho);eq(stats["abs_pearson"],abs(rho));eq(stats["spearman"],sr);eq(stats["abs_spearman"],abs(sr))
                        q1=pear((u-u.mean())**2,q);q2=pear((q-q.mean())**2,u)
                        eq(stats["quad_xy"],q1);eq(stats["quad_yx"],q2);eq(stats["abs_quad_xy"],abs(q1));eq(stats["abs_quad_yx"],abs(q2))
                        eq(stats["abs_centered_spearman"],float(spearmanr(abs(u-np.median(u)),abs(q-np.median(q))).statistic))
        ck(requests==w["requested"]);ck(len(cache)==w["unique"])
for k,d in atlas_expected.items():ck(a[k]==d)
ck(a["opposite_orientations"]==opposition_expected)
ck(r["total_requests"]==sum(w["requested"] for d in rows.values() for w in d))
ck(r["unique"]==sum(w["unique"] for d in rows.values() for w in d))
def feature(w,arm):
    x=np.asarray(w["snapshots"]["192"][arm]);y=np.asarray(w["snapshots"]["0"][arm])
    return abs(pear(*x))-abs(pear(*y))
train=np.array([[feature(w,k) for k in ("I","P")] for w in rows["DEV"] if w["i"]%4<2]);held=np.array([[feature(w,k) for k in ("I","P")] for w in rows["HELD"]]);cut=float(np.median(train,axis=0).mean())
m=r["prospective"];eq(cut,m["threshold"]);ck(np.allclose(held,m["held_values"],atol=1e-12));hard=held>cut
ck(np.array_equal(hard,m["hard"]));labs=np.tile((0,1),(len(held),1))
for j,f in enumerate(P["families"]):
    ix=np.arange(j,len(held),4);q=m["families"][f];ck(q["correct"]==np.sum((hard==labs)[ix]));ck(q["ranks"]==np.sum(held[ix,1]>held[ix,0]));eq(q["accuracy"],float((hard==labs)[ix].mean()))
for name,s in r["models"].items():
    pr=np.asarray(s["probs"]).reshape(-1,2);loss=(pr-labs)**2
    eq(s["brier"],float(loss.mean()));ck(np.allclose(s["group_loss"],loss.mean(axis=1)))
    if name.startswith("TIME:"):ck(np.array_equal(pr[:,0],pr[:,1]));ck(s["brier"]>=.25-1e-15)
    ck(np.all(np.isfinite(pr)) and np.all((pr>=0)&(pr<=1)))
for t in r["comparisons"]:
    one=r["models"][t["lhs"]+":"+t["model"]];two=r["models"][t["rhs"]+":"+t["model"]]
    eq(t["gain"],two["brier"]-one["brier"]);eq(t["relative"],t["gain"]/two["brier"])
    ck(t["pass_gate"]==(t["ci"][0]>0 and t["relative"]>=.05))
for name,c in r["c7"].items():
    ck(c["threshold"]==max(c["calibration_max"]));ck(len(c["records"])==len(held))
    for w in c["records"]:
        for arm,s in w.items():
            p=(1+sum(x>=s["score"] for x in c["calibration_max"]))/(len(c["calibration_max"])+1)
            eq(s["p"],p);ck(all(abs(v)>c["threshold"] for v in s["crossings"].values()))
    ck(c["group_false_positive"]==sum(min(w["N"]["p"],w["I"]["p"])<=.05 for w in c["records"]))
    ck(c["group_true_positive"]==sum(w["P"]["p"]<=.05 for w in c["records"]))
out={"status":"PASS","assertions":check_count,"fields":len(names),"scope":"Independent stored arrays/typed outputs/statistic recomputation; no independent physical evidence or alternate core implementation"}
Path("audit.json").write_text(json.dumps(out,sort_keys=True,indent=2)+"\n");print(out)
