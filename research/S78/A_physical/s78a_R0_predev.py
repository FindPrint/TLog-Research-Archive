#!/usr/bin/env python3
"""S78-A physical acquisition feasibility. Requires independently saved frozen fit before held."""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("OMP_NUM_THREADS","1")
import argparse, collections, hashlib, importlib.util, io, itertools, json, math, pathlib, re, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.signal import resample_poly
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from read_archive import files
BASE=pathlib.Path(__file__).resolve().parent
PROTO=json.loads((BASE/"protocol.json").read_text())
SHA="e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc"
DEFAULT_MONO=BASE/"../../s77/root/TLog_V3_2_5_Universel_Candidate.py"
DESIGNS=list(PROTO["designs"])
WINDOWS=PROTO["raw_support_lengths"]
PHYS=["log_rms","log_peak","log_half_ratio","skew","zero_crossing","lag1","peak_hz","power_0_150","power_150_500","power_500_1000","power_1000_2000","log_power_0_2000"]
M=None
def sha(b): return hashlib.sha256(b).hexdigest()
def hashfile(p): return sha(pathlib.Path(p).read_bytes())
def sanitize(x):
    if isinstance(x,dict): return {str(k):sanitize(v) for k,v in x.items()}
    if isinstance(x,(list,tuple,np.ndarray)): return [sanitize(v) for v in x]
    if isinstance(x,(bool,np.bool_)):return bool(x)
    if isinstance(x,(int,np.integer)): return int(x)
    if isinstance(x,(float,np.floating)): return float(x) if math.isfinite(float(x)) else None
    return x
def dump(path,x):
    pathlib.Path(path).write_text(json.dumps(sanitize(x),indent=None,separators=(",",":"),sort_keys=True,allow_nan=False)+"\n")
def load(path):return json.loads(pathlib.Path(path).read_text())
def initmono(path):
    global M
    path=pathlib.Path(path).resolve()
    if hashfile(path)!=SHA: raise RuntimeError("monolith hash mismatch")
    spec=importlib.util.spec_from_file_location("tlogfrozen",path)
    m=importlib.util.module_from_spec(spec); sys.modules[spec.name]=m; spec.loader.exec_module(m); M=m
def physical(x,fs=65536.):
    rms=lambda u:np.sqrt(np.mean(u*u))
    sd=np.std(x)
    corr=lambda u:np.corrcoef(u[:-1],u[1:])[0,1] if np.std(u[:-1])*np.std(u[1:])>0 else 0.
    freq=np.fft.rfftfreq(len(x),1/fs); p=np.abs(np.fft.rfft((x-x.mean())*np.hanning(len(x))))**2
    select=(freq>0)&(freq<=2000)
    p_sum=p[select].sum()
    p_peak=float(freq[np.flatnonzero(select)[np.argmax(p[select])]]) if p_sum>0 else None
    power=[float(p[(freq>lo)&(freq<=hi)].sum()/p_sum) if p_sum>0 else None for lo,hi in [(0,150),(150,500),(500,1000),(1000,2000)]]
    lg=lambda v: float(np.log(v)) if v>0 else None
    half=len(x)//2
    return dict(zip(PHYS,[lg(rms(x)),lg(np.max(np.abs(x))),lg(rms(x[:half])/rms(x[half:])) if rms(x[half:])>0 else None,float(np.mean(((x-x.mean())/sd)**3)) if sd>0 else None,float(np.mean(np.signbit(x[1:])!=np.signbit(x[:-1]))),float(corr(x)),p_peak,*power,lg(p_sum)]))
