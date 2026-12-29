#!/usr/bin/env python3
"""S84-A frozen synthetic paired two-channel falsification. Python 3 + NumPy/SciPy/sklearn."""
import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"
import argparse, collections, gzip, hashlib, importlib.util, itertools, json, math, pathlib, sys, warnings, concurrent.futures
import numpy as np
from sklearn.linear_model import LogisticRegression
warnings.filterwarnings("ignore",category=RuntimeWarning)
SHA="84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3"
H=("micro","meso","macro"); ENDS=(96,160,224); W=32; N=256
V=("full","raw","trend","residual"); CH=("x","y")
FAM=("PH_XY","PH_YX","PH_RELAX","PH_NONLINEAR","INST_FEED","INST_GAIN","CONTEXT","NULL")
SEEDS={"dev":840101,"calneg":840201,"held":840901,"nulldev":840311,"nullcal":840411,"nullheld":840991,"alias":841101,"struct":841201,"placebo":841301,"inference":841401}
NNULL={"nulldev":24,"nullcal":48,"nullheld":64}
def digest(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def arrsha(x):return hashlib.sha256(np.asarray(x,dtype="<f8").tobytes()).hexdigest()
def rng(split,i=0,j=0):return np.random.default_rng(np.random.SeedSequence([SEEDS[split],i,j]))
def good(x):return isinstance(x,(int,float,np.number)) and not isinstance(x,(bool,np.bool_)) and np.isfinite(x)
def clean(x):
    if isinstance(x,dict):return {str(k):clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [clean(v) for v in x]
    if isinstance(x,np.ndarray):return clean(x.tolist())
    if isinstance(x,(np.bool_,)):return bool(x)
    if isinstance(x,(np.integer,)):return int(x)
    if isinstance(x,(float,np.floating)):return float(x) if np.isfinite(x) else None
    return x
def save(path,x):
    p=pathlib.Path(path);p.parent.mkdir(parents=True,exist_ok=True)
    b=json.dumps(clean(x),sort_keys=True,separators=(",",":"),allow_nan=False).encode()+b"\n"
    if p.suffix==".gz":
        with p.open("wb") as f:
            with gzip.GzipFile(filename="",mode="wb",fileobj=f,mtime=0,compresslevel=6) as z:z.write(b)
    else:p.write_bytes(b)
def read(path):
    p=pathlib.Path(path)
    with (gzip.open(p,"rt") if p.suffix==".gz" else p.open()) as f:return json.load(f)
def load_mono(path):
    assert digest(path)==SHA
    spec=importlib.util.spec_from_file_location("tlog84a",path);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
    return m
MONO=None
def initialize(path):
    global MONO
    MONO=load_mono(path)
def ar(e,rho):
    x=np.empty(len(e));x[0]=e[0];r=np.broadcast_to(rho,x.shape)
    for t in range(1,len(x)):x[t]=r[t]*x[t-1]+np.sqrt(1-r[t]**2)*e[t]
    return x
def drive(z,start,amp,coef,hold):
    out=np.zeros(len(z))
    for t in range(max(2,start),len(z)):
        q=z[t-2];f=(np.sin(q)*q-.45) if hold else (np.tanh(q)**2-.4)
        out[t]=coef*out[t-1]+amp*f
    return out
def make_null(split,i):
    r=rng(split,i);e=r.normal(size=(2,N));typ=("IID","VAR","OSC")[i%3]
    if typ=="IID":
        x=e[0];y=.3*x+np.sqrt(.91)*e[1]
    elif typ=="VAR":
        a=r.uniform(.2,.55);b=r.uniform(.15,.58);c=r.uniform(.08,.25)
        x=ar(e[0],a);y=ar(e[1],b)+c*np.roll(x,1);y[0]=e[1,0]
    else:
        t=np.arange(N);omega=r.uniform(.16,.38);p,q=r.uniform(0,6.28,size=2)
        x=np.sin(omega*t+p)+.30*e[0];y=.7*np.sin(omega*t+q)+.3*np.sin(1.618*omega*t+p)+.30*e[1]
    pair=np.stack((x,y));return {"id":f"{split}_{i:03d}","family":"NULL","null_type":typ,"onset":None,"observed":pair,"physical":pair,"instrument":np.zeros_like(pair),"truth":dict.fromkeys(H,0)}
def make_group(split,i,fam,rep,alias=False):
    r=rng(split,i,0);r1=rng(split,i,1);r2=rng(split,i,2)
    hold=split in ("held","alias")
    start=((80,148,209) if hold else (72,132,200))[rep%3]
    e=r.normal(size=(2,N));a=r.uniform(.16,.52) if not hold else r.uniform(.25,.65);b=r.uniform(.18,.52)
    x=ar(e[0],a);y=ar(e[1],b)
    base=np.stack((x,y));phy=base.copy();inst=np.zeros_like(base)
    t=np.arange(N);u=np.maximum(0,t-start);after=t>=start
    amp=r1.uniform(.45,.85) if not hold else r1.uniform(.55,1.05);coef=r1.uniform(.42,.68) if not hold else r1.uniform(.55,.8)
    if fam in ("PH_XY","INST_FEED"):
        ev=drive(x,start,amp,coef,hold)
        if fam=="PH_XY":phy[1]=y+ev
        else:inst[1]=ev
    elif fam=="PH_YX":
        phy[0]=x+drive(y,start,amp,coef,hold)
    elif fam=="PH_RELAX":
        rho=r1.uniform(.82,.92) if not hold else r1.uniform(.89,.98)
        phy[1]=ar(e[1],np.where(after,rho,b))
    elif fam=="PH_NONLINEAR":
        z=y.copy()
        for j in range(start,N):
            zz=z[j-1];response=(.84*np.tanh(zz)+.35*np.tanh(zz**3)) if hold else (.95*np.tanh(zz)+.2*np.sin(zz))
            z[j]=response+(.45 if hold else .55)*e[1,j]
        phy[1]=z
    elif fam=="INST_GAIN":
        gain=1+amp*np.minimum(u/(22 if hold else 12),1.4)
        inst[1]=y*(gain-1)+after*.12*np.sin(.03*t)
    elif fam=="CONTEXT":
        # Externally driven common environment, not intrinsic mechanism change.
        context=np.sin(.047*t+r1.uniform(0,6.28))*(1-np.exp(-u/12))*amp*2.5
        phy[0]=x+context;phy[1]=y+context*(1 if i%2 else -1)
    elif fam=="NULL":
        start=None
    noise=.045*r2.normal(size=(2,N));obs=phy+inst+noise
    return {"id":f"{split}_{i:03d}","family":fam,"onset":start,"observed":obs,"physical":phy,"instrument":inst,
            "truth":{h:int(fam.startswith("PH") and start is not None and start<end) for h,end in zip(H,ENDS)}}
def simple(x):
    n=len(x);v=x-np.mean(x);t=np.arange(n,dtype=float);q=n//2;var=np.mean(v*v)
    def ac(k):return np.mean(v[:-k]*v[k:])/var if var>0 else None
    spec=np.abs(np.fft.rfft(v))**2;spec[0]=0
    return {"mean":np.mean(x),"std":np.std(x),"range":np.ptp(x),"end_delta":x[-1]-x[0],
      "slope":((t-t.mean())@v)/np.sum((t-t.mean())**2),"mean_abs_diff":np.mean(abs(np.diff(x))),
      "lag1":ac(1),"lag4":ac(4),"low_power":np.sum(spec[1:max(2,len(spec)//8)])/np.sum(spec) if np.sum(spec)>0 else None,
      "halves_mean_delta":np.mean(x[q:])-np.mean(x[:q]),"halves_var_delta":np.var(x[q:])-np.var(x[:q])}
def corr(a,b):
    x=a-a.mean();y=b-b.mean();d=np.sqrt((x@x)*(y@y));return float(x@y/d) if d>0 else None
def cross(x,y):
    z={"lag0":corr(x,y)}
    for k in (1,4):
        z[f"x_to_y{k}"]=corr(x[:-k],y[k:]);z[f"y_to_x{k}"]=corr(y[:-k],x[k:])
    z["x2_to_y1"]=corr(x[:-1]**2,y[1:]);z["y2_to_x1"]=corr(y[:-1]**2,x[1:])
    return z
def detrend(m,x,w=W,minsup=W):
    d=m.detrend_series(x,np.arange(len(x)),method="causal_rolling_affine",axis_kind="time",axis_unit="s",value_unit="synthetic",order="ordered",min_support=minsup,window=w,expected_step=1,clock_provenance="regular_declared_synthetic")
    return {k:np.asarray(d[k],float) for k in ("raw","trend","residual")},d["fit_source_indices_half_open"],d["available_mask"]
def battery(m,x):
    b=m.s57_qualified_battery(x,backend="f3",order="ordered_time",dt=1.,clock_provenance="regular_declared_synthetic")
    out={}
    for k,v in b["fields"].items():
        sup=v["known_support"]
        sm={q:sup.get(q) for q in ("n_raw","m","tau","vectors","theiler_argument","internal_support","status") if q in sup}
        if isinstance(sup.get("geometry"),dict):sm["geometry"]={q:sup["geometry"].get(q) for q in ("m","tau","theiler","horizon","n_vectors","intersection_count")}
        out[k]={"value":v["value"],"status":v["status"],"kind":v["kind"],"class":v["class"],"support":sm,"typed_contract":v["typed_contract"]}
    assert len(out)==29
    return {"fields":out,"status":b["status"]}
def characterize(g,meso=False):
    m=MONO;p=np.asarray(g["observed"]);g["views"]={}
    dd=[detrend(m,p[i])[0] for i in range(2)]
    g["warmup"]={c:simple(p[i,:W]) for i,c in enumerate(CH)};g["warmup"]["cross"]=cross(*p[:,:W])
    g["decomp_hash"]={c:{k:arrsha(v) for k,v in dd[i].items()} for i,c in enumerate(CH)}
    for h,end in zip(H,ENDS):
        if meso and h!="meso":continue
        row={}
        for v in V:
            start=0 if v=="full" else W
            aa=np.stack([dd[i]["raw" if v=="full" else v][start:end] for i in range(2)])
            assert np.isfinite(aa).all()
            row[v]={"n_acquired_total":2*end,"support":[start,end],"warmup_count":2*W if v!="full" else 0,"cross":cross(*aa)}
            for i,c in enumerate(CH):
                row[v][c]={"simple":simple(aa[i]),"values_sha256":arrsha(aa[i]),**battery(m,aa[i])}
        g["views"][h]=row
    return clean(g)
def _task(spec):
    split,i,fam,rep,meso=spec
    return characterize(make_null(split,i) if split.startswith("null") else make_group(split,i,fam,rep),meso)
def groups(split,pool):
    if split.startswith("null"):spec=[(split,i,"NULL",i,False) for i in range(NNULL[split])]
    else:
        fams=("INST_FEED","INST_GAIN","CONTEXT","NULL") if split=="calneg" else FAM
        spec=[(split,j*12+i,f,i,split=="calneg") for j,f in enumerate(fams) for i in range(12)]
    return list(pool.map(_task,spec,chunksize=2))
def stats(a):
    a=np.asarray([float(x) if good(x) else np.nan for x in a]);valid=np.isfinite(a)
    if not valid.any():return 0.,None
    q=np.quantile(a[valid],[.25,.5,.75]);med=float(q[1]);s=float((q[2]-q[0])/1.349)
    if valid.sum()<max(4,.6*len(a)) or s<=max(1e-8,64*np.spacing(abs(med)+1)):return med,None
    return med,s
def null_score(vals,st):
    a=[abs((vals[k]-med)/sc) for k,(med,sc) in st.items() if good(vals.get(k))]
    return max(a) if a else None
def rank(s,a):return (1+sum(x>=s for x in a if good(x)))/(1+sum(good(x) for x in a)) if good(s) else None
def values(g,h,v,c):return {k:x["value"] for k,x in g["views"][h][v][c]["fields"].items()}
def nullfit(nd,nc):
    out={}
    for h,v,c in itertools.product(H,V,CH):
        key="/".join((h,v,c));keys=list(values(nd[0],h,v,c))
        st={k:s for k in keys for s in [stats([values(x,h,v,c).get(k) for x in nd])] if s[1] is not None}
        out[key]={"stats":st,"cal":[null_score(values(g,h,v,c),st) for g in nc]}
    allcal=list(zip(*(r["cal"] for r in out.values())))
    out["global"]=[max(row) if all(good(x) for x in row) else None for row in allcal]
    return out
def flat(g,h,nf):
    o={}
    for c in (*CH,"cross"):
        for k,z in g["warmup"][c].items():o[f"warm/{c}/s/{k}"]=z
    for v,row in g["views"][h].items():
        for k,z in row["cross"].items():o[f"{v}/cross/s/{k}"]=z
        for c in CH:
            pr=f"{v}/{c}/"
            for k,z in row[c]["simple"].items():o[pr+"s/"+k]=z
            vals=values(g,h,v,c)
            for k,z in vals.items():o[pr+"f/"+k]=z
            st=nf[f"{h}/{v}/{c}"];sc=null_score(vals,st["stats"])
            o[pr+"null_score"]=sc;o[pr+"null_rank"]=rank(sc,st["cal"])
            o[pr+"availability"]=sum(x is not None for x in vals.values())/29
            o[pr+"continuity"]=1.
    return o
def fit_transform(F):
    defs=[];xs=[];logical=collections.defaultdict(list);numeric={}
    for k in sorted(F[0]):
        a=[f.get(k) for f in F]
        if k.endswith("/f/SpectralRegime"):
            cats=sorted(set(x for x in a if isinstance(x,str)))
            for cat in cats:
                logical[k].append(len(xs));xs.append(np.array([int(x==cat) for x in a]));defs.append([k,"cat",cat])
            if any(x is None for x in a) and len(cats):
                logical[k].append(len(xs));xs.append(np.array([int(x is None) for x in a]));defs.append([k,"mask",None])
            continue
        med,scale=stats(a);valid=np.array([good(x) for x in a]);av=np.array([float(x) if good(x) else med for x in a])
        if scale is None and valid.sum()>=max(4,.6*len(a)) and np.ptp(av[valid])>1e-8 and np.max(abs(av[valid]))<=5:
            s=float(np.std(av[valid]));scale=s if s>1e-8 else None
        if scale is not None:
            numeric[k]=len(xs);logical[k].append(len(xs));xs.append(np.clip((av-med)/scale,-10,10));defs.append([k,"numeric",[med,scale]])
        if valid.any() and not valid.all():
            logical[k].append(len(xs));xs.append((~valid).astype(float));defs.append([k,"mask",None])
    return np.asarray(xs,float).T,{"defs":defs,"logical":dict(logical),"numeric":numeric}
def apply_transform(F,tr):
    xs=[]
    for k,kind,arg in tr["defs"]:
        a=[f.get(k) for f in F]
        if kind=="cat":x=[float(v==arg) for v in a]
        elif kind=="mask":x=[float(v is None or (not good(v) and not isinstance(v,str))) for v in a]
        else:
            med,sc=arg;x=[float(np.clip((v-med)/sc,-10,10)) if good(v) else 0. for v in a]
        xs.append(x)
    return np.asarray(xs,float).T
def uq(a):return list(dict.fromkeys(a))
def mapping(m,example):
    fields=sorted(m.V25_BATTERY_NAMES);assert len(fields)==29
    h4={k:["f/"+x for x in v] for k,v in m.V25_BATTERY_CLASSES.items()}
    typed=collections.defaultdict(list)
    for k in fields:
        ctr=example["views"]["meso"]["full"]["x"]["fields"][k]["typed_contract"]
        typed[ctr["shared_source"]].append("f/"+k)
    h8={"C1":["s/range","s/end_delta"],"C2":h4["C1"],"C3":h4["C2"]+["s/halves_mean_delta","s/halves_var_delta"],
        "C4":["s/lag1","s/lag4","s/low_power"]+["f/"+x for x in ("SpectralBeta","SpectralR2","SpectralDimension","SpectralDimensionBruteInfo","SpectralRegime","Hurst","HurstRS_Raw")],
        "C5":h4["C3"]+["f/"+x for x in ("SampleEn","MultifractalDeltaAlpha","SingularityFmax")],
        "C6":["f/MaxLyapunov"],"C7":["null_score","null_rank"],"C8":["availability","continuity"]}
    assert sorted(x[2:] for v in h8.values() for x in v if x.startswith("f/"))==fields
    return {"fields":["f/"+k for k in fields],"H4":h4,"H8":h8,"typed":dict(typed)}
def definitions(F,mp,primary):
    fs=list(F[0]);fields=mp["fields"];simp=lambda v:[k for k in fs if k.startswith(v+"/") and "/s/" in k]
    warm=[k for k in fs if k.startswith("warm/")]
    views={v:[v] for v in V};views["pair"]=["trend","residual"];views["triple"]=["raw","trend","residual"]
    def cols(vs,logical,ch=CH):return [f"{v}/{c}/{k}" for v in vs for c in ch for k in logical]
    def base(vs):return warm+sum((simp(v) for v in vs),[])
    def h8extra(vs):return cols(vs,uq(sum(mp["H8"].values(),[])))
    def spec(c,p=()):return {"columns":uq(c),"products":[list(t) for t in uq(list(p))]}
    out={}
    for name,vs in views.items():
        out[f"{name}/simple"]=spec(base(vs))
        out[f"{name}/29"]=spec(base(vs)+cols(vs,fields))
        out[f"{name}/H8"]=spec(base(vs)+h8extra(vs))
    if not primary:return out
    for name in ("full","triple"):
        vs=views[name];b=base(vs)
        for f in fields:
            out[f"{name}/add/{f[2:]}"]=spec(b+cols(vs,[f]))
            out[f"{name}/drop/{f[2:]}"]=spec(b+cols(vs,[x for x in fields if x!=f]))
        for fam in ("H4","H8","typed"):
            cl=mp[fam];allcols=uq(sum(cl.values(),[]))
            for k,cc in cl.items():
                out[f"{name}/{fam}/add/{k}"]=spec(b+cols(vs,cc))
                out[f"{name}/{fam}/drop/{k}"]=spec(b+cols(vs,[f for f in allcols if f not in cc]))
    # Direction means assigning different observables to two channels, not causation.
    # Use common raw view; nonlinear products in both orientations.
    h8=mp["H8"]; b=base(["raw"]);v="raw"
    for ca,cb in itertools.product(h8,h8):
        for u,w in (("x","y"),("y","x")):
            l=cols([v],h8[ca],(u,));r=cols([v],h8[cb],(w,))
            pr=f"relation/{u}->{w}/{ca}->{cb}"
            out[pr+"/additive"]=spec(b+l+r)
            out[pr+"/products"]=spec(b+l+r,itertools.product(l,r))
    joint=[]
    for a,bcl in (("C1","C4"),("C3","C5")):
        for u,w in (("x","y"),("y","x")):joint.extend(itertools.product(cols([v],h8[a],(u,)),cols([v],h8[bcl],(w,))))
    b=base(["raw"])+h8extra(["raw"])
    out["H8/pairjoint/additive"]=spec(b);out["H8/pairjoint/products"]=spec(b,joint)
    # Same partition sizes, categorical field held C4; no category products.
    h4=mp["H4"];cat="f/SpectralRegime";num=[k for k in fields if k!=cat];b=base(["raw"])+cols(["raw"],fields)
    for j in range(13):
        if j==0:cl=h4
        else:
            p=list(rng("placebo",j).permutation(num));cl={};start=0
            for k,vv in h4.items():
                count=len(vv)-int(cat in vv);cl[k]=p[start:start+count]+([cat] if cat in vv else []);start+=count
        prod=[]
        for vv in cl.values():prod.extend(itertools.product(cols(["raw"],vv,("x",)),cols(["raw"],vv,("y",))))
        out[f"partition/{j:02d}/products"]=spec(b,prod)
    out["partition/additive"]=spec(b)
    return out
def design(X,tr,s):
    logical=tr["logical"];num=tr["numeric"];idx=uq(sum((logical.get(k,[]) for k in s["columns"]),[]))
    prods=uq([(num[a],num[b]) for a,b in s["products"] if a in num and b in num])
    Z=X[:,idx]
    if prods:Z=np.column_stack([Z]+[np.clip(X[:,a]*X[:,b],-10,10) for a,b in prods])
    return Z,idx,prods
def fit_model(X,y,tr,s):
    Z,idx,p=design(X,tr,s)
    assert len(set(y))==2
    if len(idx)+len(p)==0:return {"idx":[],"products":[],"beta":[],"intercept":math.log(np.mean(y)/(1-np.mean(y)))}
    mod=LogisticRegression(C=.3,solver="lbfgs",max_iter=500,tol=1e-9).fit(Z,y)
    assert mod.n_iter_[0]<500
    return {"idx":idx,"products":p,"beta":mod.coef_[0],"intercept":mod.intercept_[0]}
def predict(X,mod):
    Z=X[:,mod["idx"]]
    if mod["products"]:Z=np.column_stack([Z]+[np.clip(X[:,a]*X[:,b],-10,10) for a,b in mod["products"]])
    return 1/(1+np.exp(-np.clip(mod["intercept"]+Z@np.asarray(mod["beta"]),-700,700)))
def fits(dev,nd,nc,neg,m):
    nf=nullfit(nd,nc);mp=mapping(m,dev[0]);fit={"nullfit":nf,"mapping":mp,"transforms":{},"models":{},"specs":{},"thresholds":{}}
    for h in H:
        F=[flat(g,h,nf) for g in dev];X,tr=fit_transform(F);fit["transforms"][h]=tr
        for t in H:
            defs=definitions(F,mp,(h,t)==("meso","meso"));y=[g["truth"][t] for g in dev]
            for name,s in defs.items():
                key=f"{h}/{t}/{name}";fit["models"][key]=fit_model(X,y,tr,s);fit["specs"][key]=s
        if h=="meso":
            Xn=apply_transform([flat(g,h,nf) for g in neg],tr)
            for key,model in fit["models"].items():
                if key.startswith("meso/meso/"):
                    p=sorted(predict(Xn,model));k=math.ceil(.9*(len(p)+1));fit["thresholds"][key]={"threshold":p[k-1],"rank":k,"scores":p}
    return clean(fit)
def predictions(groups,fit,meso=False):
    out=[{k:g[k] for k in ("id","family","onset","truth")} for g in groups]
    for p in out:p["predictions"]={}
    for h in H:
        if meso and h!="meso":continue
        X=apply_transform([flat(g,h,fit["nullfit"]) for g in groups],fit["transforms"][h])
        for key,model in fit["models"].items():
            if key.startswith(h+"/") and (not meso or key.startswith("meso/meso/")):
                for d,v in zip(out,predict(X,model)):d["predictions"][key]=v
    return clean(out)
def wilson(k,n):
    if not n:return None
    p=k/n;z=1.959963984540054
    return float((p+z*z/(2*n)+z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)))/(1+z*z/n))
def null_results(d,nf):
    rows=[]
    for g in d:
        scores={}
        for h,v,c in itertools.product(H,V,CH):
            k="/".join((h,v,c));r=nf[k];scores[k]=null_score(values(g,h,v,c),r["stats"])
        s=max(scores.values()) if all(good(x) for x in scores.values()) else None
        rows.append({"id":g["id"],"type":g["null_type"],"score":s,"p":rank(s,nf["global"]),"cell_scores":scores})
    n=sum(good(r["p"]) for r in rows);k=sum(r["p"]<=.05 for r in rows if good(r["p"]));u=wilson(k,n)
    return clean(rows),{"n":n,"false_alerts":k,"wilson_upper":u,"coverage":n/len(rows),"passed":u is not None and u<=.10 and n/len(rows)>=.90}
def paired(d,i):
    a=np.asarray(d);n=len(a);r=rng("inference",i);bs=a[r.integers(n,size=(5000,n))].mean(axis=1)
    sg=r.choice([-1,1],size=(9999,n));p=(1+np.count_nonzero((sg@a)/n>=a.mean()))/10000
    return {"n":n,"gain":float(a.mean()),"ci95":np.quantile(bs,[.025,.975]).tolist(),"p":p}
def score(rows,fit,nres):
    fam=np.array([g["family"] for g in rows]);allmask=np.ones(len(rows),bool);Y={h:np.array([g["truth"][h] for g in rows]) for h in H}
    p={k:np.array([g["predictions"][k] for g in rows]) for k in fit["models"]};tab={}
    for k,pr in p.items():
        h,t,*_=k.split("/");y=Y[t];loss=(y-pr)**2
        masks={"all":allmask,"positive":y==1,"negative":y==0,**{f:fam==f for f in FAM}}
        if H.index(h)<H.index(t):masks["at_risk"]=Y[h]==0
        table={}
        for s,mask in masks.items():
            d={"n":mask.sum(),"Brier":float(loss[mask].mean()) if mask.any() else None}
            if k in fit["thresholds"]:
                z=pr>fit["thresholds"][k]["threshold"];tp=int((z&mask&(y==1)).sum());fp=int((z&mask&(y==0)).sum());npos=int((mask&(y==1)).sum());nneg=int((mask&(y==0)).sum())
                d.update({"TP":tp,"FP":fp,"positive_n":npos,"negative_n":nneg,"TPR":tp/npos if npos else None,"FPR":fp/nneg if nneg else None,"FPR_wilson_upper":wilson(fp,nneg)})
            table[s]=d
        tab[k]=table
    M="meso/meso/";A="micro/macro/"
    comparisons=[(M+"full/simple",M+"full/29",allmask),(M+"full/29",M+"triple/29",allmask),(M+"triple/29",M+"triple/H8",allmask),(A+"full/29",A+"pair/29",allmask),(A+"full/simple",A+"triple/H8",Y["micro"]==0)]
    gates=[]
    for i,(a,b,mask) in enumerate(comparisons,1):
        t=a.split("/")[1];y=Y[t];z=paired(((y-p[a])**2-(y-p[b])**2)[mask],i);z.update({"comparator":a,"candidate":b,"margin":.01,"coverage":1.});gates.append(z)
    q=0
    for j,i in enumerate(sorted(range(5),key=lambda i:gates[i]["p"])):
        r=gates[i];q=max(q,min(1.,r["p"]*(5-j)));r["holm"]=q;r["passed"]=bool(q<=.05 and r["gain"]>=.01 and r["ci95"][0]>0)
    raw=tab[M+"full/simple"]["all"];tr=tab[M+"triple/29"]["all"]
    g7={"triple_TPR":tr["TPR"],"raw_TPR":raw["TPR"],"triple_FP":tr["FP"],"triple_FPR_wilson_upper":tr["FPR_wilson_upper"]}
    g7["passed"]=bool(g7["triple_FPR_wilson_upper"]<=.20 and g7["triple_TPR"]>=g7["raw_TPR"]-.05)
    return clean({"model_scores":tab,"gates":gates+[nres,g7]})
def aliases(m,fit):
    out=[]
    for i in range(12):
        a=make_group("alias",i,"PH_XY",i%2);b=make_group("alias",i,"INST_FEED",i%2)
        assert np.array_equal(a["observed"],b["observed"])
        ca=characterize(a,True);cb=characterize(b,True)
        assert ca["views"]==cb["views"] and ca["warmup"]==cb["warmup"]
        pp=predictions([ca,cb],fit,True);assert pp[0]["predictions"]==pp[1]["predictions"]
        out.append({"id":a["id"],"truth_a":a["truth"],"truth_b":b["truth"],"observed":a["observed"],"observed_sha256":arrsha(a["observed"]),"same_features":True,"same_predictions":True,"predictions":pp[0]["predictions"]})
    return clean(out)
def startup_control(m,split,n=256):
    # IID independent groups, independent from all 29-field benchmark groups.
    rows=[]
    for i in range(n):
        x=rng(split,i,88).normal(size=96);a,bb,mask=detrend(m,x,w=64,minsup=16)
        assert bb[16]==[0,16] and bb[64]==[0,64]
        rows.append([float(a["residual"][16]),float(a["residual"][64])])
    a=np.asarray(rows);theory=[(k+1)*(k+2)/(k*(k-1)) for k in (16,64)]
    return {"split":split,"n_independent":n,"rows":rows,"variance_unbiased":a.var(axis=0,ddof=1),"second_moment":(a*a).mean(axis=0),"expected_variance":theory,"expected_ratio":theory[0]/theory[1]}
def structural(m):
    rows=[]
    for i in range(6):
        x=rng("struct",i).normal(size=N)+.015*np.arange(N);a,bnd,mask=detrend(m,x);b,_,_=detrend(m,x[:ENDS[1]])
        assert all(np.array_equal(a[k][:ENDS[1]],b[k],equal_nan=True) for k in a)
        assert all(s==[j-W,j] for j,s in enumerate(bnd) if j>=W)
        assert np.allclose((a["trend"]+a["residual"])[W:],x[W:],rtol=1e-14,atol=1e-14)
        u=x.copy();g=64+i*20;u[g]=np.nan;d,_,mm=detrend(m,u)
        assert np.isnan(d["residual"][g:g+W+1]).all() and np.isfinite(d["residual"][g+W+1:]).all()
        rows.append({"id":i,"gap":g,"prefix_exact":True,"gap_mask_preserved":True,"fit_uses_prior_only":True,"max_recomposition_error":np.max(abs((a["trend"]+a["residual"]-x)[W:]))})
    return clean(rows)
def main():
    pa=argparse.ArgumentParser();pa.add_argument("phase",choices=["dev","held"]);pa.add_argument("--mono",required=True);pa.add_argument("--out",required=True);pa.add_argument("--fit-dir");pa.add_argument("--jobs",type=int,default=2);args=pa.parse_args();out=pathlib.Path(args.out);out.mkdir(parents=True,exist_ok=True)
    initialize(args.mono);m=MONO
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.jobs,initializer=initialize,initargs=(str(pathlib.Path(args.mono).resolve()),)) as pool:
        if args.phase=="dev":
            allg={}
            for split in ("dev","nulldev","nullcal","calneg"):
                allg[split]=groups(split,pool);save(out/f"{split}_groups.json.gz",allg[split]);print(split,len(allg[split]),flush=True)
            save(out/"fit.json.gz",fits(*(allg[k] for k in ("dev","nulldev","nullcal","calneg")),m));save(out/"structural.json",structural(m))
            save(out/"startup_control.json",startup_control(m,"struct"));save(out/"environment.json",{"python":sys.version,"numpy":np.__version__,"sklearn":__import__("sklearn").__version__,"scipy":__import__("scipy").__version__,"monolith_sha256":SHA})
        else:
            assert args.fit_dir
            fit=read(pathlib.Path(args.fit_dir)/"fit.json.gz")
            d=groups("held",pool);save(out/"held_groups.json.gz",d);print("held groups",len(d),flush=True)
            nd=groups("nullheld",pool);save(out/"nullheld_groups.json.gz",nd);print("nullheld",len(nd),flush=True)
            nr,ns=null_results(nd,fit["nullfit"]);save(out/"null_decisions.json.gz",nr)
            p=predictions(d,fit);save(out/"predictions.json.gz",p);save(out/"scores.json.gz",score(p,fit,ns));save(out/"aliases.json.gz",aliases(m,fit));save(out/"startup_control.json",startup_control(m,"nullheld"))
            print("models",len(fit["models"]),"gates",sum(x["passed"] for x in read(out/"scores.json.gz")["gates"]),flush=True)
if __name__=="__main__":main()
