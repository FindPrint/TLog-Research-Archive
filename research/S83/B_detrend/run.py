#!/usr/bin/env python3
"""S83-B frozen causal detrending falsification, synthetic truth and no model edits."""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1");os.environ.setdefault("OMP_NUM_THREADS","1")
import argparse,collections,gzip,hashlib,importlib.util,json,math,pathlib,sys,warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
warnings.filterwarnings("ignore",category=RuntimeWarning)
MONO_SHA="c4e57f77765be01bc916511a8594363372b2fee77524cb815d8f1f5c23a5bdd7"
H=("micro","meso","macro");ENDS=(112,176,240);V=("raw","ols_trend","ols_residual","robust_trend","robust_residual")
FAM=("PH_level","PH_trend","PH_variance","PH_slow","PH_dynamic","INST_level","INST_trend","INST_gain","NULL")
SEEDS={"dev":831100,"null_dev":831200,"null_cal":831300,"cal_neg":831400,"held":831900,"null_held":831990,"alias":832100,"checks":832400}
W=32;N=272;TI,TJ=np.triu_indices(W,1);TX=np.arange(-W,0,dtype=float);TXC=TX-TX.mean()
BOOT=5000;PERM=9999
def hashpath(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def shaarr(x):return hashlib.sha256(np.ascontiguousarray(x,dtype="<f8").tobytes()).hexdigest()
def rng(seed,i,j):return np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed,i,j])))
def load_mono(path):
    assert hashpath(path)==MONO_SHA
    s=importlib.util.spec_from_file_location("tlog_frozen_s83b",path)
    m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
    return m