def trace(args):
    cfg,name,b=args
    mo=re.fullmatch(r"modified_(M\d(?:-M\d)?)/(M\d(?:-M\d)?)_E([1-4])Z_S([1-3])Z_Test_([1-3])\.txt",name)
    if not mo or mo[1]!=cfg or mo[2]!=cfg: raise RuntimeError(("filename mismatch",name,cfg))
    e,s,r=map(int,mo.groups()[2:])
    a=np.loadtxt(io.BytesIO(b)); d={"config":cfg,"e":e,"s":s,"r":r,"member":name,"file_sha256":sha(b),"row_count":len(a)}
    if a.shape!=(16384,4) or not np.isfinite(a).all(): d["status"]="REFUSED_NONFINITE_OR_SHAPE";return d
    t,f,y=a[:,0],a[:,1],a[:,3]
    err=float(np.max(np.abs(t-np.arange(len(t))/65536)))
    d.update(time_max_grid_error_s=err,force_sha256=sha(f.astype("<f8").tobytes()),time_sha256=sha(t.astype("<f8").tobytes()))
    if not (np.all(np.diff(t)>0) and err<=6e-9): d["status"]="REFUSED_TIME_GRID"; return d
    f0=f-f[:128].mean(); j=int(np.argmax(np.abs(f0[:512])))
    d.update(peak_index=j,peak_force_N=float(abs(f0[j])))
    if not (128<=j<=511 and abs(f0[j])>20): d["status"]="REFUSED_FORCE_TRIGGER";return d
    imp=float(np.sum(np.abs(f0[j-64:j+256]))/65536)
    d["absolute_impulse_Ns"]=imp
    if imp<=0 or j+max(WINDOWS)>len(y):d["status"]="REFUSED_IMPULSE_SUPPORT";return d
    d["status"]="OK"; d["windows"]={}
    y0=(y-y[:128].mean())/imp
    for w in WINDOWS:
        x=y0[j:j+w].copy()
        z=resample_poly(x,1,16,padtype="constant")
        assert len(z)==w//16
        b29=M.s57_qualified_battery(z,backend="f3",order="ordered_time",dt=16/65536,clock_provenance="source seconds, nominal 65536Hz grid verified; prefix-local FIR polyphase 16:1")
        d["windows"][str(w)]={"physical":physical(x),"battery":b29}
    return sanitize(d)
def verify_archives():
    for l in (BASE/"SOURCE_ARCHIVES.sha256").read_text().splitlines():
        h,n=l.split(maxsplit=1); assert hashfile(BASE/n)==h
def acquire(configs,mono,jobs):
    out=[]
    initmono(mono)
    with ProcessPoolExecutor(max_workers=jobs,initializer=initmono,initargs=(mono,)) as ex:
        for cfg in configs:
            traces=[(cfg,n,b) for n,b in files(BASE/f"raw/modified_{cfg}.7z")]
            assert len(traces)==36
            out+=list(ex.map(trace,traces,chunksize=2))
            print("processed",cfg,"traces",len(traces),flush=True)
    return out
def qualification(rec):
    f=rec["battery"]["fields"]
    o={}
    for k,v in f.items():
        if k=="SpectralRegime":
            x=v["value"]
            o[k+":powerlaw_fbm"]=float(x=="powerlaw_fbm") if x is not None else None
            o[k+":nonqualified_spectrum"]=float(x=="nonqualified_spectrum") if x is not None else None
            continue
        x=v["value"]
        if v["status"] not in ("AVAILABLE_POINT","AVAILABLE_ZERO"): x=None
        if k=="MaxLyapunov" and v.get("support_qualification")!="AVAILABLE_LOCAL_DESCRIPTIVE": x=None
        if k=="LevinaBickel":
            q=v.get("known_support",{}).get("qualification",{}).get("status")
            if q not in ("ESTIMABLE","AVAILABLE_POINT","OK"): x=None
        o[k]=x
    return o
def path_features(rec,w,fields,physical_only=False):
    r=rec["windows"][str(w)]
    o=dict(r["physical"])
    o.update({f"input_{e}":float(rec["e"]==e) for e in range(1,5)})
    o.update({f"response_{s}":float(rec["s"]==s) for s in range(1,4)})
    if not physical_only:
        q=qualification(r)
        for k,v in q.items():
            if k.split(":")[0] in fields: o["TLog:"+k]=v
    return o
def paths(data):
    d={(r["config"],r["e"],r["s"],r["r"]):r for r in data}
    assert len(d)==len(data)
    return d
