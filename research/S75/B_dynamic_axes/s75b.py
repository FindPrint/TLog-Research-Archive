#!/usr/bin/env python3
"""S75-B: prospective mixed synthetic observation bank, separate from TLog."""
from __future__ import annotations
import os
for key in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[key]="1"
import argparse, hashlib, itertools, json, math, pathlib, warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import monolith as tlog

HERE=pathlib.Path(__file__).resolve().parent
P=json.loads((HERE/"protocol.json").read_text())
NAMES=list(tlog.V25_BATTERY_NAMES)
W=P["windows"]; H=P["horizons"]
LABELS=P["mechanism_bits"]
GROUPS=[list(v) for v in tlog.V25_BATTERY_CLASSES.values()]
STATUSES=["AVAILABLE_POINT","AVAILABLE_ZERO","AVAILABLE_CATEGORY","NON_ESTIMABLE","REFUSED_PREFLIGHT"]
def digest(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def clean(x):
    if isinstance(x,dict):return {str(k):clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [clean(v) for v in x]
    if isinstance(x,np.ndarray):return clean(x.tolist())
    if isinstance(x,np.generic):return clean(x.item())
    if isinstance(x,float) and not math.isfinite(x):return None
    return x
def save(name,obj):
    p=HERE/name; p.write_text(json.dumps(clean(obj),sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(",",":"))+"\n")
def load(name):return json.loads((HERE/name).read_text())
def ar(rng,phi,n):
    x=np.empty(n);x[0]=rng.normal()
    for i in range(1,n):x[i]=phi*x[i-1]+math.sqrt(1-phi*phi)*rng.normal()
    return x
def generate(split,gid):
    ns=P["namespaces"][split]; rng=np.random.default_rng([ns,gid])
    n=544
    if split=="REF":
        phi=.3 if gid<16 else .8
        return dict(split=split,gid=gid,quality="clean",resolution=None,phi=phi,y=ar(rng,phi,n),bits=None,targets=None)
    # Full 2^6 factorial in each independent split. All quality, jump times, phase/noise are independent of label order.
    bits=np.array(list(itertools.product([0,1],repeat=6))[gid],int)
    quality=P["quality_profiles"][np.random.default_rng([ns,99999]).permutation(64)[gid]//16]
    t=np.arange(n,dtype=float)
    walk=np.cumsum(rng.normal(scale=.10,size=n))
    confinement=walk if bits[0] else 1.5-abs((walk+1.5)%6-3)
    rough=ar(rng,.12 if bits[1] else .94,n)
    slow=ar(rng,.975 if bits[3] else .55,n)
    k=3 if bits[4] else 1
    omega=np.array([.133,.217*math.sqrt(2),.091*math.sqrt(3)])[:k]
    phases=rng.uniform(0,2*np.pi,k)
    modes=np.cos(t[:,None]*omega+phases).sum(axis=1)/math.sqrt(k)
    logistic=np.empty(n);s=rng.uniform(.1,.9);r=4.0 if bits[5] else 3.2
    for _ in range(300):s=r*s*(1-s)
    for i in range(n):
        s=r*s*(1-s);logistic[i]=s
    # Scheduled event with weak stochastic precursor, not use future samples to compute it.
    event=int(rng.choice([280,336,440])); amp=rng.choice([-1,1])*rng.uniform(.8,1.2)
    build=np.clip((t-(event-100))/100,0,1)
    pre=(.65 if bits[2] else .25)*amp*build
    switched=amp*(t>=event)*bits[2]
    base=.65*confinement+.55*rough+.55*slow+.45*modes+1.3*(logistic-.5)
    y=base+.25*rough*slow+.30*confinement*(logistic-.5)+pre+switched+rng.normal(0,.08,n)
    resolution=None
    if quality=="quantized":
        resolution=.25;y=np.round(y/resolution)*resolution
    elif quality=="gapped":
        a=int(rng.integers(210,243));y[a:a+5]=np.nan
    elif quality=="noisy": y=y+rng.normal(0,.9,n)
    targets=[]
    for h in H:
        q=bits.copy();q[2]=int(bool(bits[2]) and event<256+h);targets.append(q.tolist())
    return dict(split=split,gid=gid,quality=quality,resolution=resolution,y=y,bits=bits,event=event,targets=targets,
                latent_spec={"reflection_bound":1.5 if not bits[0] else None,"rough_phi":.12 if bits[1] else .94,
                "slow_phi":.975 if bits[3] else .55,"mode_count":k,"logistic_r":r})
def simple(x):
    finite=x[np.isfinite(x)]
    if len(finite)<4:return [None]*13+[len(finite)/len(x)]
    a=np.isfinite(x[:-1]) & np.isfinite(x[1:]);d=x[1:][a]-x[:-1][a]
    ac=float(np.corrcoef(x[:-1][a],x[1:][a])[0,1]) if a.sum()>2 else None
    med=float(np.median(finite));mad=float(np.median(np.abs(finite-med)))
    arr=[]
    for q in np.array_split(x,2):
        z=q[np.isfinite(q)];arr.append(float(np.mean(z)) if len(z) else None)
    return [float(np.mean(finite)),float(np.std(finite)),med,mad,float(np.ptp(finite)),float(np.quantile(finite,.1)),
            float(np.quantile(finite,.9)),float(np.std(d)) if len(d) else None,ac,
            float(np.mean(abs(d))) if len(d) else None,float(finite[-1]-finite[0]),
            arr[1]-arr[0] if None not in arr else None,float(np.mean(finite>0)),len(finite)/len(x)]
SIMPLE_NAMES=["mean","std","median","mad","range","q10","q90","diff_std","lag1","diff_abs","net_change","half_level_shift","positive_fraction","finite_fraction"]
def bank_one(spec):
    split,gid=spec;r=generate(split,gid);y=r.pop("y");views=[]
    for w in W:
        x=y[256-w:256]
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            b=tlog.s57_qualified_battery(x,backend="native",resolution=r["resolution"],
                 order="ordered_time",dt=1.0,clock_provenance="synthetic exact integer slots")
        assert list(b["fields"])==NAMES or set(b["fields"])==set(NAMES)
        vals=b["fields"]; quality=(b["status"]=="AVAILABLE_DESCRIPTIVE" and r["quality"]!="noisy")
        # This is one prespecified qualification policy and not proof of identifiability; noisy instrument calibration is known.
        views.append(dict(w=w,simple=simple(x),qualified=b,quality_pass=quality,
                warnings=sorted(set(str(v.message) for v in caught)),cutoff=256))
    r["observed"]=y[:256];r["views"]=views
    return clean(r)
def bank(split,workers):
    specs=[(split,i) for i in range(P["groups"][split])]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        rows=list(ex.map(bank_one,specs,chunksize=1))
    assert len(rows)==len(specs)
    save(split+".json",rows)
    return rows
def raw_feature(view,name,cat):
    f=view["qualified"]["fields"][name];v=f["value"]
    if f["kind"]=="categorical":
        return [float(v==c) for c in cat]+[float(v is None)]
    return [v,float(v is None)]
def ref_rank(v,pool):
    if v is None or not pool:return None
    a=np.array(pool);return float((np.sum(a<v)+.5*np.sum(a==v)+.5)/(len(a)+1))
def support_cols(f):
    k=f["known_support"]
    if not isinstance(k,dict):k={}
    def num(keys):
        for key in keys:
            q=k.get(key)
            if isinstance(q,(int,float)) and np.isfinite(q):return q
        return None
    return [float(f["status"]==s) for s in STATUSES]+[num(("n_used","n_observations","n_raw")),num(("vectors","n_vectors","n_embedded")),num(("m","m_embed")),num(("tau",)),float(f.get("support_qualification") in ("AVAILABLE_LOCAL_DESCRIPTIVE","AVAILABLE_POINT"))]
def feature_row(view,spec):
    vals=list(view["simple"]);keys=["S:"+n for n in SIMPLE_NAMES]
    blocks={}
    for n in NAMES:
        f=view["qualified"]["fields"][n]
        cols=raw_feature(view,n,spec["categories"])
        idx=list(range(len(vals),len(vals)+len(cols)))
        blocks[n]=idx;vals+=cols;keys += [f"RAW:{n}:{i}" for i in range(len(cols))]
    ranks=[]
    for n in NAMES:
        f=view["qualified"]["fields"][n]
        if f["kind"]!="numeric":continue
        for phi in [".3",".8"]:
            pool=spec["refs"][phi].get(n,[])
            ranks.append(len(vals));vals.append(ref_rank(f["value"],pool));keys.append(f"C7:{n}:{phi}")
    quality=[]
    for n in NAMES:
        f=view["qualified"]["fields"][n]
        cols=support_cols(f)
        quality+=list(range(len(vals),len(vals)+len(cols)));vals+=cols;keys += [f"C8:{n}:{i}" for i in range(len(cols))]
    quality.append(len(vals));vals.append(float(view["quality_pass"]));keys.append("C8:input_pass")
    return vals,keys,blocks,ranks,quality
def preprocess_fit(X):
    X=np.array([[float(v) if v is not None else np.nan for v in r] for r in X])
    center=[];scale=[];active=[]
    for col in X.T:
        z=col[np.isfinite(col)]
        if len(z)==0:center.append(0.);scale.append(1.);active.append(False);continue
        med=float(np.median(z));mx=max(1.,float(np.max(abs(z))));sd=float(np.std(z));floor=max(64*np.spacing(mx),1e-10*mx)
        center.append(med);scale.append(sd if sd>floor else 1.);active.append(bool(sd>floor))
    return dict(center=center,scale=scale,active=active)
def transform(X,pp):
    X=np.array([[float(v) if v is not None else np.nan for v in r] for r in X])
    c=np.array(pp["center"]);s=np.array(pp["scale"]);a=np.array(pp["active"])
    out=np.where(np.isfinite(X),(X-c)/s,0.);out[:,~a]=0.
    # Prevent numerical blowups on held values outside DEV support: fixed cap, not claimed physical.
    return np.clip(out,-12,12)
def fit_ridge(X,Y,idx,wts,reg):
    x=X[:,idx]*np.array(wts);mean=x.mean(axis=0);ybar=Y.mean(axis=0);xc=x-mean
    # Solve in dual because features may exceed number of groups. One fit covers 18 target columns.
    dual=np.linalg.solve(xc@xc.T+reg*np.eye(len(xc)),Y-ybar)
    coef=xc.T@dual
    return dict(idx=idx,weights=wts,coef=coef,intercept=ybar-mean@coef)
def predict(X,f):
    return np.clip((X[:,f["idx"]]*np.array(f["weights"]))@np.array(f["coef"])+np.array(f["intercept"]),1e-6,1-1e-6)
def mode_specs(blocks,ranks,quality,rng):
    s=list(range(len(SIMPLE_NAMES)));raw=sum([blocks[n] for n in NAMES],[])
    modes={"SIMPLE":(s,[1.]*len(s)),"RAW29":(s+raw,[1.]*(len(s)+len(raw))),
           "C7":(s+raw+ranks,[1.]*(len(s)+len(raw)+len(ranks))),
           "C8":(s+raw+quality,[1.]*(len(s)+len(raw)+len(quality))),
           "H8":(s+raw+ranks+quality,[1.]*(len(s)+len(raw)+len(ranks)+len(quality)))}
    for n in NAMES:
        idx=s+blocks[n];modes["FIELD_"+n]=(idx,[1.]*len(idx))
    for i,g in enumerate(GROUPS):
        rr=sum([blocks[n] for n in g],[]);modes["H7_CLASS_"+str([2,3,5,6][i])]=(s+rr,[1.]*(len(s)+len(rr)))
        keep=[j for j in raw if j not in rr];modes["H7_DROP_"+str([2,3,5,6][i])]=(s+keep,[1.]*(len(s)+len(keep)))
    def weighted(groups):
        idx=s.copy();ws=[1.]*len(s)
        for g in groups:
            cols=sum([blocks[str(n)] for n in g],[]);idx+=cols
            # Same 29 field columns; equal total penalty scaling by count, normalized to preserve sum of squared weights.
            ws += [math.sqrt(len(raw)/(len(groups)*len(cols)))]*len(cols)
        return idx,ws
    modes["H7_GROUP"]=weighted(GROUPS)
    sizes=np.cumsum([len(g) for g in GROUPS])[:-1]
    for i in range(P["pseudo_partitions"]):modes[f"PSEUDO_{i:02}"]=weighted(np.split(rng.permutation(NAMES),sizes))
    return modes
def fit(dev,refs):
    fit={"protocol_sha":digest(HERE/"protocol.json"),"script_sha":digest(HERE/"s75b.py"),"source_sha":digest(HERE/"monolith.py"),"windows":{}}
    for wi,w in enumerate(W):
        cats=sorted({v["views"][wi]["qualified"]["fields"]["SpectralRegime"]["value"] for v in dev if v["views"][wi]["qualified"]["fields"]["SpectralRegime"]["value"] is not None})
        pools={}
        for phi,sel in [(".3",.3),(".8",.8)]:
            pools[phi]={n:sorted([r["views"][wi]["qualified"]["fields"][n]["value"] for r in refs if r["phi"]==sel and r["views"][wi]["qualified"]["fields"][n]["kind"]=="numeric" and r["views"][wi]["qualified"]["fields"][n]["value"] is not None]) for n in NAMES}
        fs=dict(categories=cats,refs=pools)
        rows=[]
        for r in dev:
            vals,keys,blocks,ranks,quality=feature_row(r["views"][wi],fs);rows.append(vals)
        pp=preprocess_fit(rows);X=transform(rows,pp);Y=np.array([r["targets"] for r in dev]).reshape(len(dev),-1)
        modes=mode_specs(blocks,ranks,quality,np.random.default_rng([7510021,121,w]))
        fits={k:fit_ridge(X,Y,idx,ws,P["ridge_lambda"]) for k,(idx,ws) in modes.items()}
        fit["windows"][str(w)]=dict(spec=fs,keys=keys,pp=pp,fits=fits)
    save("fit.json",fit)
    return fit
def eval_bank(rows,fit):
    out={}
    for wi,w in enumerate(W):
        q=fit["windows"][str(w)];xx=[]
        for r in rows:
            vals,keys,*_=feature_row(r["views"][wi],q["spec"])
            assert keys==q["keys"];xx.append(vals)
        X=transform(xx,q["pp"])
        out[str(w)]={k:predict(X,f).reshape(len(rows),len(H),len(LABELS)) for k,f in q["fits"].items()}
    return out
def paired(d,seed):
    d=np.array(d);rng=np.random.default_rng(seed)
    boots=np.mean(d[rng.integers(0,len(d),(4000,len(d)))],axis=1)
    obs=float(np.mean(d));perm=np.mean(rng.choice([-1,1],(19999,len(d)))*d,axis=1)
    return dict(gain=obs,ci95=np.quantile(boots,[.025,.975]),p=(1+int(np.sum(perm>=obs)))/20000,n=len(d))
def score(rows,preds):
    truth=np.array([r["targets"] for r in rows]);summary={}
    for wi,w in enumerate(W):
        p=preds[str(w)];summary[str(w)]={}
        for name,z in p.items():
            e=(z-truth)**2;er=(z>=.5)!=truth
            summary[str(w)][name]={"brier_by_horizon_axis":e.mean(axis=0),"errors_by_horizon_axis":er.sum(axis=0),"brier_by_horizon":e.mean(axis=(0,2)),"group_errors":er.sum(axis=(1,2))}
    # Prespecified orientation, group-level paired blocks.
    q=preds["128"];t=truth[:,1,:];loss={k:((v[:,1,:]-t)**2).mean(axis=1) for k,v in q.items()}
    gates=[]
    for i,(left,right,min_gain) in enumerate([("SIMPLE","RAW29",.01),("RAW29","H7_GROUP",.005),("RAW29","H8",.01)]):
        g=paired(loss[left]-loss[right],7510030+i);g.update(left=left,right=right,min_gain=min_gain);gates.append(g)
    # Both policies make predictions with identical H8 fit. At matched coverage, compare H8 metrology gating to confidence selection.
    qual=np.array([r["views"][1]["quality_pass"] for r in rows],bool);n=int(qual.sum())
    confidence=np.mean(np.abs(q["H8"][:,1,:]-.5),axis=1)
    order=np.argsort(-confidence,kind="stable");sel=np.zeros(len(rows),bool);sel[order[:n]]=True
    a=loss["H8"];lossdiff=(np.where(sel,a,0)-np.where(qual,a,0))*len(rows)/max(n,1)
    err=np.mean((q["H8"][:,1,:]>=.5)!=t,axis=1)
    g=paired(lossdiff,7510033);g.update(left="confidence_at_same_coverage",right="metrology_gate",min_gain=.01,coverage=n/len(rows),risk_confidence=float(err[sel].mean()) if n else None,risk_metrology=float(err[qual].mean()) if n else None)
    gates.append(g)
    order=sorted(range(4),key=lambda i:gates[i]["p"]);prev=0
    for rank,i in enumerate(order):
        prev=max(prev,min(1,(4-rank)*gates[i]["p"]));gates[i]["holm_p"]=prev
    for i,g in enumerate(gates):
        g["pass"]=bool(g["gain"]>=g["min_gain"] and g["ci95"][0]>0 and g["holm_p"]<=.05 and (i!=3 or (g["coverage"]>=.5 and g["risk_metrology"]<=g["risk_confidence"])))
    strata={}
    for quality in P["quality_profiles"]:
        ix=np.array([r["quality"]==quality for r in rows]);strata[quality]={"n":int(ix.sum()),"brier":{k:float(v[ix].mean()) for k,v in loss.items()},"coverage":float(qual[ix].mean())}
    null_support={}
    for wi,w in enumerate(W):
        null_support[str(w)]={n:{s:sum(r["views"][wi]["qualified"]["fields"][n]["status"]==s for r in rows) for s in STATUSES} for n in NAMES}
    pseudo=[k for k in loss if k.startswith("PSEUDO_")]
    return dict(scores=summary,gates=gates,quality_strata=strata,field_status_counts=null_support,pseudo_equal_or_better=sum(loss[k].mean()<=loss["H7_GROUP"].mean() for k in pseudo),n_pseudo=len(pseudo),primary_means={k:float(v.mean()) for k,v in loss.items()})
def verify_source():
    assert digest(HERE/"monolith.py")==P["source_sha256"]
def main():
    p=argparse.ArgumentParser();p.add_argument("phase",choices=["dev","held","replay","refit"]);p.add_argument("--workers",type=int,default=3);p.add_argument("--token");a=p.parse_args();verify_source()
    if a.phase=="dev":
        assert not (HERE/"HELD.json").exists()
        d=bank("DEV",a.workers);r=bank("REF",a.workers);fit(d,r)
    if a.phase=="held":
        assert a.token==digest(HERE/"fit.json"),"Require confirmed frozen fit SHA"
        f=load("fit.json");assert f["protocol_sha"]==digest(HERE/"protocol.json") and f["script_sha"]==digest(HERE/"s75b.py")
        rows=bank("HELD",a.workers);preds=eval_bank(rows,f);save("predictions.json",preds);save("results.json",score(rows,preds))
    if a.phase=="replay":
        assert a.token==digest(HERE/"fit.json")
        specs=[(s,i) for s in ["DEV","HELD"] for i in [0,7,23,59]]
        with ProcessPoolExecutor(max_workers=a.workers) as ex:re=list(ex.map(bank_one,specs))
        banks={s:load(s+".json") for s in ["DEV","HELD"]}
        equal=[q==banks[s][i] for q,(s,i) in zip(re,specs)]
        assert all(equal),equal
        rows=banks["HELD"];preds=eval_bank(rows,load("fit.json"));assert clean(preds)==load("predictions.json");assert clean(score(rows,preds))==load("results.json")
        save("replay.json",dict(group_replays=len(equal),battery_replays=3*len(equal),exact=all(equal),predictions_exact=True,results_exact=True))
    if a.phase=="refit":
        before=(HERE/"fit.json").read_bytes();fit(load("DEV.json"),load("REF.json"));assert (HERE/"fit.json").read_bytes()==before
        save("dev_refit.json",{"fit_sha":digest(HERE/"fit.json"),"exact":True,"held_used":False})
if __name__=="__main__":main()
