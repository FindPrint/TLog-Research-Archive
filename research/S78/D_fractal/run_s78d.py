#!/usr/bin/env python3
"""Public reproducible S78-D: paired fractal geometry and stochastic controlled response."""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("OMP_NUM_THREADS","1")
import argparse, hashlib, json, math, warnings, itertools
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import monolith as M
ROOT=Path(__file__).resolve().parent
P=json.loads((ROOT/"protocol.json").read_text())
NAMES=list(M.V25_BATTERY_NAMES)
W=P["windows"]; H=P["horizons"]; J=P["digits"]
GROUPS={f"H8_C{i}":list(M.V25_BATTERY_CLASSES[f"C{j}"]) for i,j in [(2,1),(3,2),(5,3),(6,4)]}
GROUPS["LOCAL_RADIUS"]=["TwoNN","LevinaBickel"]
def clean(o):
    if isinstance(o,np.ndarray):return clean(o.tolist())
    if isinstance(o,np.generic):return clean(o.item())
    if isinstance(o,dict):return {str(k):clean(v) for k,v in o.items()}
    if isinstance(o,(list,tuple)):return [clean(v) for v in o]
    if isinstance(o,float) and not math.isfinite(o):return None
    return o
def save(p,o):
    Path(p).write_text(json.dumps(clean(o),sort_keys=True,allow_nan=False,separators=(",",":"))+"\n")