def design_rows(data):
    d=paths(data); rows=[]
    for cfg in sorted(set(r["config"] for r in data)):
        for e,s,r1,r2 in itertools.product(range(1,5),range(1,4),range(1,4),range(1,4)):
            if r1==r2: continue
            for e2,s2 in itertools.product(range(1,5),range(1,4)):
                if e2==e or s2==s:continue
                first=d[(cfg,e,s,r1)]
                second={"REP":d[(cfg,e,s,r2)],"EXC":d[(cfg,e2,s,r2)],"SENS":d[(cfg,e,s2,r2)],"JOINT":d[(cfg,e2,s2,r2)]}
                # Complete paired comparisons preserve all designs; if a trace refused, report excluded paired group.
                ok=all(a.get("status")=="OK" for a in [first,*second.values()])
                for k in DESIGNS:
                    rows.append({"config":cfg,"label":int("-" in cfg),"index":[e,s,r1,r2,e2,s2],"design":k,"a":first,"b":second[k],"qualified":ok})
    return rows
def valmatrix(rows,w,fields):
    X=[]
    names=None
    for row in rows:
        feats={}
        for side in ("a","b"):
            for k,v in path_features(row[side],w,fields).items(): feats[side+":"+k]=v
        if names is None: names=sorted(feats)
        X.append([float(feats[k]) if feats[k] is not None else np.nan for k in names])
    return np.array(X,dtype=float),names
def representations(data,w):
    sample=next(r for r in data if r["status"]=="OK")["windows"][str(w)]["battery"]["fields"]
    fields=sorted(sample); reps={"BASE":[],"ALL29":fields}
    for cls in ("C1","C2","C3","C4"): reps[cls]=[k for k in fields if sample[k]["class"]==cls]
    if w==PROTO["primary_window"]:
        for k in fields: reps["ADD:"+k]=[k];reps["DROP:"+k]=[f for f in fields if f!=k]
    return reps
def transform(X,params):
    rows=len(X); vs=[]
    for i in params["indices"]:
        x=X[:,i]
        if params["kind"][str(i)]=="VALUE":
            p=params["prep"][str(i)]
            f=np.where(np.isfinite(x),np.clip(x,p[0],p[1]),p[2])
            vs.append((f-p[3])/p[4])
        else: vs.append((~np.isfinite(x)).astype(float))
    return np.column_stack(vs) if vs else np.empty((rows,0))
def fit_transform(X):
    P={"indices":[],"kind":{},"prep":{}}
    # Distinct keys for missingness: transform uses expanded X, with missing indicators as independent appended columns.
    E=np.column_stack([X,~np.isfinite(X)])
    for i,c in enumerate(E.T):
        v=c[np.isfinite(c)]
        if not len(v): continue
        lo,hi=np.min(v),np.max(v)
        tol=64*np.finfo(float).eps*max(abs(lo),abs(hi),np.finfo(float).tiny)
        if hi-lo<=tol:continue
        med=np.median(v)
        f=np.where(np.isfinite(c),np.clip(c,lo,hi),med)
        # Scale before centering to prevent numerical cancellation and overflows. Values here are finite and modest.
        center=np.mean(f); sd=np.std(f)
        if sd<=tol:continue
        P["indices"].append(i); P["kind"][str(i)]="VALUE";P["prep"][str(i)]=[float(lo),float(hi),float(med),float(center),float(sd)]
    return transform(E,P),P
def predict(X,fit):
    E=np.column_stack([X,~np.isfinite(X)])
    Z=transform(E,fit["transform"])
    return expit(Z@np.array(fit["coef"])+fit["intercept"])
def fit_dev(data):
    rows=[r for r in design_rows(data) if r["qualified"]]
    y=np.array([r["label"] for r in rows]); cfg=np.array([r["config"] for r in rows])
    if len(set(y))!=2: raise RuntimeError("training lacks both physical classes")
    counts=collections.Counter(cfg); weights=np.array([1/counts[c] for c in cfg])
    fits={}
    for w in WINDOWS:
        fits[str(w)]={}
        for rep,fields in representations(data,w).items():
            X,ns=valmatrix(rows,w,fields); Z,P=fit_transform(X)
            reg=LogisticRegression(C=4.,solver="lbfgs",max_iter=1000,tol=1e-10).fit(Z,y,sample_weight=weights)
            if reg.n_iter_[0]>=1000: raise RuntimeError(("convergence",rep,w))
            m={"features":fields,"names":ns,"transform":P,"coef":reg.coef_[0].tolist(),"intercept":float(reg.intercept_[0]),"iterations":int(reg.n_iter_[0]),"C":4.,"group_weights":"one total unit per configuration"}
            assert np.max(abs(predict(X,m)-reg.predict_proba(Z)[:,1]))<1e-12
            fits[str(w)][rep]=m
        print("fit",w,len(fits[str(w)]),flush=True)
    return fits