def good(x):return isinstance(x,(int,float,np.number)) and not isinstance(x,(bool,np.bool_)) and np.isfinite(x)
def aa(x):return np.array([float(v) if good(v) else np.nan for v in x])
def clean(x):
    if isinstance(x,dict):return {str(k):clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [clean(v) for v in x]
    if isinstance(x,np.ndarray):return clean(x.tolist())
    if isinstance(x,(np.bool_,)):return bool(x)
    if isinstance(x,(np.integer,)):return int(x)
    if isinstance(x,(float,np.floating)):return float(x) if np.isfinite(x) else None
    return x
def save(p,x,gz=False):
    b=json.dumps(clean(x),sort_keys=True,separators=(",",":"),allow_nan=False).encode()+b"\n"
    if gz:
      with open(p,"wb") as f:
       with gzip.GzipFile(filename="",mode="wb",fileobj=f,mtime=0,compresslevel=6) as z:z.write(b)
    else:pathlib.Path(p).write_bytes(b)
def read(p):
    with (gzip.open(p,"rt") if str(p).endswith(".gz") else open(p)) as f:return json.load(f)

def decompose(x):
    """All output arrays occupy original acquisition slots; no compaction."""
    x=np.asarray(x,float);o=np.full(len(x),np.nan);r=o.copy()
    for t in range(W,len(x)):
        p=x[t-W:t]
        if not (np.isfinite(x[t]) and np.all(np.isfinite(p))):continue
        slope=float(TXC@(p-p.mean())/(TXC@TXC))
        o[t]=p.mean()-slope*TX.mean()
        median_slope=float(np.median((p[TJ]-p[TI])/(TJ-TI)))
        r[t]=float(np.median(p-median_slope*TX))
    return {"raw":x.copy(),"ols_trend":o,"ols_residual":x-o,"robust_trend":r,"robust_residual":x-r}

def ar1(e,rho):
    out=np.empty(len(e));out[0]=e[0];rs=np.broadcast_to(rho,e.shape)
    for t in range(1,len(e)):out[t]=rs[t]*out[t-1]+math.sqrt(1-rs[t]**2)*e[t]
    return out
def oscillator(r,phase,n):
    t=np.arange(n);freq=r.uniform(.045,.11);amp=r.uniform(.6,1.2)
    return amp*np.sin(2*np.pi*freq*t+phase)+.35*np.cos(2*np.pi*freq*1.313*t+phase/2)
def nulltrace(r,i):
    typ=("IID","AR","harmonic")[i%3];e=r.normal(size=N)
    if typ=="IID":x=e
    elif typ=="AR":x=ar1(e,r.uniform(.15,.8))
    else:x=oscillator(r,r.uniform(0,2*np.pi),N)+.22*e
    return x,typ

def make_group(split,i,fam,rep,seed=None,alias_phase=False):
    seed=SEEDS[split] if seed is None else seed
    held=split in ("held","alias")
    r0=rng(seed,i,0);r1=rng(seed,i,1);r2=rng(seed,i,2)
    t=np.arange(N);onset=(80,150,220)[rep%3] if held else (64,130,195)[rep%3]
    e=r0.normal(size=N);rho=r0.uniform(.2,.65) if held else r0.uniform(.1,.5)
    x=ar1(e,rho);baseline_add=.05*r0.uniform(-1,1)*t/N
    pre=x.copy()+baseline_add
    phys=pre.copy();instrument=np.zeros(N);event=np.zeros(N)
    sign=1 if r1.uniform()>.5 else -1;u=np.maximum(t-onset,0.);after=t>=onset
    if fam in ("PH_level","INST_level"):
        event=after*sign*r1.uniform(.9,2.6 if held else 2.2)
    elif fam in ("PH_trend","INST_trend"):
        # HELD nonlinear curvature; same shape under both causal explanations.
        event=sign*r1.uniform(.035,.07 if held else .055)*u
        if held:event=event*(.65+.35*np.minimum(u/50,2.))
    elif fam in ("PH_variance","INST_gain"):
        a=r1.uniform(1.65,3. if held else 2.5)
        event=pre*(a-1.)*after
    elif fam=="PH_slow":
        rr=np.where(after,r1.uniform(.86,.97) if held else r1.uniform(.75,.92),rho)
        phys=ar1(e,rr)+baseline_add;event=phys-pre
    elif fam=="PH_dynamic":
        old=oscillator(r0,r0.uniform(0,2*np.pi),N);new=np.empty(N);new[0]=r1.uniform(.13,.73)
        if held:
            q=r1.uniform(.35,.65)
            for j in range(1,N):new[j]=new[j-1]/q if new[j-1]<q else (1-new[j-1])/(1-q)
        else:
            a=r1.uniform(1.68,1.94)
            for j in range(1,N):new[j]=a*min(new[j-1],1-new[j-1])
        phys=np.where(after,(new-.5)*2.4,old)+baseline_add;event=phys-(old+baseline_add)
        pre=old+baseline_add
    elif fam=="NULL":
        pre,kind=nulltrace(r0,i);phys=pre.copy();onset=None
    if fam in ("PH_level","PH_trend","PH_variance"):phys=pre+event
    elif fam.startswith("INST"):instrument=event.copy()
    measurement_noise=.05*r2.normal(size=N)
    observed=phys+instrument+measurement_noise
    truth={h:int(fam.startswith("PH") and onset is not None and onset<end) for h,end in zip(H,ENDS)}
    # Explicit observation and physical truth retained; labels are not used as features.
    return {"id":f"{split}_{i:03}","family":fam,"onset":onset,"physical":phys,"instrument":instrument,"observed":observed,
        "event_component":event,"truth":truth,"alias_mechanism":None}

def simple(x):
    if not np.all(np.isfinite(x)):return {k:None for k in ("mean","std","range","end_delta","return_abs","slope","mean_abs_diff","lag1","lag4","low_power","halves_mean_delta","halves_var_delta")}
    n=len(x);t=np.arange(n,dtype=float);v=x-x.mean();var=float(np.mean(v*v));q=n//2
    def ac(k):return float(np.mean(v[:-k]*v[k:])/var) if var>0 else None
    spec=np.abs(np.fft.rfft(v))**2;spec[0]=0
    return {"mean":np.mean(x),"std":np.std(x),"range":np.ptp(x),"end_delta":x[-1]-x[0],"return_abs":abs(x[-1]-x[0]),
      "slope":float((t-t.mean())@v/np.sum((t-t.mean())**2)),"mean_abs_diff":np.mean(abs(np.diff(x))),
      "lag1":ac(1),"lag4":ac(4),"low_power":np.sum(spec[1:max(2,len(spec)//8)])/np.sum(spec) if np.sum(spec)>0 else None,
      "halves_mean_delta":np.mean(x[q:])-np.mean(x[:q]),"halves_var_delta":np.var(x[q:])-np.var(x[:q])}
def fields_battery(m,x):
    b=m.s57_qualified_battery(x,backend="f3",order="ordered_time",dt=1.,clock_provenance="declared_synthetic")
    vals={}
    for k,v in b["fields"].items():
      vals[k]={q:v.get(q) for q in ("value","status","class","kind","unit","quantity_type","typed_contract","known_support","interpretation")}
    assert len(vals)==29
    return vals,b["status"]
def characterize(m,g,only_meso=False):
    dec=decompose(g["observed"]);g["views"]={};g["decomposition_sha256"]={v:shaarr(a) for v,a in dec.items()}
    for h,end in zip(H,ENDS):
      if only_meso and h!="meso":continue
      row={}
      for name in V:
        a=dec[name][W:end];fields,status=fields_battery(m,a)
        row[name]={"simple":simple(a),"fields":fields,"battery_status":status,"n":len(a),
            "valid_slots":int(np.isfinite(a).sum()),"exact_support":[W,end],"values_sha256":shaarr(a)}
      g["views"][h]=row
    if g["onset"] is not None:
      start=max(W,g["onset"]+W);end=ENDS[-1]
      g["post_settling_slope"]={v:simple(a[start:end])["slope"] for v,a in dec.items()} if end-start>=12 else None
    else:g["post_settling_slope"]=None
    return clean(g)
def groups(m,split):
    if split=="cal_neg":
      fams=("INST_level","INST_trend","INST_gain","NULL");only=True
    else:fams=FAM;only=False
    out=[]
    for fam in fams:
      for rep in range(12):
        i=len(out);out.append(characterize(m,make_group(split,i,fam,rep),only))
    return out
def nullgroups(m,split):
    n={"null_dev":24,"null_cal":48,"null_held":64}[split];out=[]
    for i in range(n):
      x,typ=nulltrace(rng(SEEDS[split],i,0),i);d=decompose(x)
      row={"id":f"{split}_{i:03}","type":typ,"observed":x,"h":{},"decomposition_sha256":{v:shaarr(a) for v,a in d.items()}}
      for h,end in zip(H,ENDS):
        row["h"][h]={}
        for v in V:
          fields,_=fields_battery(m,d[v][W:end]);row["h"][h][v]={k:kf["value"] for k,kf in fields.items()}
      out.append(clean(row))
    return out
def robuststats(x):
    a=x[np.isfinite(x)]
    if not len(a):return 0.,None
    med=float(np.median(a));s=float((np.quantile(a,.75)-np.quantile(a,.25))/1.349)
    if len(a)<max(4,.6*len(x)) or s<=max(1e-8,64*np.spacing(abs(med)+1)):return med,None
    return med,s
def null_max(vals,st):
    q=[abs((vals[k]-med)/scale) for k,(med,scale) in st.items() if good(vals.get(k))]
    return max(q) if q else None
def nullrank(s,cal):
    return (1+sum(v>=s for v in cal if good(v)))/(1+sum(good(v) for v in cal)) if good(s) else None
def nullfit(nd,nc):
    nf={h:{} for h in H}
    for h in H:
      for v in V:
        keys=sorted(nd[0]["h"][h][v]);st={}
        for k in keys:
          med,s=robuststats(aa([g["h"][h][v].get(k) for g in nd]))
          if s is not None:st[k]=[med,s]
        nf[h][v]={"stats":st,"cal":[null_max(g["h"][h][v],st) for g in nc]}
    nf["global_cal"]=[max(nf[h][v]["cal"][i] for h in H for v in V) for i in range(len(nc))]
    return nf
def features(g,h,nf):
    out={}
    for v,row in g["views"][h].items():
      pr=v+"/";fields=row["fields"];vals={k:x["value"] for k,x in fields.items()}
      for k,x in vals.items():
        out[pr+"f/"+k]=x if k!="SpectralRegime" else (float(x=="powerlaw_fbm") if isinstance(x,str) else None)
      for k,x in row["simple"].items():out[pr+"s/"+k]=x
      st=nf[h][v];sc=null_max(vals,st["stats"])
      out[pr+"null_score"]=sc;out[pr+"null_rank"]=nullrank(sc,st["cal"])
      out[pr+"availability"]=sum(x is not None for x in vals.values())/29
      out[pr+"continuity"]=row["valid_slots"]/row["n"]
    return out
def representations(example):
    row=example["views"]["meso"]["raw"];keys=sorted(row["fields"])
    fields=["f/"+k for k in keys];simp=["s/"+k for k in sorted(row["simple"])]
    h4={f"C{i}":["f/"+k for k in keys if row["fields"][k]["class"]==f"C{i}"] for i in range(1,5)}
    h8={"C1":["s/range","s/end_delta","s/return_abs"],"C2":h4["C1"],
      "C3":h4["C2"]+["s/halves_mean_delta","s/halves_var_delta"],
      "C4":["s/lag1","s/lag4","s/low_power"],
      "C5":h4["C3"]+["f/SampleEn","f/MultifractalDeltaAlpha","f/SingularityFmax","f/HurstRS_Raw"],
      "C6":["f/MaxLyapunov"],"C7":["null_score","null_rank"],"C8":["availability","continuity"]}
    typed=collections.defaultdict(list)
    for k in keys:typed[row["fields"][k]["typed_contract"]["shared_source"]].append("f/"+k)
    viewsets={v:[v] for v in V}
    viewsets.update({"ols_pair":["ols_trend","ols_residual"],"robust_pair":["robust_trend","robust_residual"],"raw_robust":["raw","robust_trend","robust_residual"]})
    uq=lambda a:list(dict.fromkeys(a))
    def feat(views,cols):return [v+"/"+k for v in views for k in cols]
    models={}
    for name,views in viewsets.items():
      models[name+"/simple"]=feat(views,simp);models[name+"/29"]=feat(views,simp+fields)
    for name in ("raw","robust_pair"):
      views=viewsets[name];base=feat(views,simp)
      for f in fields:
        k=f[2:]
        models[name+"/add/"+k]=base+feat(views,[f]);models[name+"/drop/"+k]=base+feat(views,[x for x in fields if x!=f])
      for rep,groups,full in [("H4",h4,fields),("H8",h8,uq(sum(h8.values(),[]))),("typed",dict(typed),fields)]:
        if rep!="typed":models[name+"/"+rep+"/all"]=base+feat(views,full)
        for k,cols in groups.items():
          models[name+"/"+rep+"/add/"+k]=base+feat(views,cols);models[name+"/"+rep+"/drop/"+k]=base+feat(views,[f for f in full if f not in cols])
        if rep!="typed":
          import itertools
          for a,b in itertools.combinations(groups,2):models[name+"/"+rep+"/pair/"+a+"+"+b]=base+feat(views,groups[a]+groups[b])
    return {k:uq(v) for k,v in models.items()},{"H4":h4,"H8":h8,"typed":dict(typed),"views":viewsets}

def transformfit(F,cols):
    st=[];X=[]
    for k in cols:
      a=aa([f.get(k) for f in F]);med,sc=robuststats(a);valid=np.isfinite(a);missing=~valid
      if sc is None and valid.sum()>=max(4,.6*len(a)) and np.ptp(a[valid])>1e-8 and np.max(abs(a[valid]))<=5:
          ss=float(np.std(a[valid]));sc=ss if ss>1e-8 else None
      if sc is not None:X.append(np.where(valid,np.clip((a-med)/sc,-20,20),0.))
      mask=bool(missing.any() and valid.any())
      if mask:X.append(missing.astype(float))
      if sc is not None or mask:st.append({"feature":k,"median":med,"scale":sc,"mask":mask})
    return np.array(X).T if X else np.empty((len(F),0)),st
def fit_model(F,y,cols):
    X,st=transformfit(F,cols);assert len(np.unique(y))==2
    if not X.shape[1]:
      p=np.clip(np.mean(y),1e-9,1-1e-9);return {"stats":st,"beta":[],"intercept":float(np.log(p/(1.-p)))}
    mod=LogisticRegression(C=.3,solver="lbfgs",max_iter=500,tol=1e-10).fit(X,y)
    assert mod.n_iter_[0]<500
    return clean({"stats":st,"beta":mod.coef_[0],"intercept":mod.intercept_[0]})
def predict(mod,F):
    X=[]
    for s in mod["stats"]:
      v=F.get(s["feature"]);ok=good(v)
      if s["scale"] is not None:X.append(float(np.clip((v-s["median"])/s["scale"],-20,20)) if ok else 0.)
      if s["mask"]:X.append(float(not ok))
    z=mod["intercept"]+float(np.asarray(X)@np.asarray(mod["beta"]))
    return float(1/(1+np.exp(-np.clip(z,-700,700))))
ORIENT=("raw/simple","raw/29","ols_residual/29","robust_residual/29","ols_pair/29","robust_pair/29","robust_pair/H8/all","raw/H8/all")
def fitall(dev,nd,nc,neg):
    nf=nullfit(nd,nc);models,mp=representations(dev[0]);fit={}
    for h in H:
      F=[features(g,h,nf) for g in dev]
      for t in H:
        cols=models if (h,t)==("meso","meso") else {k:models[k] for k in ORIENT}
        y=[g["truth"][t] for g in dev]
        for k,f in cols.items():fit[h+"/"+t+"/"+k]=fit_model(F,y,f)
    Fn=[features(g,"meso",nf) for g in neg];thresholds={}
    for k,m in fit.items():
      if not k.startswith("meso/meso/"):continue
      p=sorted(predict(m,f) for f in Fn);rank=int(math.ceil(.90*(len(p)+1)))
      thresholds[k]={"threshold":p[rank-1] if rank<=len(p) else None,"rank":rank,"scores":p}
    return {"models":fit,"feature_sets":models,"mapping":mp,"nullfit":nf,"thresholds":thresholds}
def predictall(d,fit,only_meso=False):
    o=[]
    for g in d:
      out={k:g[k] for k in ("id","family","onset","truth")};pred={}
      for h in H:
        if only_meso and h!="meso":continue
        F=features(g,h,fit["nullfit"])
        for k,m in fit["models"].items():
          if k.startswith(h+"/") and (not only_meso or k.startswith("meso/meso/")):pred[k]=predict(m,F)
      out["predictions"]=pred;o.append(out)
    return o
def paired(v,eligible,seed,margin,strata=()):
    rr=rng(838200,seed,0);a=v[eligible];n=len(a)
    if n==0:return {"n":0,"gain":None,"pass_preholm":False}
    bs=np.mean(a[rr.integers(n,size=(BOOT,n))],axis=1);sg=rr.choice(np.array([-1.,1.]),size=(PERM,n))
    p=(1+np.count_nonzero(sg@a/n>=a.mean()))/(1+PERM)
    ci=np.quantile(bs,[.025,.975]).tolist();sub={k:float(v[eligible&m].mean()) if np.any(eligible&m) else None for k,m in strata}
    passed=bool(a.mean()>=margin and ci[0]>0 and all(x is not None and x>=0 for x in sub.values()))
    return {"n":n,"gain":float(a.mean()),"ci95":ci,"p":float(p),"margin":margin,"subgroups":sub,"pass_preholm":passed,"coverage":1.}
def wilson(k,n):
    if not n:return None
    p=k/n;z=1.959963984540054
    return (p+z*z/(2*n)+z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)))/(1+z*z/n)
def scores(pred,d,fit):
    allg=np.ones(len(pred),bool); fam=np.array([g["family"] for g in pred]);on=np.array([(g["onset"] is not None and g["onset"]<ENDS[1]) for g in pred])
    Y={h:np.array([g["truth"][h] for g in pred]) for h in H};y=Y["meso"]
    q="meso/meso/"
    def p(k):return np.array([g["predictions"][k] for g in pred])
    def loss(k):return (p(q+k)-y)**2
    phys_trend=(fam=="PH_trend")&on;phys_level=(fam=="PH_level")&on;phys_both=phys_trend|phys_level
    gates=[
      paired(loss("raw/simple")-loss("raw/29"),allg,1,.01),
      paired(loss("raw/29")-loss("robust_residual/29"),allg,2,.01,[("PH_trend",phys_trend)]),
      paired(loss("robust_residual/29")-loss("robust_pair/29"),phys_both,3,.01,[("PH_level",phys_level),("PH_trend",phys_trend)]),
      paired(loss("raw/29")-loss("robust_pair/29"),allg,4,.01,[("PH_level",phys_level),("PH_trend",phys_trend)]),
      paired(loss("raw/29")-loss("ols_pair/29"),allg,5,.01)]
    idx=sorted(range(5),key=lambda i:gates[i].get("p",1));u=0
    for j,i in enumerate(idx):
      u=max(u,min(1.,gates[i]["p"]*(5-j)));gates[i]["holm_p"]=u;gates[i]["passed"]=bool(gates[i]["pass_preholm"] and u<=.05)
    strata={"all":allg,"physical_occurred":y==1,"negative":y==0}
    for f in FAM:strata[f]=fam==f;strata[f+"/occurred"]=(fam==f)&on
    tables={}
    for k in fit["models"]:
      h,t,*_=k.split("/");z=Y[t];pr=p(k)
      tables[k]={}
      for name,mask in strata.items():
        n=int(mask.sum());row={"n":n,"Brier":float(np.mean((z[mask]-pr[mask])**2)) if n else None}
        if k in fit["thresholds"]:
          th=fit["thresholds"][k]["threshold"];alert=pr>th if th is not None else np.zeros(len(pr),bool)
          pos=mask&(z==1);neg=mask&(z==0);tp=int((alert&pos).sum());fp=int((alert&neg).sum())
          row.update({"positives":int(pos.sum()),"negatives":int(neg.sum()),"TP":tp,"FP":fp,
            "TPR":tp/pos.sum() if pos.any() else None,"FPR":fp/neg.sum() if neg.any() else None,
            "wilson95_FPR_upper":wilson(fp,int(neg.sum()))})
        tables[k][name]=row
    raw=tables[q+"raw/29"];rr=tables[q+"robust_residual/29"]
    g6={"artifact_trend_fpr_raw":raw["INST_trend/occurred"]["FPR"],"artifact_trend_fpr_robust":rr["INST_trend/occurred"]["FPR"],
       "physical_tpr_raw":raw["physical_occurred"]["TPR"],"physical_tpr_robust":rr["physical_occurred"]["TPR"],
       "robust_global_fpr":rr["negative"]["FPR"],"robust_global_fpr_upper":rr["negative"]["wilson95_FPR_upper"],"coverage":1.}
    g6["passed"]=bool(g6["artifact_trend_fpr_raw"]-g6["artifact_trend_fpr_robust"]>=.1 and
      g6["physical_tpr_robust"]-g6["physical_tpr_raw"]>=-.05 and g6["robust_global_fpr_upper"]<=.2)
    attenuation={}
    for f in ("PH_trend","INST_trend","PH_level","INST_level"):
      rows=[g["post_settling_slope"] for g in d if g["family"]==f and g["post_settling_slope"] is not None]
      attenuation[f]={"n":len(rows),"median_abs_slope":{v:float(np.median([abs(r[v]) for r in rows])) for v in V}}
    return {"gates":gates,"gate6_operating":g6,"models":tables,"attenuation":attenuation}
def evalnull(groups,nf):
    out=[]
    for g in groups:
      s={h:{v:null_max(g["h"][h][v],nf[h][v]["stats"]) for v in V} for h in H}
      q=[s[h][v] for h in H for v in V];score=max(q) if all(good(z) for z in q) else None
      out.append({"id":g["id"],"type":g["type"],"score":score,"p":nullrank(score,nf["global_cal"])})
    n=sum(good(z["p"]) for z in out);k=sum(z["p"]<=.05 for z in out if good(z["p"]))
    upper=wilson(k,n);sub={}
    for f in ("IID","AR","harmonic"):
      a=[z for z in out if z["type"]==f];nn=sum(good(z["p"]) for z in a);kk=sum(z["p"]<=.05 for z in a if good(z["p"]))
      sub[f]={"n":nn,"false_alerts":kk}
    return out,{"n":n,"false_alerts":k,"wilson95_upper":upper,"coverage":n/len(out),"by_type":sub,"passed":bool(upper is not None and upper<=.1 and n/len(out)>=.9)}
def aliases(m,fit):
    out=[]
    for i in range(24):
      j=i%3;pf=("PH_level","PH_trend","PH_variance")[j];af=("INST_level","INST_trend","INST_gain")[j]
      a=make_group("alias",i,pf,i//3,SEEDS["alias"])
      b=make_group("alias",i,af,i//3,SEEDS["alias"])
      # measurement operation identical to floating exact addition; physical component swapped.
      assert np.array_equal(a["observed"],b["observed"])
      ca=characterize(m,a,True);cb=characterize(m,b,True)
      pa=predictall([ca],fit,True)[0];pb=predictall([cb],fit,True)[0]
      assert ca["views"]==cb["views"] and pa["predictions"]==pb["predictions"]
      out.append({"id":f"alias_{i:03}","physical_family":pf,"instrument_family":af,"onset":a["onset"],"shared_observed":ca["observed"],
        "observed_sha256":shaarr(a["observed"]),"physical_truth_left":pa["truth"],"physical_truth_right":pb["truth"],
        "same_features":True,"same_predictions":True,"predictions":pa["predictions"]})
    return out
def structural(m):
    out=[]
    for i in range(6):
      x=rng(SEEDS["checks"],i,0).normal(size=N)+.01*np.arange(N)
      a=decompose(x);p=decompose(x[:ENDS[1]]);u=decompose(-2*x+50)
      checks={}
      for v in V:
        assert np.array_equal(a[v][:ENDS[1]],p[v],equal_nan=True)
        expected=(-2*a[v]+50 if v in ("raw","ols_trend","robust_trend") else -2*a[v])
        assert np.allclose(u[v],expected,equal_nan=True,rtol=2e-12,atol=2e-12)
      for tr,re in (("ols_trend","ols_residual"),("robust_trend","robust_residual")):
        e=np.max(abs((a[tr]+a[re]-x)[W:]));assert np.allclose((a[tr]+a[re])[W:],x[W:],rtol=2e-15,atol=2e-15)
        checks[tr+"_max_reconstruction_error"]=float(e)
      g=64+i*22;y=x.copy();y[g]=np.nan;b=decompose(y)
      for v in V[1:]:
        assert len(b[v])==N and np.isnan(b[v][g:g+W+1]).all()
        assert np.isfinite(b[v][g+W+1:]).all()
      fields,status=fields_battery(m,b["robust_residual"][W:ENDS[-1]])
      assert all(x["value"] is None for x in fields.values())
      out.append({"id":i,"gap_slot":g,"n":N,"prefix_exact_all_5":True,"affine_equivariance_all_5":True,
          "invalid_derived_slots":W+1,"gap_battery_status":status,"29_fields_refused":True,**checks})
    return out
def main():
    a=argparse.ArgumentParser();a.add_argument("mode",choices=["dev","held","replay-dev","replay-held"]);a.add_argument("--mono",required=True);a.add_argument("--out",required=True);a.add_argument("--fit");a.add_argument("--permit")
    z=a.parse_args();out=pathlib.Path(z.out);out.mkdir(parents=True,exist_ok=False);m=load_mono(z.mono)
    if z.mode in ("dev","replay-dev"):
      d=groups(m,"dev");print("DEV groups done",len(d),flush=True);nd=nullgroups(m,"null_dev");nc=nullgroups(m,"null_cal");print("nul banks done",flush=True);neg=groups(m,"cal_neg");fit=fitall(d,nd,nc,neg);checks=structural(m)
      for name,o in [("dev_groups.json.gz",d),("null_dev.json.gz",nd),("null_cal.json.gz",nc),("cal_neg_groups.json.gz",neg)]:save(out/name,o,True)
      save(out/"fit.json",fit);save(out/"structural.json",checks);print("DEV",len(d),"models",len(fit["models"]),"thresholds",len(fit["thresholds"]),flush=True)
    else:
      if z.mode=="held" and z.permit!="REMOTE_PREHELD_EXACT_READBACK_GO":raise SystemExit("remote freeze permit required")
      f=read(z.fit);d=groups(m,"held");print("HELD groups done",len(d),flush=True);n=nullgroups(m,"null_held");pred=predictall(d,f);s=scores(pred,d,f);nd,nv=evalnull(n,f["nullfit"]);s["gate7_null"]=nv
      al=aliases(m,f);s["alias"]={"pairs":len(al),"exact_feature_prediction":sum(g["same_predictions"] and g["same_features"] for g in al)}
      for name,o in [("held_groups.json.gz",d),("null_held.json.gz",n),("predictions.json.gz",pred),("null_decisions.json.gz",nd),("aliases.json.gz",al)]:save(out/name,o,True)
      save(out/"summary.json",s);print("HELD",len(d),"gates",[(g["gain"],g["passed"]) for g in s["gates"]],"G6",s["gate6_operating"],"G7",nv,"aliases",s["alias"],flush=True)
if __name__=="__main__":main()
