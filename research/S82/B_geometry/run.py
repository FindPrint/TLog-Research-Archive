#!/usr/bin/env python3
"""S82-B preregistered synthetic independent acquisition calibration."""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("OMP_NUM_THREADS","1")
import argparse, collections, gzip, hashlib, importlib.util, io, json, math, pathlib, sys, warnings
import numpy as np
warnings.filterwarnings("ignore", category=RuntimeWarning)
P=pathlib.Path(__file__).resolve().parent
MONO_SHA="c4e57f77765be01bc916511a8594363372b2fee77524cb815d8f1f5c23a5bdd7"
HORIZONS=("micro","meso","macro")
NS=(96,160,256)
GEONS=(192,384,768)
MECHS=("canonical3","canonical4","canonical5","nonlinear4","disconnected")
DYN=("rotation","tent","iid","shift")
GEOM=("curved","sphere","torus")
DIRECT=("native_TwoNN","native_LevinaBickel","f3_TwoNN","f3_LevinaBickel")
REFS=(2,3,4,5,8)
SEEDS={"dev":821100,"null_dev":821200,"null_cal":821300,"held":821900,"null_held":821990}
BOOT=5000
PERM=9999

def digest(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def load_mono(path):
    assert digest(path)==MONO_SHA, "monolith bytes differ"
    s=importlib.util.spec_from_file_location("tlog_frozen_s82b",path)
    m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
    return m

def clean(x):
    if isinstance(x,dict): return {str(k):clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)): return [clean(v) for v in x]
    if isinstance(x,np.ndarray): return clean(x.tolist())
    if isinstance(x,(np.integer,)): return int(x)
    if isinstance(x,(np.floating,float)): return float(x) if np.isfinite(x) else None
    if isinstance(x,(np.bool_,)): return bool(x)
    return x

def write_json(p,x,compressed=False):
    b=json.dumps(clean(x),sort_keys=True,separators=(",",":"),allow_nan=False).encode()+b"\n"
    if compressed:
        with open(p,"wb") as f:
            with gzip.GzipFile(filename="",mode="wb",fileobj=f,mtime=0,compresslevel=6) as z: z.write(b)
    else: pathlib.Path(p).write_bytes(b)

def read(p):
    if str(p).endswith(".gz"):
        with gzip.open(p,"rt") as f:return json.load(f)
    return json.loads(pathlib.Path(p).read_text())
def rng(seed,i,j): return np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed,i,j])))
def good(v): return isinstance(v,(float,int,np.number)) and np.isfinite(v) and not isinstance(v,bool)
def arr(a): return np.array([float(v) if good(v) else np.nan for v in a],float)
def slope(x,y):
    u=x-np.mean(x);return float(u@(y-np.mean(y))/(u@u))

def make_cloud(d,f,r):
    if f=="curved":
        q=r.uniform(-1,1,(768,d));base=np.column_stack((q,.35*np.mean(q*q,axis=1),.25*np.sin(q).mean(axis=1)))
    elif f=="sphere":
        q=r.normal(size=(768,d+1));base=q/np.linalg.norm(q,axis=1,keepdims=True)
    else:
        q=r.uniform(0,2*np.pi,(768,d));base=np.column_stack((np.sin(q),np.cos(q)))
    R=np.linalg.qr(r.normal(size=(12,12)))[0]
    return np.ascontiguousarray(base@R[:base.shape[1],:])

def make_time(d,f,r):
    n=256;t=np.arange(n);u=r.uniform(.05,.95,(n,d));start=r.uniform(.05,.95,d)
    if f=="rotation":
        freq=r.uniform(.014,.23,d);u=(start[None,:]+t[:,None]*freq[None,:])%1.
    elif f=="tent":
        u[0]=start;rate=r.uniform(1.65,1.92,d)
        for j in range(1,n):u[j]=rate*np.minimum(u[j-1],1-u[j-1])
    elif f=="shift":
        freq=r.uniform(.025,.2,d);u=(start[None,:]+t[:,None]*freq[None,:])%1.
    w=r.uniform(.5,1.5,d);w=w/np.linalg.norm(w)
    x=np.cos(2*np.pi*u)@w + .03*r.normal(size=n)
    if f=="shift": x=x*np.where(t<128,1.,.55+0.007*(t-128)) + .003*t
    return x

