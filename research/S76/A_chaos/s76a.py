import os
for key in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):os.environ[key]="1"
import argparse,hashlib,json,math,pathlib,warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import monolith as tlog
HERE=pathlib.Path(__file__).resolve().parent
P=json.loads((HERE/"protocol.json").read_text())
NAMES=list(tlog.V25_BATTERY_NAMES); GROUPS=[list(v) for v in tlog.V25_BATTERY_CLASSES.values()]
W=P["windows"];H=P["horizons"];SENSORS=P["sensor_views"];CUTOFF=P["cutoff"]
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
    (HERE/name).write_text(json.dumps(clean(obj),sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(",",":"))+"\n")
def load(name):return json.loads((HERE/name).read_text())
def ar(rng,phi,n):
    x=np.empty(n);x[0]=rng.normal()
    for i in range(1,n):x[i]=phi*x[i-1]+math.sqrt(1-phi*phi)*rng.normal()
    return x
def generate(split,gid):
    ns=P["namespaces"][split];rng=np.random.default_rng([ns,gid]);n=544;t=np.arange(n,dtype=float)
    if split=="REF":
        fam=P["ref_families"][gid//8];x=ar(rng,.7,n) if gid<8 else np.sqrt(2)*np.cos(rng.uniform(0,2*np.pi)+rng.uniform(.09,.33)*t)
        truth=None;lexp=None;future=None;parameters={};direct=None
    else:
        fam=P["mechanisms_"+split][gid//8];truth=int(gid//8<2);future=None;lexp=None;direct=None
        if fam.startswith("skew"):
            p=rng.uniform(.30,.45) if fam=="skew_left" else rng.uniform(.55,.70)
            s=rng.uniform(.015,.985);x=np.empty(n);logs=np.empty(n)
            for i in range(n):
                x[i]=s;logs[i]=-math.log(p if s<p else 1-p);s=s/p if s<p else (1-s)/(1-p)
            assert np.all((x>=0)&(x<=1));x=(x-.5)*math.sqrt(12)
            lexp=-p*math.log(p)-(1-p)*math.log(1-p);parameters={"p":p}
            future=[float(logs[CUTOFF:CUTOFF+h].sum()/h) for h in H]
        elif fam=="beta_map":
            beta=rng.uniform(1.5,1.9);s=rng.uniform();x=np.empty(n)
            for i in range(n):x[i]=s;s=(beta*s)%1
            x=(x-.5)*math.sqrt(12);lexp=math.log(beta);future=[lexp]*len(H);parameters={"beta":beta}
        elif fam=="chebyshev3":
            s=math.cos(rng.uniform(0,np.pi));x=np.empty(n);logs=np.empty(n)
            for i in range(n):
                x[i]=s;logs[i]=math.log(max(abs(12*s*s-3),np.finfo(float).tiny));s=4*s**3-3*s
                if abs(s)>1+1e-12:raise ValueError("Chebyshev numerical escape")
                s=min(1.,max(-1.,s))
            x*=math.sqrt(2);lexp=math.log(3);parameters={"T3":True}
            future=[float(logs[CUTOFF:CUTOFF+h].sum()/h) for h in H]
        elif fam.startswith("rotation"):
            phase=rng.uniform(0,2*np.pi);omega=rng.uniform(.09,.33) if split=="DEV" else rng.uniform(.35,.7)
            x=np.sqrt(2)*np.cos(phase+omega*t)
            if split=="HELD":
                omega2=rng.uniform(.075,.19);phase2=rng.uniform(0,2*np.pi)
                x=(x+0.6*np.sqrt(2)*np.cos(phase2+omega2*t))/math.sqrt(1+.36)
            parameters={"phase":phase,"omega":omega};lexp=0.;future=[0.]*len(H)
        elif fam.startswith("nonnormal"):
            a=rng.uniform(.982,.989) if split=="DEV" else rng.uniform(.988,.994);b=rng.uniform(.960,.974) if split=="DEV" else rng.uniform(.969,.98);g=rng.uniform(.15,.26)
            mat=np.array([[a,g],[0.,b]]);z=rng.normal(size=2);x=np.empty(n)
            for i in range(n):x[i]=z[0];z=mat@z
            # predetermined scale, not based on future observations
            x*=.35;lexp=math.log(max(a,b));future=[float(math.log(np.linalg.norm(np.linalg.matrix_power(mat,h),2))/h) for h in H];parameters={"matrix":mat.tolist()}
        elif fam.startswith("AR"):
            phi=rng.uniform(.35,.85) if split=="DEV" else rng.uniform(-.62,-.16)
            x=ar(rng,phi,n);parameters={"phi":phi}
        else:
            u=ar(rng,rng.uniform(.17,.65),n);x=np.tanh(1.8*u)+.35*rng.normal(size=n) if split=="DEV" else np.sign(u)*np.sqrt(abs(u))+.25*rng.standard_t(5,size=n);parameters={"stochastic_filter":split}
        if future is not None:
            # Independent oracle for finite-horizon expansion; label only from future model derivative, not observed signal.
            direct=[int(v>1e-10) for v in future]
            assert bool(truth)==bool(lexp>0)
    # Same slot counts, two sensors simulate different declared contamination; neither accesses future data in feature windows.
    yclean=x+.035*rng.normal(size=n)
    noise=ar(rng,.82,n);ybad=np.round((x+.95*noise+.30*rng.normal(size=n))/.25)*.25
    return dict(split=split,gid=gid,family=fam,truth=truth,exact_lyap=lexp,finite_future_rate=future,finite_future_expansion=direct,params=parameters,observations=[yclean,ybad])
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
def bank_one(spec):
    split,gid=spec;r=generate(split,gid);ys=r.pop("observations");views=[]
    for j,y in enumerate(ys):
        for w in W:
            x=y[CUTOFF-w:CUTOFF];resolution=None if j==0 else .25
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                b=tlog.s57_qualified_battery(x,backend="native",resolution=resolution,order="ordered_time",dt=1.0,clock_provenance="synthetic exact integer slots")
            assert set(b["fields"])==set(NAMES)
            views.append(dict(sensor=SENSORS[j],w=w,simple=simple(x),qualified=b,
                              quality_pass=bool(j==0 and b["status"]=="AVAILABLE_DESCRIPTIVE"),
                              warnings=sorted(set(str(v.message) for v in caught)),cutoff=CUTOFF))
    r["observed"]=[y[:CUTOFF] for y in ys];r["views"]=views;return clean(r)
def bank(split,workers):
    with ProcessPoolExecutor(max_workers=workers) as ex:rows=list(ex.map(bank_one,[(split,i) for i in range(P["groups"][split])],chunksize=1))
    save(split+".json",rows);return rows
def viewat(r,w,sensor):return r["views"][SENSORS.index(sensor)*len(W)+W.index(w)]
def feature_row(v,spec):
    vals=list(v["simple"]);keys=["S:"+n for n in SIMPLE_NAMES];blocks={};ranks={}
    for n in NAMES:
        f=v["qualified"]["fields"][n];cols=raw_feature(v,n,spec["categories"]);blocks[n]=list(range(len(vals),len(vals)+len(cols)))
        vals+=cols;keys += [f"RAW:{n}:{i}" for i in range(len(cols))]
    for n in NAMES:
        f=v["qualified"]["fields"][n];ranks[n]=[]
        if f["kind"]!="numeric":continue
        for fam in P["ref_families"]:
            pool=spec["refs"][v["sensor"]][fam].get(n,[])
            ranks[n].append(len(vals));vals.append(ref_rank(f["value"],pool));keys.append(f"C7:{n}:{fam}")
    qual=[]
    for n in NAMES:
        f=v["qualified"]["fields"][n];cols=support_cols(f);qual+=list(range(len(vals),len(vals)+len(cols)));vals+=cols;keys += [f"C8:{n}:{i}" for i in range(len(cols))]
    qual.append(len(vals));vals.append(float(v["quality_pass"]));keys.append("C8:input_pass")
    return vals,keys,blocks,ranks,qual
def fit_ridge(X,Y,idx,wts,reg):
    x=X[:,idx]*np.array(wts);mean=x.mean(axis=0);ybar=Y.mean(axis=0);xc=x-mean
    dual=np.linalg.solve(xc@xc.T+reg*np.eye(len(xc)),Y-ybar);coef=xc.T@dual
    return dict(idx=idx,weights=wts,coef=coef,intercept=ybar-mean@coef)
def predict(X,f):return np.clip((X[:,f["idx"]]*np.array(f["weights"]))@np.array(f["coef"])+np.array(f["intercept"]),1e-6,1-1e-6)
def mode_specs(blocks,ranks,qual,rng):
    s=list(range(len(SIMPLE_NAMES)));raw=sum([blocks[n] for n in NAMES],[]);rank=sum([ranks[n] for n in NAMES],[]);c6=sum([blocks[n] for n in GROUPS[3]],[]);r6=sum([ranks[n] for n in GROUPS[3]],[])
    modes={}
    def add(n,idx):modes[n]=(idx,[1.]*len(idx))
    for n,inds in [("SIMPLE",s),("RAW29",s+raw),("C6",s+c6),("DROP_C6",s+[i for i in raw if i not in c6]),("C6_RANK",s+c6+r6),("C7",s+raw+rank),("C8",s+raw+qual),("H8",s+raw+rank+qual)]:add(n,inds)
    for n in NAMES:add("FIELD_"+n,s+blocks[n])
    for i,g in enumerate(GROUPS):
        cols=sum([blocks[n] for n in g],[]);add("CLASS_"+str([2,3,5,6][i]),s+cols);add("DROP_"+str([2,3,5,6][i]),s+[k for k in raw if k not in cols])
    # Matched count pseudo-C6 groups, no new columns, same regularizer.
    for i in range(16):
        g=rng.choice(NAMES, size=len(GROUPS[3]),replace=False);add(f"PSEUDO_{i:02}",s+sum([blocks[str(n)] for n in g],[]))
    return modes
def fit(dev,refs):
    obj={"protocol_sha":digest(HERE/"protocol.json"),"script_sha":digest(HERE/"s76a.py"),"source_sha":digest(HERE/"monolith.py"),"windows":{}}
    for w in W:
        ds=[viewat(r,w,s) for r in dev for s in SENSORS]
        categories=sorted({v["qualified"]["fields"]["SpectralRegime"]["value"] for v in ds if v["qualified"]["fields"]["SpectralRegime"]["value"] is not None})
        pools={}
        for s in SENSORS:
            pools[s]={}
            for fam in P["ref_families"]:
                pools[s][fam]={n:sorted([viewat(r,w,s)["qualified"]["fields"][n]["value"] for r in refs if r["family"]==fam and viewat(r,w,s)["qualified"]["fields"][n]["kind"]=="numeric" and viewat(r,w,s)["qualified"]["fields"][n]["value"] is not None]) for n in NAMES}
        fs=dict(categories=categories,refs=pools);rows=[]
        for v in ds:
            vals,keys,blocks,ranks,qual=feature_row(v,fs);rows.append(vals)
        pp=preprocess_fit(rows);X=transform(rows,pp);Y=np.array([r["truth"] for r in dev for s in SENSORS])
        available=np.array([r["finite_future_expansion"] is not None for r in dev for s in SENSORS])
        E=np.array([r["finite_future_expansion"] if r["finite_future_expansion"] is not None else [-1,-1,-1] for r in dev for s in SENSORS])
        modes=mode_specs(blocks,ranks,qual,np.random.default_rng([7610117,45,w]))
        fits={name:dict(chaos=fit_ridge(X,Y,idx,ws,8.),expansion=fit_ridge(X[available],E[available],idx,ws,8.)) for name,(idx,ws) in modes.items()}
        obj["windows"][str(w)]=dict(spec=fs,keys=keys,pp=pp,fits=fits)
    save("fit.json",obj);return obj
def eval_bank(rows,fit):
    out={}
    for w in W:
        q=fit["windows"][str(w)];xx=[]
        for r in rows:
            for s in SENSORS:
                vals,keys,*_=feature_row(viewat(r,w,s),q["spec"]);assert keys==q["keys"];xx.append(vals)
        X=transform(xx,q["pp"]);out[str(w)]={n:dict(chaos=predict(X,f["chaos"]).reshape(len(rows),len(SENSORS)),expansion=predict(X,f["expansion"]).reshape(len(rows),len(SENSORS),len(H))) for n,f in q["fits"].items()}
    return out
def paired(d,seed):
    d=np.array(d);rng=np.random.default_rng(seed)
    boots=np.mean(d[rng.integers(0,len(d),(4000,len(d)))],axis=1);v=float(d.mean());perm=np.mean(rng.choice([-1,1],(19999,len(d)))*d,axis=1)
    return dict(gain=v,ci95=np.quantile(boots,[.025,.975]),p=(1+int(np.sum(perm>=v)))/20000,n=len(d))
def score(rows,preds):
    truth=np.array([r["truth"] for r in rows]);e_mask=np.array([r["finite_future_expansion"] is not None for r in rows])
    expansion=np.array([r["finite_future_expansion"] for r in rows if r["finite_future_expansion"] is not None])
    scores={};strata={};statuses={};lyap=[]
    for r in rows:
        lyap.append(dict(gid=r["gid"],family=r["family"],exact_lyap=r["exact_lyap"],finite_future_rate=r["finite_future_rate"]))
    for w in W:
        q=preds[str(w)];scores[str(w)]={};strata[str(w)]={};statuses[str(w)]={}
        for name,p in q.items():
            loss=(p["chaos"]-truth[:,None])**2;err=(p["chaos"]>=.5)!=truth[:,None]
            ep=p["expansion"][e_mask];ex=(ep-expansion[:,None,:])**2
            scores[str(w)][name]=dict(chaos_brier_by_sensor=loss.mean(axis=0),chaos_errors_by_sensor=err.sum(axis=0),chaos_brier=float(loss.mean()),expansion_brier_by_sensor_horizon=ex.mean(axis=0),expansion_errors_by_sensor_horizon=((ep>=.5)!=expansion[:,None,:]).sum(axis=0))
            for fam in P["mechanisms_HELD"]:
                m=np.array([r["family"]==fam for r in rows]);strata[str(w)].setdefault(fam,{})[name]=dict(brier=loss[m].mean(axis=0),errors=err[m].sum(axis=0))
        for s in SENSORS:
            statuses[str(w)][s]={n:{st:sum(viewat(r,w,s)["qualified"]["fields"][n]["status"]==st for r in rows) for st in STATUSES} for n in NAMES}
    q=preds[str(P["primary_window"])];loss={n:((v["chaos"]-truth[:,None])**2).mean(axis=1) for n,v in q.items()}
    gates=[]
    for i,(left,right,min_gain) in enumerate([("SIMPLE","RAW29",.01),("DROP_C6","RAW29",.005),("C6","C6_RANK",.01)]):
        g=paired(loss[left]-loss[right],7610130+i);g.update(left=left,right=right,min_gain=min_gain);gates.append(g)
    qual=np.array([[viewat(r,P["primary_window"],s)["quality_pass"] for s in SENSORS] for r in rows],bool)
    probs=q["H8"]["chaos"];n=int(qual.sum());conf=np.abs(probs-.5);sel=np.zeros(probs.size,bool);sel[np.argsort(-conf.ravel(),kind="stable")[:n]]=True;sel=sel.reshape(probs.shape)
    loss8=(probs-truth[:,None])**2;err=(probs>=.5)!=truth[:,None]
    delta=(np.where(sel,loss8,0).sum(1)-np.where(qual,loss8,0).sum(1))*len(rows)/max(n,1)
    g=paired(delta,7610133);g.update(left="confidence_at_same_coverage",right="C8_metrology",min_gain=.01,coverage=n/probs.size,risk_confidence=float(err[sel].mean()) if n else None,risk_metrology=float(err[qual].mean()) if n else None);gates.append(g)
    order=sorted(range(4),key=lambda i:gates[i]["p"]);prev=0
    for rank,i in enumerate(order):
        prev=max(prev,min(1,(4-rank)*gates[i]["p"]));gates[i]["holm_p"]=prev
    for i,g in enumerate(gates):
        g["pass"]=bool(g["gain"]>=g["min_gain"] and g["ci95"][0]>0 and g["holm_p"]<=.05 and (i!=3 or(g["coverage"]>=.5 and g["risk_metrology"]<=g["risk_confidence"])))
    return dict(scores=scores,strata=strata,statuses=statuses,gates=gates,primary_means={k:float(v.mean()) for k,v in loss.items()},
                pseudo_equal_or_better=sum(v.mean()<=loss["C6"].mean() for k,v in loss.items() if k.startswith("PSEUDO_")),truth_oracle=lyap,
                direct_oracle_note="The known generator exponent gives exact class among deterministic groups and known stochastic generator labels non-deterministic; not a deployable comparator. Finite horizon expansion can occur in nonchaotic stable dynamics.")
def verify_source():assert digest(HERE/"monolith.py")==P["source_sha256"]
def main():
    parser=argparse.ArgumentParser();parser.add_argument("phase",choices=["dev","held","replay","refit"]);parser.add_argument("--workers",type=int,default=3);parser.add_argument("--token");a=parser.parse_args();verify_source()
    if a.phase=="dev":
        assert not (HERE/"HELD.json").exists()
        fit(bank("DEV",a.workers),bank("REF",a.workers))
    elif a.phase=="held":
        assert a.token==digest(HERE/"fit.json")
        f=load("fit.json");assert f["protocol_sha"]==digest(HERE/"protocol.json") and f["script_sha"]==digest(HERE/"s76a.py")
        rows=bank("HELD",a.workers);preds=eval_bank(rows,f);save("predictions.json",preds);save("results.json",score(rows,preds))
    elif a.phase=="replay":
        assert a.token==digest(HERE/"fit.json")
        specs=[(s,i) for s in ["DEV","HELD"] for i in [0,21,43]]
        with ProcessPoolExecutor(max_workers=a.workers) as ex:re=list(ex.map(bank_one,specs))
        banks={s:load(s+".json") for s in ["DEV","HELD"]};equal=[q==banks[s][i] for q,(s,i) in zip(re,specs)];assert all(equal),equal
        rows=banks["HELD"];preds=eval_bank(rows,load("fit.json"));assert clean(preds)==load("predictions.json");assert clean(score(rows,preds))==load("results.json")
        save("replay.json",dict(group_replays=len(equal),battery_replays=6*len(equal),exact=all(equal),predictions_exact=True,results_exact=True))
    elif a.phase=="refit":
        before=(HERE/"fit.json").read_bytes();fit(load("DEV.json"),load("REF.json"));assert (HERE/"fit.json").read_bytes()==before;save("dev_refit.json",{"fit_sha":digest(HERE/"fit.json"),"exact":True,"held_used":False})
if __name__=="__main__":main()