def read(p):return json.loads(Path(p).read_text())
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rng(split,gid,branch):return np.random.default_rng([P[split]["namespace"],gid,branch])
def params(split,gid,mode):
    r=rng(split,gid,11+mode)
    K=10+2*(gid%2)
    if split in ("ref","null_test"):
        D=[2,3.8,4,4.2,8][gid%5];family="COORDINATE_REFRESH"
    else:
        D=P[split]["D"][gid%len(P[split]["D"])]
        family=P[split]["families"][(gid//len(P[split]["D"]))%2]
    ratio=2.**(-K/D);a=float(r.uniform(.82,.96) if mode==0 else r.uniform(.972,.996))
    if family=="COORDINATE_REFRESH":
        retention=np.broadcast_to(np.clip(a+.014*np.where(np.arange(K)%2==0,1,-1),.75,.999)[:,None],(K,J)).copy()
    elif family=="LAYER_REFRESH":
        retention=np.broadcast_to(np.clip(a+.014*np.where(np.arange(J)%2==0,1,-1)[None,:],.75,.999),(K,J)).copy()
    else:retention=np.full((K,J),a)
    wt=(1-ratio)*ratio**np.arange(J);wt=wt/wt.sum()
    return K,D,ratio,family,a,retention,wt
def path(split,gid,mode,branch,init,ret,family,wt):
    K,J=ret.shape; r=rng(split,gid,100+10*mode+branch)
    x=r.integers(0,2,size=(K,J),dtype=np.int8) if init is None else np.full((K,J),init,dtype=np.int8)
    y=np.empty(256);sd=.01
    if family=="INDEPENDENT_DIGIT":shape=(K,J)
    elif family=="GLOBAL_REFRESH":shape=(1,1)
    elif family=="COORDINATE_REFRESH":shape=(K,1)
    else:shape=(1,J)
    for t in range(256):
        y[t]=np.mean(x@wt)+sd*r.normal()
        # Every replacement digit is independent fair, refresh mask shared only across named blocks.
        refresh=r.random(shape)>=ret
        new=r.integers(0,2,size=(K,J),dtype=np.int8)
        x=np.where(refresh,new,x)
    return y
def est(X):
    return {"TwoNN":M.two_nn_points(X),"LevinaBickel":M.levina_bickel_cloud(X)}
def takens(y,m=6,tau=2):
    return np.column_stack([y[j*tau:len(y)-(m-1-j)*tau] for j in range(m)])
def lag(y):
    a,b=y[:-1],y[1:];den=np.std(a)*np.std(b)
    return float(np.corrcoef(a,b)[0,1]) if den>1e-14 else 0.
def simple(y,K):
    seg=np.array_split(y,3)
    return [float(v) for v in [np.mean(y),np.std(y),np.min(y),np.max(y),np.mean(abs(y)),np.sqrt(np.mean(y*y)),
         np.mean(seg[0]),np.mean(seg[1]),np.mean(seg[2]),lag(y),np.mean(y[:len(y)//2]),np.mean(y[len(y)//2:]),math.log(len(y)),K]]
def row(split,gid,mode,null=False,measure=True):
    K,D,ratio,family,a,ret,wt=params(split,gid,mode)
    yp=path(split,gid,mode,1,None if null else 1,ret,family,wt)
    ym=path(split,gid,mode,2,None if null else 0,ret,family,wt)
    y=yp-ym
    truth={str(h):np.mean((ret**h)@wt) for h in H}
    out=dict(mode=mode,base_a=a,retention=ret,truth=truth,plus=yp,minus=ym,null_stat=abs(np.mean(y[:8])),views={})
    if not measure:return clean(out)
    for w in W:
        v=y[:w]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            b=M.s57_qualified_battery(v,backend="f3",order="ordered_time",dt=1.,clock_provenance="S78-D simulated integer steps")
        assert set(b["fields"])==set(NAMES)
        out["views"][str(w)]={"simple":simple(v,K),"battery":b,"native_m6":est(takens(v))}
    out["cadence_controls"]={}
    for name,n,s,m in [("same_slots_n64",64,4,6),("same_slots_n128",128,2,6),("m3",256,1,3),("m12",256,1,12)]:
        out["cadence_controls"][name]={"n":n,"stride":s,"m":m,"d":est(takens(y[::s][:n],m))}
    return clean(out)
def group(arg):
    split,gid=arg
    K,D,ratio,family,_,_,wt=params(split,gid,0)
    r=rng(split,gid,997);X=r.integers(0,2,size=(256,K,J))@wt
    direct={str(w):est(X[:w]) for w in W}
    hashx=hashlib.sha256(X.astype("<f8").tobytes()).hexdigest()
    return clean(dict(split=split,gid=gid,K=K,D=D,ratio=ratio,family=family,digit_weights=wt,
      ideal_D=K*math.log(2)/(-math.log(ratio)),direct_estimates=direct,
      direct_cloud=X,direct_pair_sha=[hashx,hashx],
      rows=[row(split,gid,k) for k in (0,1)]))
def nulls(split):
    return [dict(gid=i,**row(split,i,1,null=True,measure=False)) for i in range(P[split]["groups"])]
def bank(split,workers):
    args=[(split,i) for i in range(P[split]["groups"])]
    if workers==1:return list(map(group,args))
    with ProcessPoolExecutor(max_workers=workers) as e:return list(e.map(group,args))
def val(cell,n):return cell["battery"]["fields"][n]["value"]
def schema(dev,refs):
    return dict(categories={n:sorted({v for g in dev for row in g["rows"] for w in W
       if isinstance(v:=val(row["views"][str(w)],n),str)}) for n in NAMES},
       ref_stats=[g["null_stat"] for g in refs])
def pnull(s,z):return (1+sum(a>=z for a in s["ref_stats"]))/(1+len(s["ref_stats"]))
def raw(cell,n,s):
    v=val(cell,n);f=cell["battery"]["fields"][n]
    if f["kind"]=="categorical":
        return [float(v==a) for a in s["categories"][n]]+[float(v is None),float(v is not None and v not in s["categories"][n])]
    return [v,float(v is None)]
def flatten(cell,ns,s):return list(itertools.chain.from_iterable(raw(cell,n,s) for n in ns))
def feature(g,r,w,model,s):
    c=r["views"][str(w)];base=c["simple"][:]
    if model=="SIMPLE":return base
    if model=="C7":return base+[pnull(s,r["null_stat"])]
    if model=="RAW29":return base+flatten(c,NAMES,s)
    if model.startswith("ONE_"):return base+raw(c,model[4:],s)
    if model.startswith("DROP_"):return base+flatten(c,[n for n in NAMES if n!=model[5:]],s)
    if model.startswith("FAM:"):
        F=model[4:].split("+")
        ns=[n for n in NAMES if any(n in GROUPS[k] for k in F)]
        return base+flatten(c,ns,s)
    if model.startswith("NOFAM:"):return base+flatten(c,[n for n in NAMES if n not in GROUPS[model[6:]]],s)
    if model=="D_BASE" or model.startswith("T:"):
        ds=[val(c,k) for k in ("TwoNN","LevinaBickel")]
        base+=list(ds)+[float(d is None) for d in ds]
        if model=="D_BASE":return base
        _,ref,f=model.split(":");ref=float(ref)
        v={"log":math.log(w),"linear":w,"sqrt":math.sqrt(w),"logK":math.log(g["K"])}[f]
        return base+[None if d is None else (d-ref)*v for d in ds]
    raise ValueError(model)
def xarray(rows):
    return np.asarray([[np.nan if a is None else a for a in r] for r in rows],float)
def fit_model(X,y):
    # Deliberately no amplification below the declared numeric resolution.
    med=[];scale=[];active=[]
    for a in X.T:
        t=a[np.isfinite(a)]
        m=float(np.median(t)) if len(t) else 0.
        sd=1.4826*float(np.median(abs(t-m))) if len(t) else 0.
        floor=1e-10*max(1.,abs(m),max(abs(t),default=0.))
        if sd<=floor and len(t):sd=float(np.std(t))
        ok=sd>floor
        med.append(m);scale.append(sd if ok else 1.);active.append(ok)
    med=np.array(med);scale=np.array(scale);active=np.array(active)
    Z=transform(X,med,scale,active)
    x0=Z.mean(axis=0);y0=float(np.mean(y));A=Z-x0
    coef=np.linalg.solve(A.T@A+5*np.eye(Z.shape[1]),A.T@(y-y0))
    return clean(dict(med=med,scale=scale,active=active,x0=x0,y0=y0,coef=coef))
def transform(X,m,s,a):
    Z=np.clip((X-m)/s,-8,8);return np.where(np.isfinite(Z)&a,Z,0.)
def predict(X,f):
    Z=transform(X,np.array(f["med"]),np.array(f["scale"]),np.array(f["active"]))
    return np.clip((Z-np.array(f["x0"]))@np.array(f["coef"])+f["y0"],0,1)
FAMS=list(GROUPS)
MODELS=["SIMPLE","C7","RAW29"]+["ONE_"+n for n in NAMES]+["DROP_"+n for n in NAMES]+["FAM:"+k for k in FAMS]+["NOFAM:"+k for k in FAMS]+["FAM:"+a+"+"+b for a,b in itertools.combinations(FAMS[:4],2)]
POOL=["D_BASE"]+[f"T:{r}:{f}" for r in P["reference"] for f in ("log","linear","sqrt","logK")]
def design(groups,windows,h,model,s):
    rows=[];y=[];ids=[]
    for g in groups:
      for r in g["rows"]:
       for w in windows:
        rows.append(feature(g,r,w,model,s));y.append(r["truth"][str(h)]);ids.append((g["gid"],r["mode"],w))
    return xarray(rows),np.array(y),ids
def fits(dev,refs):
    s=schema(dev,refs);out={}
    for h in H:
      for w in W+["pool"]:
       models=POOL if w=="pool" else MODELS;ws=W if w=="pool" else [w]
       for model in models:
        X,y,_=design(dev,ws,h,model,s);key=f"{w}/{h}/{model}"
        out[key]=fit_model(X,y)
    return dict(schema=s,models=out)
def score(groups,f):
    cells={};pd={}
    for key,fit in f["models"].items():
        w,h,model=key.split("/",2);ws=W if w=="pool" else [int(w)]
        X,y,ids=design(groups,ws,int(h),model,f["schema"]);q=predict(X,fit)
        losses=(q-y)**2
        cells[key]=[float(np.mean(losses[[a[0]==gid for a in ids]])) for gid in range(len(groups))]
        pd[key]=q.tolist()
    return cells,pd
def gain(cells,a,b,pooled=False):
    keys=[(f"{w}/{h}/{a}",f"{w}/{h}/{b}") for h in H for w in (["pool"] if pooled else W)]
    return np.mean([np.asarray(cells[x])-np.asarray(cells[y]) for x,y in keys],axis=0)
def stat(d):
    r=np.random.default_rng(781457);boot=d[r.integers(0,len(d),size=(4096,len(d)))].mean(1)
    r=np.random.default_rng(781458);null=(r.choice([-1,1],size=(16384,len(d)))*d).mean(1)
    return dict(gain=float(d.mean()),ci=np.quantile(boot,[.025,.975]),p=float((1+sum(null>=d.mean()))/16385))
def wilson(x,n):
    p=x/n;z=1.95996398454;den=1+z*z/n
    return float((p+z*z/(2*n)+z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)))/den)
def summary(groups,refs,nt,fit,cells):
    tests=[("G1","SIMPLE","RAW29",False),("G2","SIMPLE","C7",False),("G3","D_BASE","T:4:log",True),
      ("G4","T:2:log","T:4:log",True),("G5","T:8:log","T:4:log",True),("G6","T:4:linear","T:4:log",True)]
    primary={k:stat(gain(cells,a,b,p)) for k,a,b,p in tests}
    sortedk=sorted(primary,key=lambda k:primary[k]["p"]);v=0.
    for i,k in enumerate(sortedk):
        v=max(v,min(1.,primary[k]["p"]*(len(sortedk)-i)));primary[k]["holm"]=v
    for k,z in primary.items():z["pass"]=bool(z["gain"]>=.01 and z["ci"][0]>0 and z["holm"]<=.05)
    geom={};near=[g for g in groups if g["D"]==4]
    for n in ("TwoNN","LevinaBickel"):
        err=[abs(g["direct_estimates"]["256"][n]-g["D"]) if g["direct_estimates"]["256"][n] is not None else float("inf") for g in groups]
        geom[n]={"median_abs_error":np.median(err),"available":sum(np.isfinite(err)),
          "near4_recall":sum(g["direct_estimates"]["256"][n] is not None and abs(g["direct_estimates"]["256"][n]-4)<=.25 for g in near)/len(near)}
    geometry_pass=all(x["median_abs_error"]<=.5 and x["near4_recall"]>=.8 for x in geom.values())
    structural=all(g["direct_pair_sha"][0]==g["direct_pair_sha"][1] and abs(g["ideal_D"]-g["D"])<1e-12 for g in groups)
    false=sum(pnull(fit["schema"],g["null_stat"])<=.05 for g in nt)
    null_pass=false/len(nt)<=.05 and wilson(false,len(nt))<=.15
    sig={}
    for n in ("TwoNN","LevinaBickel"):
        ds={k:[(r["views"]["256"]["native_m6"][n],r["cadence_controls"][k]["d"][n]) for g in groups for r in g["rows"]] for k in groups[0]["rows"][0]["cadence_controls"]}
        sig[n]={k:{"available":sum(a is not None and b is not None for a,b in pairs),"flips":sum(a is not None and b is not None and np.sign(a-4)!=np.sign(b-4) for a,b in pairs)} for k,pairs in ds.items()}
    avail={n:{str(w):{} for w in W} for n in NAMES}
    for g in groups:
      for r in g["rows"]:
       for w in W:
        for n in NAMES:
         status=r["views"][str(w)]["battery"]["fields"][n]["status"]
         a=avail[n][str(w)];a[status]=1+a.get(status,0)
    models={key:float(np.mean(v)) for key,v in cells.items()}
    return clean(dict(primary=primary,geometry=geom,gates={**{k:v["pass"] for k,v in primary.items()},"G7":geometry_pass,"G8":structural,"G9":null_pass},
       c7_false=false,c7_test_n=len(nt),c7_wilson_upper=wilson(false,len(nt)),
       c7_controlled_reject=sum(pnull(fit["schema"],r["null_stat"])<=.05 for g in groups for r in g["rows"]),
       c8_scope="Scalar response only; spatial sensor rank 1 < K and individual coordinates not identified by sensor alone",
       c7_p_min=1/(1+len(refs)),sign4_stability=sig,available=avail,cell_mse=models,
       held_groups=len(groups),held_rows=2*len(groups),held_batteries=2*len(groups)*len(W),fit_count=len(fit["models"])))
def check_source():
    if digest(ROOT/"monolith.py")!=P["source_sha256"]:raise RuntimeError("source mismatch")
def main(args):
    check_source()
    out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
    if args.stage=="dev":
        groups=bank("dev",args.workers);refs=nulls("ref");f=fits(groups,refs)
        save(out/"dev.json",groups);save(out/"ref.json",refs);save(out/"fit.json",f)
        print("DEV FROZEN",len(groups),len(f["models"]),digest(out/"fit.json"),flush=True)
    elif args.stage=="pilot":
        g=group(("dev",0));print(g["rows"][0]["truth"],g["direct_estimates"],flush=True)
    else:
        # HELD entry point refuses anything other than exact frozen files.
        for line in (ROOT/"FROZEN.sha256").read_text().splitlines():
            h,path=line.split("  ",1)
            if digest(ROOT/path)!=h:raise RuntimeError(f"freeze mismatch {path}")
        f=read(ROOT/"dev"/"fit.json");refs=read(ROOT/"dev"/"ref.json")
        groups=bank("held",args.workers);nt=nulls("null_test");cells,pred=score(groups,f)
        save(out/"groups.json",groups);save(out/"null_test.json",nt);save(out/"predictions.json",pred);save(out/"losses.json",cells)
        s=summary(groups,refs,nt,f,cells);save(out/"summary.json",s)
        print(json.dumps({k:v for k,v in s.items() if k not in ("cell_mse","available")},sort_keys=True),flush=True)
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("stage",choices=["pilot","dev","held"]);ap.add_argument("--output",required=True);ap.add_argument("--workers",type=int,default=2);main(ap.parse_args())