def coupling(d,mech,r,split):
    b=np.array([1,1.2,1.4,1.8,2.6,3.4,4.3] if split=="dev" else [1,1.25,1.55,2,2.9,4.1,5.3],float)
    L=np.log(b);u0=r.uniform(.08,.36);lam=None
    if mech.startswith("canonical"):
        ref=int(mech[-1]);lam=ref-d;a=0.
        log_true=np.log(u0)+lam*L
    elif mech=="nonlinear4":
        ref=4;lam=4-d;a=.6
        h=np.expm1(lam*L)/lam if lam!=0 else L
        log_true=np.log(u0)+lam*L-np.log1p(a*u0*h)
    else:
        ref=None; a=None;lam=r.uniform(-2.5,2.5)
        log_true=np.log(u0)+lam*L+.12*np.sin(2.1*L+r.uniform(-np.pi,np.pi))
        log_true-=log_true[0]-np.log(u0)
    log_obs=log_true+r.normal(0,.025,size=len(L))
    target={"global":-slope(L,log_obs)}
    for j,h in enumerate(HORIZONS):target[h]=-slope(L[2*j:2*j+3],log_obs[2*j:2*j+3])
    return {"b":b,"logu_truth":log_true,"logu_observed":log_obs,"u0_truth":u0,"canonical_ref":ref,"lambda":lam,"a":a,"target":target}