def observation_audit(data):
    out={}
    for cfg in sorted(set(r["config"] for r in data)):
        ss=[r for r in data if r["config"]==cfg]
        event=[]
        for e,r in itertools.product(range(1,5),range(1,4)):
            rr=[a for a in ss if a["e"]==e and a["r"]==r]
            event.append({"input":e,"repeat":r,"force_time_exact_same":len(set((a.get("force_sha256"),a.get("time_sha256")) for a in rr))==1 and None not in (rr[0].get("force_sha256"),rr[0].get("time_sha256")),"three_members":len(rr)==3})
        rows=[r for r in design_rows(ss) if r["qualified"]]
        cnt={k:collections.Counter((r[z]["member"]) for r in rows if r["design"]==k for z in ("a","b")) for k in DESIGNS}
        out[cfg]={"members":len(ss),"qualified":sum(r["status"]=="OK" for r in ss),"event_identity":event,"balanced_marginal":all(cnt[k]==cnt["REP"] for k in DESIGNS),"qualified_portfolios_per_design":len(rows)//4,"peak_force_range_N":[min(r["peak_force_N"] for r in ss if "peak_force_N" in r),max(r["peak_force_N"] for r in ss if "peak_force_N" in r)],"abs_impulse_range_Ns":[min(r["absolute_impulse_Ns"] for r in ss if "absolute_impulse_Ns" in r),max(r["absolute_impulse_Ns"] for r in ss if "absolute_impulse_Ns" in r)],"max_time_grid_error_s":max(r.get("time_max_grid_error_s",0) for r in ss)}
    return out
def c7_reference(data):
    # Explicit named "stable repeated measurement" descriptive threshold only, same path, repeat index differs.
    res={}
    for w in WINDOWS:
        dif={}
        for cfg in sorted(set(r["config"] for r in data)):
            for e,s in itertools.product(range(1,5),range(1,4)):
                path=[r for r in data if r["config"]==cfg and r["e"]==e and r["s"]==s and r["status"]=="OK"]
                for a,b in itertools.combinations(path,2):
                    aa=path_features(a,w,[]); bb=path_features(b,w,[])
                    for k in PHYS:
                        if aa[k] is not None and bb[k] is not None:
                            dif.setdefault(k,[]).append(abs(aa[k]-bb[k]))
        res[str(w)]={k:{"empirical_q95":float(np.quantile(v,.95,method="higher")),"pairs":len(v),"label":"descriptive DEV repeated-response envelope"} for k,v in dif.items()}
    return res
def score(data,fits):
    rows=[r for r in design_rows(data) if r["qualified"]]
    y=np.array([r["label"] for r in rows])
    index=[{k:r[k] for k in ("config","label","index","design")} for r in rows]
    probs={}; metrics={}
    for w in WINDOWS:
        probs[str(w)]={};metrics[str(w)]={}
        for rep,fit in fits[str(w)].items():
            X,ns=valmatrix(rows,w,fit["features"]);assert ns==fit["names"]
            p=predict(X,fit);assert np.isfinite(p).all()
            probs[str(w)][rep]=p.tolist()
            metrics[str(w)][rep]={}
            for g in ["ALL_CONFIGS",*sorted(set(r["config"] for r in rows))]:
                metrics[str(w)][rep][g]={}
                for d in DESIGNS:
                    zz=np.array([r["design"]==d and (g=="ALL_CONFIGS" or g==r["config"]) for r in rows])
                    if not np.any(zz):continue
                    if g=="ALL_CONFIGS":
                        groups=sorted(set(r["config"] for r in rows))
                        by=[]
                        for c in groups:
                            z=zz&np.array([r["config"]==c for r in rows]);by.append([np.mean((p[z]-y[z])**2),np.mean(abs(p[z]-y[z])),np.mean((p[z]>=.5)==y[z])])
                        vv=np.mean(by,axis=0)
                    else: vv=[np.mean((p[zz]-y[zz])**2),np.mean(abs(p[zz]-y[zz])),np.mean((p[zz]>=.5)==y[zz])]
                    metrics[str(w)][rep][g][d]={"brier":float(vv[0]),"mae":float(vv[1]),"accuracy":float(vv[2]),"overlapping_views":int(zz.sum())}
        print("scored",w,flush=True)
    return {"row_index":index,"probabilities":probs},metrics
def compare_c7(data,ref):
    result={}
    for w in WINDOWS:
        result[str(w)]={}
        for cfg in sorted(set(r["config"] for r in data)):
            pairs=alerts=0; unavailable=0
            for e,s in itertools.product(range(1,5),range(1,4)):
                path=[r for r in data if r["config"]==cfg and r["e"]==e and r["s"]==s and r["status"]=="OK"]
                for a,b in itertools.combinations(path,2):
                    aa=path_features(a,w,[]);bb=path_features(b,w,[])
                    tests=[abs(aa[k]-bb[k])>q["empirical_q95"] for k,q in ref[str(w)].items() if aa[k] is not None and bb[k] is not None]
                    if len(tests)!=len(ref[str(w)]):unavailable+=1;continue
                    pairs+=1;alerts+=int(any(tests))
            result[str(w)][cfg]={"overlapping_pairs":pairs,"any_feature_envelope_exceedance":alerts,"unavailable":unavailable,"interpretation":"descriptive only; no global size or physical attribution"}
    return result
def main():
    p=argparse.ArgumentParser();p.add_argument("mode",choices=["dev","held","replay"]);p.add_argument("--mono",default=str(DEFAULT_MONO));p.add_argument("--jobs",type=int,default=2);p.add_argument("--token")
    q=p.parse_args(); verify_archives()
    if q.mode=="dev":
        if (BASE/"DEV.json").exists(): raise RuntimeError("refusing overwrite")
        data=acquire(PROTO["dev"],q.mono,q.jobs)
        dump(BASE/"DEV.json",data); audit=observation_audit(data);dump(BASE/"DEV_audit.json",audit)
        fit=fit_dev(data);dump(BASE/"FIT.json",fit)
        dump(BASE/"C7_DEV_REFERENCE.json",c7_reference(data))
        print("DEV finished",len(data),flush=True)
    elif q.mode=="held":
        if (BASE/"HELD.json").exists():raise RuntimeError("refusing overwrite")
        if not q.token or q.token!=hashfile(BASE/"FIT_FROZEN.sha256"):raise RuntimeError("no confirmed frozen manifest token")
        for l in (BASE/"FIT_FROZEN.sha256").read_text().splitlines():
            h,n=l.split(maxsplit=1);assert h==hashfile(BASE/n)
        data=acquire(PROTO["held"],q.mono,q.jobs)
        dump(BASE/"HELD.json",data);dump(BASE/"HELD_audit.json",observation_audit(data))
        preds,metrics=score(data,load(BASE/"FIT.json"));dump(BASE/"predictions.json",preds);dump(BASE/"results.json",metrics)
        dump(BASE/"C7_HELD_ENVELOPE.json",compare_c7(data,load(BASE/"C7_DEV_REFERENCE.json")))
        print("HELD finished",len(data),"models",sum(len(x) for x in preds["probabilities"].values()),"predictions",sum(len(p) for x in preds["probabilities"].values() for p in x.values()),flush=True)
    else:
        data=load(BASE/"HELD.json"); preds,metrics=score(data,load(BASE/"FIT.json"))
        for name,obj in [("predictions.json",preds),("results.json",metrics),("C7_HELD_ENVELOPE.json",compare_c7(data,load(BASE/"C7_DEV_REFERENCE.json")))]:
            b=(json.dumps(sanitize(obj),indent=None,separators=(",",":"),sort_keys=True,allow_nan=False)+"\n").encode()
            assert b==(BASE/name).read_bytes(),name
        print("exact three file replay")
if __name__=="__main__":main()