def simple(x):
    v=x-np.mean(x);sd=np.std(x);var=sd*sd
    def ac(k): return float(np.mean(v[:-k]*v[k:])/var) if var>0 else None
    q=len(x)//2; a=x[:q];b=x[q:]
    spec=np.abs(np.fft.rfft(v))**2;spec[0]=0
    return {"mean":np.mean(x),"std":sd,"range":np.ptp(x),"delta_end":x[-1]-x[0],
        "return_abs":abs(x[-1]-x[0]),"mean_abs_diff":np.mean(abs(np.diff(x))),
        "lag1":ac(1),"lag4":ac(4),"low_power":np.sum(spec[1:max(2,len(spec)//8)])/np.sum(spec) if np.sum(spec)>0 else None,
        "halves_mean_delta":np.mean(b)-np.mean(a),"halves_var_delta":np.var(b)-np.var(a)}

def field_values(bat):
    small={}
    for k,v in bat["fields"].items():
        val=v["value"]
        small[k]={q:v.get(q) for q in ("status","kind","unit","class","quantity_type","typed_contract","known_support","interpretation")}
        small[k]["value"]=val
    return small

def direct(m,cloud,i,h):
    n=GEONS[h];c=cloud[:n]; seed=98700+i*3+h
    nt=m.two_nn_points_detail(c)
    nl=m.levina_bickel_cloud_detail(c)
    f=m.s80_f3_cloud_detail(c,order="unordered",max_points=n,seed=seed,k=10,theiler=0)
    out={"native_TwoNN":nt,"native_LevinaBickel":nl,
      "f3_TwoNN":f["TwoNN"],"f3_LevinaBickel":f["LevinaBickel"]}
    return {k:{"value":out[k].get("value"),"status":out[k].get("status"),"detail":out[k]} for k in DIRECT}

def groups(m,split):
    seed=SEEDS[split]; subset=GEOM[:2] if split=="dev" else GEOM
    dims=(2,4,6) if split=="dev" else (3,5)
    out=[]; i=0
    for gf in subset:
      for d in dims:
       for mi,mech in enumerate(MECHS):
        for rep in range(3):
          dy=DYN[(rep+d+mi)%4]
          cloud=make_cloud(d,gf,rng(seed,i,0));x=make_time(d,dy,rng(seed,i,1)); coup=coupling(d,mech,rng(seed,i,2),split)
          hs={}
          for j,h in enumerate(HORIZONS):
            raw=x[:NS[j]]; ba=m.s57_qualified_battery(raw,backend="f3",order="ordered_time",dt=1.,clock_provenance="synthetic_declared")
            fields=field_values(ba)
            assert len(fields)==29
            hs[h]={"direct":direct(m,cloud,i,j),"fields":fields,"simple":simple(raw),
                "n_temporal":NS[j],"n_geometry":GEONS[j]}
          out.append({"id":f"{split}_{i:03}","D":d,"geometry":gf,"dynamic":dy,"coupling_family":mech,"coupling":coup,
              "h":hs,"trace_sha256":hashlib.sha256(np.ascontiguousarray(x,dtype="<f8").tobytes()).hexdigest(),
              "cloud_sha256":hashlib.sha256(np.ascontiguousarray(cloud,dtype="<f8").tobytes()).hexdigest()})
          i+=1
       # progress by family is not output as scientific data
    return clean(out)

def nullgroups(m,split):
    n=32 if split=="null_dev" else 64
    out=[]
    for i in range(n):
      x=rng(SEEDS[split],i,0).normal(size=256)
      row={"id":f"{split}_{i:03}","h":{}}
      for j,h in enumerate(HORIZONS):
        b=m.s57_qualified_battery(x[:NS[j]],backend="f3",order="ordered_time",dt=1.,clock_provenance="synthetic_iid")
        row["h"][h]={k:v["value"] for k,v in b["fields"].items()}
      out.append(row)
    return clean(out)

def scale_stats(x):
    f=x[np.isfinite(x)]; 
    if len(f)==0:return 0.,None
    med=float(np.median(f));q=float((np.quantile(f,.75)-np.quantile(f,.25))/1.349)
    if len(f)<max(4,.6*len(x)) or q<=max(1e-8,64*np.spacing(abs(med)+1)):return med,None
    return med,q

def nullfit(dev,cal):
    st={}
    for h in HORIZONS:
      names=[k for k,v in dev[0]["h"][h].items() if k!="SpectralRegime"]
      stats={}
      for k in names:
        med,sc=scale_stats(arr([g["h"][h].get(k) for g in dev]))
        if sc is not None: stats[k]=[med,sc]
      st[h]={"stats":stats}
    for h in HORIZONS:
      st[h]["cal_scores"]=[nullscore(g["h"][h],st[h]["stats"]) for g in cal]
    st["global_cal_scores"]=[max(st[h]["cal_scores"][i] for h in HORIZONS) for i in range(len(cal))]
    return st

def nullscore(values,st):
    q=[abs((float(values[k])-med)/scale) for k,(med,scale) in st.items() if good(values.get(k))]
    return max(q) if q else None

def nullp(score,cal):
    if score is None:return None
    cal=[v for v in cal if good(v)]
    return (1+sum(v>=score for v in cal))/(1+len(cal))

def directfit(dev):
    models={}; selected={}
    for h in HORIZONS:
      models[h]={}
      for name in DIRECT:
        x=arr([g["h"][h]["direct"][name]["value"] for g in dev]);d=arr([g["D"] for g in dev]);ok=np.isfinite(x)
        if ok.mean()<.8 or len(np.unique(d[ok]))<3 or np.std(x[ok])<1e-8: continue
        mat=np.column_stack((np.ones(ok.sum()),x[ok]));co=np.linalg.lstsq(mat,d[ok],rcond=None)[0]
        if co[1]<=0:continue
        e=np.abs(mat@co-d[ok]);models[h][name]={"intercept":co[0],"slope":co[1],"dev_mae":float(e.mean()),"dev_coverage":float(ok.mean())}
      selected[h]=min(models[h],key=lambda n:(models[h][n]["dev_mae"],n)) if models[h] else None
    return clean({"models":models,"selected":selected})

def dhat(g,h,fit,field=None):
    name=field or fit["selected"][h]
    if name is None or name not in fit["models"][h]: return None
    v=g["h"][h]["direct"][name]["value"]
    if not good(v):return None
    co=fit["models"][h][name]
    return co["intercept"]+co["slope"]*v

def references(dev):
    out={}
    for mech in MECHS:
        g=[r for r in dev if r["coupling_family"]==mech]
        out[mech]={"free":float(np.mean([r["D"]-r["coupling"]["target"]["global"] for r in g])),
            "family_mean":float(np.mean([r["coupling"]["target"]["global"] for r in g])),
            "best_alt_for_4":min([r for r in REFS if r!=4],key=lambda r:np.mean([abs(z["D"]-r-z["coupling"]["target"]["global"]) for z in g]))}
    return out

def feature_map(g,h,df,nf):
    data=g["h"][h]; f={f"v/{k}":(v["value"] if k!="SpectralRegime" else (1. if v["value"]=="powerlaw_fbm" else 0. if isinstance(v["value"],str) else None)) for k,v in data["fields"].items()}
    f.update({f"simple/{k}":v for k,v in data["simple"].items()})
    f.update({f"mech/{m}":int(g["coupling_family"]==m) for m in MECHS})
    f["direct"]=dhat(g,h,df)
    score=nullscore({k:v["value"] for k,v in data["fields"].items()},nf[h]["stats"])
    f["null_score"]=score;f["null_rank"]=nullp(score,nf[h]["cal_scores"])
    f["available_fraction"]=sum(v["value"] is not None for v in data["fields"].values())/29
    f["direct_fraction"]=sum(good(v["value"]) for v in data["direct"].values())/4
    f["support_ratio"]=data["n_temporal"]/data["n_geometry"]
    return f

def representations(example):
    d=example["h"]["meso"];rawfields=d["fields"]; keys=list(sorted(rawfields))
    fs=[f"v/{k}" for k in keys]
    base=[f"simple/{k}" for k in sorted(d["simple"])]+[f"mech/{m}" for m in MECHS]
    geo=base+["direct"]
    h4={f"C{i}":[f"v/{k}" for k in keys if rawfields[k]["class"]==f"C{i}"] for i in range(1,5)}
    # H8 map descriptive only; roughness, transition geometry, complexity, growth, null and support.
    h8={
      "C1":["simple/range","simple/delta_end","simple/return_abs"],
      "C2":h4["C1"],
      "C3":h4["C2"]+["simple/halves_mean_delta","simple/halves_var_delta"],
      "C4":["simple/lag1","simple/lag4","simple/low_power"],
      "C5":h4["C3"]+["v/SampleEn","v/MultifractalDeltaAlpha","v/SingularityFmax","v/HurstRS_Raw"],
      "C6":["v/MaxLyapunov"],"C7":["null_score","null_rank"],
      "C8":["available_fraction","direct_fraction","support_ratio"]}
    typed=collections.defaultdict(list)
    for k in keys:typed[rawfields[k]["typed_contract"]["shared_source"]].append(f"v/{k}")
    unique=lambda a:list(dict.fromkeys(a))
    allh4=unique(sum(h4.values(),[]));allh8=unique(sum(h8.values(),[]))
    mods={"base":base,"geo":geo,"geo+29":geo+fs,"H4/all":geo+allh4,"H8/all":geo+allh8}
    for k in keys:
      col=f"v/{k}";mods[f"add/{k}"]=geo+[col];mods[f"drop/{k}"]=geo+[c for c in fs if c!=col]
    for name,grp,allgrp in [("H4",h4,allh4),("H8",h8,allh8),("typed",dict(typed),fs)]:
      for k,cols in grp.items():
        mods[f"{name}/add/{k}"]=geo+cols;mods[f"{name}/drop/{k}"]=geo+[v for v in allgrp if v not in cols]
      if name!="typed":
        import itertools
        for a,b in itertools.combinations(grp,2):mods[f"{name}/pair/{a}+{b}"]=geo+grp[a]+grp[b]
    return {k:unique(v) for k,v in mods.items()}, {"H4":h4,"H8":h8,"typed":dict(typed),"base":base,"29":fs}

def fit_model(features,target,cols):
    # All scales fitted on DEV only. Constant numeric columns dropped, masks retained.
    stats=[];X=[]
    for k in cols:
        a=arr([f.get(k) for f in features]); med,s=scale_stats(a);valid=np.isfinite(a); mask=~valid
        # IQR zero for binary rare levels: use std only for genuine variation at bounded magnitude.
        if s is None and valid.sum()>=max(4,.6*len(a)) and np.ptp(a[valid])>1e-8 and np.max(np.abs(a[valid]))<=5:
          st=float(np.std(a[valid]));s=st if st>1e-8 else None
        if s is not None:
          z=np.where(valid,np.clip((a-med)/s,-20,20),0.);X.append(z)
        else:z=None
        usemask=bool(mask.any() and valid.any())
        if usemask:X.append(mask.astype(float))
        if s is not None or usemask:stats.append({"feature":k,"median":med,"scale":s,"mask":usemask})
    X=np.array(X).T if X else np.empty((len(target),0))
    X=np.column_stack((np.ones(len(target)),X))
    penal=np.eye(X.shape[1])*3.;penal[0,0]=0.
    beta=np.linalg.solve(X.T@X+penal,X.T@np.asarray(target,float))
    return clean({"stats":stats,"beta":beta})

def predict_model(model,feature):
    x=[1.]
    for s in model["stats"]:
      v=feature.get(s["feature"]);ok=good(v)
      if s["scale"] is not None:x.append(float(np.clip((v-s["median"])/s["scale"],-20,20)) if ok else 0.)
      if s["mask"]:x.append(float(not ok))
    return float(np.asarray(x)@np.asarray(model["beta"]))

def fitall(dev,nd,nc):
    nf=nullfit(nd,nc);df=directfit(dev);refs=references(dev)
    mods,mapping=representations(dev[0]); models={}
    for h in HORIZONS:
      F=[feature_map(g,h,df,nf) for g in dev]
      if h=="meso":
        y=[g["coupling"]["target"]["global"] for g in dev]
        for k,c in mods.items():models[f"{h}/global/{k}"]=fit_model(F,y,c)
      for t in HORIZONS:
        y=[g["coupling"]["target"][t] for g in dev]
        for k in ("base","geo","geo+29","H4/all","H8/all"):models[f"{h}/{t}/{k}"]=fit_model(F,y,mods[k])
    return {"directfit":df,"nullfit":nf,"references":refs,"feature_mapping":mapping,"model_features":mods,"models":models}

def predictall(held,fit):
    out=[]
    for g in held:
      df=fit["directfit"];nf=fit["nullfit"];ref=fit["references"][g["coupling_family"]]
      res={h:{} for h in HORIZONS};allpred={}
      for h in HORIZONS:
        v=dhat(g,h,df); F=feature_map(g,h,df,nf)
        dr={s:dhat(g,h,df,s) for s in DIRECT}
        raw={s:g["h"][h]["direct"][s]["value"] for s in DIRECT}
        fixed={str(r):v-r if good(v) else None for r in REFS}
        fixed["free"]=v-ref["free"] if good(v) else None
        fixed["declared_D_oracle_free"]=g["D"]-ref["free"];fixed["family_mean"]=ref["family_mean"]
        res[h]={"d_selected":v,"raw_selected":raw.get(df["selected"][h]),"calibrated":dr,"raw":raw,
            "fixed_predictions":fixed,"C7_score":F["null_score"],"C7_rank":F["null_rank"]}
        for key,model in fit["models"].items():
          if key.startswith(h+"/"):allpred[key]=predict_model(model,F)
      out.append({"id":g["id"],"D":g["D"],"geometry":g["geometry"],"dynamic":g["dynamic"],"coupling_family":g["coupling_family"],"target":g["coupling"]["target"],"h":res,"pred":allpred})
    return clean(out)

def paired(d,mask,seed,margin,subgroups):
    val=d[mask];r=rng(828200,seed,0);n=len(val)
    if n==0:return {"n":0,"gain":None,"pass_preholm":False}
    bs=np.mean(val[r.integers(n,size=(BOOT,n))],axis=1)
    signs=r.choice(np.array([-1.,1.]),size=(PERM,n))
    p=(1+np.count_nonzero((signs@val)/n>=val.mean()))/(PERM+1)
    sub={k:float(d[mask&v].mean()) if np.any(mask&v) else None for k,v in subgroups.items()}
    ci=np.quantile(bs,[.025,.975]).tolist()
    return {"n":n,"gain":float(val.mean()),"ci95":ci,"p":float(p),"margin":margin,"coverage":float(mask.mean()) if len(mask) else None,"subgroups":sub,
       "pass_preholm":bool(val.mean()>=margin and ci[0]>0 and all(q is not None and q>0 for q in sub.values()))}
def scores(pred,fit):
    h="meso"; hM="macro";N=len(pred);y=arr([v["target"]["global"] for v in pred]);D=arr([v["D"] for v in pred])
    same=np.array([v["geometry"]!="torus" for v in pred]);canon=np.array([v["coupling_family"].startswith("canonical") for v in pred]);r4=np.array([v["coupling_family"]=="canonical4" for v in pred])
    subs={"same_geometry":same,"novel_torus":~same}
    def get(h,key):return arr([v["h"][h][key] for v in pred])
    def fx(h,k):return arr([v["h"][h]["fixed_predictions"][str(k)] for v in pred])
    def pr(k):return arr([v["pred"][k] for v in pred])
    def ga(a,b,m,eligible,seed,margin,groups):
      ok=eligible&np.isfinite(a)&np.isfinite(b)&np.isfinite(m)
      out=paired(np.abs(a-m)-np.abs(b-m),ok,seed,margin,groups)
      out["eligible"]=int(eligible.sum());out["coverage"]=float(ok.sum()/max(1,eligible.sum()))
      out["pass_preholm"]=bool(out["pass_preholm"] and out["coverage"]>=.8)
      return out
    allgr=np.ones(N,bool)
    rr=fit["references"]["canonical4"]["best_alt_for_4"]
    G=[ga(get(hM,"raw_selected"),get(hM,"d_selected"),D,allgr,1,.05,subs),
      ga(fx(h,"family_mean"),fx(h,"free"),y,canon,2,.1,subs),
      ga(fx(h,rr),fx(h,4),y,r4,3,.1,subs),
      ga(fx(h,4),fx(h,"free"),y,canon,4,.10,{}),
      ga(pr(h+"/global/geo"),pr(h+"/global/geo+29"),y,allgr,5,.03,subs),
      ga(pr(h+"/global/H4/all"),pr(h+"/global/H8/all"),y,allgr,6,.03,subs)]
    sortedidx=sorted(range(6),key=lambda k:G[k].get("p",1))
    running=0
    for i,j in enumerate(sortedidx):
      running=max(running,min(1.,G[j].get("p",1.)*(6-i)));G[j]["holm_p"]=running;G[j]["passed"]=bool(G[j]["pass_preholm"] and running<=.05)
    # Aggregate errors and availability by target and subgroup for every prediction.
    strata={"all":allgr,"same":same,"novel":~same,"canonical":canon}
    for m in MECHS:strata[m]=np.array([g["coupling_family"]==m for g in pred])
    for f in GEOM:strata[f]=np.array([g["geometry"]==f for g in pred])
    def table(a,z):
      out={}
      for label,mask in strata.items():
        ok=mask&np.isfinite(a)&np.isfinite(z)
        out[label]={"count":int(ok.sum()),"eligible":int(mask.sum()),"MAE":float(np.mean(np.abs(a[ok]-z[ok]))) if ok.any() else None,"bias":float(np.mean(a[ok]-z[ok])) if ok.any() else None}
      return out
    model_scores={}
    for k in pred[0]["pred"]:
      _,t,*_=k.split("/");z=arr([g["target"][t] for g in pred]);model_scores[k]=table(pr(k),z)
    flow={};geo={}
    for h in HORIZONS:
      flow[h]={k:table(fx(h,k),y) for k in list(REFS)+["free","family_mean","declared_D_oracle_free"]}
      geo[h]={}
      for kind in ("raw","calibrated"):
       geo[h][kind]={s:table(arr([g["h"][h][kind][s] for g in pred]),D) for s in DIRECT}
    flips={}
    for f in DIRECT:
      a=arr([g["h"]["micro"]["raw"][f] for g in pred]);b=arr([g["h"]["macro"]["raw"][f] for g in pred])
      flips[f]={str(r):{"n":int((np.isfinite(a)&np.isfinite(b)).sum()),"changed_sign":int((np.isfinite(a)&np.isfinite(b)&(np.sign(a-r)!=np.sign(b-r))).sum())} for r in REFS}
    return clean({"gates":G,"model_scores":model_scores,"reference_scores":flow,"geometry_scores":geo,"support_sign_inversions":flips,"alternative_4_selected_dev":rr})

def evalnull(held,nf):
    out=[]
    for g in held:
      s={h:nullscore(g["h"][h],nf[h]["stats"]) for h in HORIZONS}
      sc=[v for v in s.values() if good(v)]
      z=max(sc) if len(sc)==3 else None
      p=nullp(z,nf["global_cal_scores"])
      out.append({"id":g["id"],"h_scores":s,"h_p":{h:nullp(s[h],nf[h]["cal_scores"]) for h in HORIZONS},"global_score":z,"global_p":p})
    n=sum(good(v["global_p"]) for v in out);k=sum(v["global_p"]<=.05 for v in out if good(v["global_p"]));z=1.959963984540054
    p=k/n if n else 0.;upper=(p+z*z/(2*n)+z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)))/(1+z*z/n) if n else 1.
    return out,{"eligible":len(out),"n":n,"false_alerts":k,"wilson95_upper":upper,"coverage":n/len(out),"passed":bool(upper<=.10 and n/len(out)>=.9),"null":"iid Gaussian only"}

def field_inventory(g):
    out={}
    for h in HORIZONS:
     out[h]={}
     for name in g[0]["h"][h]["fields"]:
       a=[x["h"][h]["fields"][name] for x in g];vs=arr([x["value"] for x in a]);
       goodn=vs[np.isfinite(vs)];out[h][name]={"statuses":dict(collections.Counter(x["status"] for x in a)),
         "distinct_numeric":int(len(np.unique(goodn))),"reference_quantity":a[0]["quantity_type"],"unit":a[0]["unit"],"class":a[0]["class"],
         "median":float(np.median(goodn)) if len(goodn) else None,"IQR":float(np.quantile(goodn,.75)-np.quantile(goodn,.25)) if len(goodn) else None}
    return out

def main():
    p=argparse.ArgumentParser();p.add_argument("mode",choices=["dev","held","replay-dev","replay-held"])
    p.add_argument("--mono",required=True);p.add_argument("--out",required=True);p.add_argument("--fit");p.add_argument("--permit")
    z=p.parse_args();out=pathlib.Path(z.out);out.mkdir(parents=True,exist_ok=False)
    m=load_mono(z.mono)
    if z.mode in ("dev","replay-dev"):
      d=groups(m,"dev");nd=nullgroups(m,"null_dev");nc=nullgroups(m,"null_cal")
      f=fitall(d,nd,nc)
      for name,obj in [("dev_groups.json.gz",d),("null_dev.json.gz",nd),("null_cal.json.gz",nc)]:write_json(out/name,obj,True)
      write_json(out/"fit.json",f);write_json(out/"dev_inventory.json",field_inventory(d))
      print("DEV",len(d),"null",len(nd),len(nc),"models",len(f["models"]),"selected",f["directfit"]["selected"],flush=True)
    else:
      if z.mode=="held" and z.permit!="REMOTE_PREHELD_EXACT_READBACK_GO":raise SystemExit("preheld remote permit required")
      if not z.fit:raise SystemExit("frozen fit required")
      f=read(z.fit);d=groups(m,"held");nullh=nullgroups(m,"null_held")
      pred=predictall(d,f);S=scores(pred,f);nulld,nullev=evalnull(nullh,f["nullfit"]);S["gate7_null"]=nullev
      for name,obj in [("held_groups.json.gz",d),("null_held.json.gz",nullh),("predictions.json.gz",pred),("null_decisions.json.gz",nulld)]:write_json(out/name,obj,True)
      write_json(out/"summary.json",S);write_json(out/"held_inventory.json",field_inventory(d))
      print("HELD",len(d),"models",len(pred[0]["pred"]),"gates",[(x["gain"],x["passed"]) for x in S["gates"]],"null",nullev,flush=True)
if __name__=="__main__":main()
