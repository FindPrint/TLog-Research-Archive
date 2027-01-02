#!/usr/bin/env python3
"""S118-C: controlled vibration and equal-cost acquisition; real CWRU never used in fitting."""
import os
for key in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[key]="1"
import argparse, collections, gzip, hashlib, importlib.util, json, math, sys
from pathlib import Path
import numpy as np
from scipy.signal import hilbert
from scipy.stats import kurtosis, skew
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.feature_extraction import DictVectorizer
from sklearn.metrics import roc_auc_score, balanced_accuracy_score
HERE=Path(__file__).resolve().parent
P=json.loads((HERE/"protocol.json").read_text())
CORE=Path(os.getenv("TLOG_V360",str(HERE.parent.parent.parent/"s117/E/public/TLog_V3_6_0_Universel_Candidate.py"))).resolve()
assert hashlib.sha256(CORE.read_bytes()).hexdigest()==P["monolith_sha256"]
spec=importlib.util.spec_from_file_location("tlog360_s118c",CORE); core=importlib.util.module_from_spec(spec); sys.modules[spec.name]=core; spec.loader.exec_module(core)
FS=P["sample_rate_hz"]; N=max(P["profiles"].values())
FAMILIES={
"C2":["Higuchi","Katz","Petrosian","Sevcik","BoxCounting","DFA_Dim","PermutationEntropy"],
"C3":["CorrelationD2","InformationD1","TwoNN","VisibilityGraph","FisherInfo"],
"C5":["LevinaBickel","PCAIntrinsic95","LocalPCA","GraphDimension","MFA_Dim","LZ76_Witness"],
"C6":["SpectralBeta","SpectralR2","SpectralDimension","SpectralDimensionBruteInfo","SpectralRegime","Hurst","HurstRS_Raw","SampleEn","MaxLyapunov","MultifractalDeltaAlpha","SingularityFmax"]}
NAMES=sum(FAMILIES.values(),[])
assert len(set(NAMES))==29
CHECK=collections.Counter()
def ck(k,b): CHECK[k]+=1; assert b,k
def finite(v): return v is not None and isinstance(v,(int,float,np.number)) and np.isfinite(v)
def asfloat(v): return float(v) if finite(v) else None
def generate(g):
    rng=np.random.default_rng(np.random.SeedSequence([P["seed"],g]))
    split="DEV" if g<P["groups_dev"] else "HELD"
    rpm=rng.uniform(1440,2040); hz=rpm/60; load=rng.uniform(.05,1.)
    mechanism=g%2; context=(g//2)%2
    # HELD is independent groups and altered sensor factors/noise; same mechanism family.
    gain=float(np.exp(rng.uniform(-2.6,-.45))); t=np.arange(N)/FS
    phase=rng.uniform(0,2*np.pi,3); freq=(3.6 if mechanism==0 else 5.4)*hz
    harmonic=(1+.5*load)*np.sin(2*np.pi*hz*t+phase[0])+.35*np.cos(4*np.pi*hz*t+phase[1])
    latent_noise=rng.normal(0,.16,N)
    def response(f,fac,ph):
        d=(t*f+ph)%1.; return np.exp(-d/fac)*np.sin(2*np.pi*(450+100*load)*d/f)
    burst=response(freq,.16,phase[2]/(2*np.pi))
    other=response(4.4*hz,.10,phase[1]/(2*np.pi))
    disturbance=other*rng.uniform(.35,.95) if context else .0
    primary=harmonic+latent_noise+disturbance
    complementary=.44*harmonic+.8*latent_noise+.24*disturbance
    faultA=gain*(.55 if split=="HELD" else .7)*burst
    faultC=gain*(2.3 if split=="HELD" else 2.7)*burst
    scales=rng.lognormal(0,.20,3)
    for y in (0,1):
        # Noise independent between recordings and sensors; all supports matched.
        views={
            "A":scales[0]*(primary+y*faultA)+rng.normal(0,.13,N),
            "R":scales[1]*(primary+y*faultA)+rng.normal(0,.13,N),
            "C":scales[2]*(complementary+y*faultC)+rng.normal(0,.13,N)}
        yield {"group":g,"split":split,"target":y,"rpm":rpm,"load":load,"mechanism":mechanism,"context":context,"actuator_gain":gain,"views":views}
def sound_phys(x,hz):
    a=np.asarray(x); rms=np.sqrt(np.mean(a*a)); f=np.fft.rfftfreq(len(a),1/FS); power=np.abs(np.fft.rfft(a-a.mean()))**2; power[0]=0
    norm=max(power.sum(),np.finfo(float).tiny)
    env=np.abs(hilbert(a-a.mean())); ep=np.abs(np.fft.rfft(env-env.mean()))**2; ep[0]=0
    shell=lambda ff,eps: abs(f-ff)<=eps
    tol=FS/len(a)*1.5
    s={"RMS":rms,"crest":max(abs(a))/rms,"kurtosis":kurtosis(a,fisher=False),"centroid":np.dot(f,power)/norm,"HF fraction":power[f>=300].sum()/norm}
    pp={"shaft power fraction":power[shell(hz,tol)].sum()/norm,"harmonic power fraction":power[shell(2*hz,tol)].sum()/norm,"fault-order envelope fraction":ep[shell(3.6*hz,tol)|shell(5.4*hz,tol)].sum()/max(ep.sum(),np.finfo(float).tiny),"skew":skew(a),"peak-to-peak":np.ptp(a),"lag1":np.corrcoef(a[:-1],a[1:])[0,1]}
    return {k:float(v) for k,v in s.items()},{k:float(v) for k,v in (s|pp).items()}
def extract(record):
    result=[]
    for profile,n in P["profiles"].items():
        views={}
        for sensor,a in record["views"].items():
            x=a[:n]; sound,phys=sound_phys(x,record["rpm"]/60)
            battery=core.s57_qualified_battery(x,backend="f3",order="ordered_time",dt=1/FS,clock_provenance="controlled simulator fixed cadence")
            ck("29_contract",set(battery["fields"])==set(NAMES))
            ck("no_phys_certification",battery["physical_qualification"]=="NOT_ESTABLISHED")
            fields={k:{"value":v["value"] if isinstance(v["value"],str) else asfloat(v["value"]),"status":v["status"],"support_qualification":v.get("support_qualification"),"embedding_dimension_check":v.get("embedding_dimension_check")} for k,v in battery["fields"].items()}
            views[sensor]={"sound":sound,"phys":phys,"est":fields,"raw_sha256":hashlib.sha256(x.astype("<f8").tobytes()).hexdigest()}
        r={k:v for k,v in record.items() if k!="views"}
        r.update(profile=profile,n=n,views=views)
        result.append(r)
    return result
def features(row,view,mode):
    keys=tuple(view); out={"RPM":row["rpm"],"load":row["load"]}
    for sensor in keys:
        a=row["views"][sensor]
        if mode=="SOUND": out.update({sensor+"_"+k:v for k,v in a["sound"].items()})
        if mode!="SOUND": out.update({sensor+"_"+k:v for k,v in a["phys"].items()})
        fams=([mode] if mode in FAMILIES else mode.split("+") if all(c in FAMILIES for c in mode.split("+")) else list(FAMILIES) if mode in ("PHYS29","SIGNED") else [])
        for k in sum((FAMILIES[c] for c in fams),[]):
            item=a["est"][k]; value=item["value"]; out[sensor+"_"+k+"_status="+item["status"]]=1.
            if isinstance(value,str): out[sensor+"_"+k+"="+value]=1.
            elif finite(value): out[sensor+"_"+k]=value
    if mode=="SIGNED":
        for k in NAMES:
            av,bv=[row["views"][s]["est"][k]["value"] for s in keys]
            if finite(av) and finite(bv):
                d=bv-av; out["signed_"+k]=d; out["sign_"+k]=float(np.sign(d))
            else: out["signed_"+k+"_unavailable"]=1.
    return out
def pred(train,test,fit):
    dv=DictVectorizer(sparse=False); X=dv.fit_transform(train); Y=dv.transform(test)
    # DictVectorizer zeros mean unavailable numerics, availability separate. Train-only centering and scale. 
    med=np.median(X,axis=0); std=X.std(axis=0); ref=np.maximum(np.max(abs(X),axis=0),1.)
    use=std>32*np.spacing(ref)
    X=np.clip((X[:,use]-med[use])/std[use],-20,20); Y=np.clip((Y[:,use]-med[use])/std[use],-20,20)
    model=LogisticRegression(C=1,max_iter=2000) if fit=="LR" else ExtraTreesClassifier(n_estimators=120,min_samples_leaf=3,random_state=P["seed"],n_jobs=1)
    model.fit(X,train_y); return model.predict_proba(Y)[:,1],int(use.sum())
def score(y,p): return {"brier":float(np.mean((y-p)**2)),"auc":float(roc_auc_score(y,p)),"balanced_accuracy":float(balanced_accuracy_score(y,p>=.5))}
def contrast(x,y,truth,groups):
    # positive means y lower Brier than x
    d=(truth-x)**2-(truth-y)**2; gg=np.unique(groups); per=np.array([d[groups==g].mean() for g in gg])
    rng=np.random.default_rng(P["seed"]+3); b=per[rng.integers(len(gg),size=(P["bootstrap"],len(gg)))].mean(axis=1)
    ci=np.quantile(b,[.005,.995]); return {"gain":float(per.mean()),"ci99":[float(t) for t in ci],"positive_gate":bool(ci[0]>0)}
def run(rows):
    global train_y
    results={}; predictions=[]
    for profile in P["profiles"]:
        tr=[r for r in rows if r["profile"]==profile and r["split"]=="DEV"]; te=[r for r in rows if r["profile"]==profile and r["split"]=="HELD"]
        train_y=np.array([r["target"] for r in tr]); test_y=np.array([r["target"] for r in te]); groups=np.array([r["group"] for r in te])
        ck("disjoint_groups",not set(r["group"] for r in tr)&set(groups))
        models={}; scores={}
        from itertools import combinations
        family_modes=list(FAMILIES)+["+".join(c) for c in combinations(FAMILIES,2)]
        configs=[("A",m) for m in ("SOUND","PHYS","PHYS29")+tuple(family_modes)]+[(view,m) for view in ("AR","AC") for m in ("SOUND","PHYS","PHYS29","SIGNED")]
        for view,mode in configs:
            ft=[features(r,view,mode) for r in tr]; fe=[features(r,view,mode) for r in te]
            for fit in ("LR","ET"):
                key=view+"/"+mode+"/"+fit
                p,k=pred(ft,fe,fit); models[key]=p; scores[key]=score(test_y,p)|{"effective_features":k}
                for r,v in zip(te,p): predictions.append({"profile":profile,"model":key,"group":r["group"],"target":r["target"],"prob":float(v)})
        comparisons={}
        pairs=[("A/PHYS","A/PHYS29"),("AR/PHYS29","AC/PHYS29"),("AR/PHYS","AC/PHYS"),("AC/PHYS29","AC/SIGNED"),("AR/PHYS29","AR/SIGNED"),("AC/SOUND","AC/PHYS29")]
        for a,b in pairs:
            q={fit:contrast(models[a+"/"+fit],models[b+"/"+fit],test_y,groups) for fit in ("LR","ET")}
            comparisons[a+" -> "+b]=q|{"joint_gate":all(q[fit]["positive_gate"] for fit in q)}
        # Q1 extreme actuator strengths, Q2 DEV-median band, Q3 matched acquisition, Q4 signed response by estimator.
        q1={}; q2={}; q4={}
        med={m:float(np.median([r["actuator_gain"] for r in tr if r["mechanism"]==m])) for m in (0,1)}
        dis=np.array([abs(np.log(r["actuator_gain"]/med[r["mechanism"]])) for r in te])
        ix=np.argsort(dis,kind="stable")[:len(te)//2] # group pairs adjacent, half even
        for name in ("A/PHYS","A/PHYS29","AR/PHYS29","AC/PHYS29"):
            for fit in ("LR","ET"):
                p=models[name+"/"+fit]
                for side in (0,1):
                    j=[i for i,r in enumerate(te) if (r["actuator_gain"]>=med[r["mechanism"]])==bool(side)]
                    q1[name+"/"+fit+"/"+str(side)]=score(test_y[j],p[j])
                q2[name+"/"+fit]=score(test_y[ix],p[ix])
        for sensor in "ARC":
            for k in NAMES:
                deltas=[]
                for g in np.unique(groups):
                    rr=[r for r in te if r["group"]==g]
                    a,b=[r["views"][sensor]["est"][k]["value"] for r in rr]
                    deltas.append(None if not (finite(a) and finite(b)) else b-a)
                q4[sensor+"/"+k]={"positive":sum(d is not None and d>0 for d in deltas),"negative":sum(d is not None and d<0 for d in deltas),"zero":sum(d is not None and d==0 for d in deltas),"unavailable":sum(d is None for d in deltas),"raw":deltas}
        quadrants={}
        for k in NAMES:
            for l in NAMES:
                counts=collections.Counter()
                for a,b in zip(q4["A/"+k]["raw"],q4["C/"+l]["raw"]):
                    counts["UNAVAILABLE" if a is None or b is None else "ZERO" if a==0 or b==0 else ("+" if a>0 else "-")+("+" if b>0 else "-")]+=1
                quadrants[k+"|"+l]=dict(counts)
        results[profile]={"scores":scores,"primary_comparisons":comparisons,"Q1_actuator_strength_DEV_threshold":q1,"Q2_DEV_median_neighborhood":q2,"Q3":"equal-count AR versus AC; not fitted sensor choice","Q4_signed_per_estimator":q4,"quadrants":quadrants,"thresholds":med}
    return results,predictions
def dump(path,obj,compressed=False):
    data=(json.dumps(obj,sort_keys=True,allow_nan=False,separators=(",",":"))+"\n").encode()
    path.write_bytes(gzip.compress(data,compresslevel=9,mtime=0) if compressed else data)
def main():
    a=argparse.ArgumentParser(); a.add_argument("--out",type=Path,default=HERE); a.add_argument("--smoke",action="store_true"); a=a.parse_args(); a.out.mkdir(parents=True,exist_ok=True)
    if a.smoke:
        rows=extract(next(generate(0))); print("SMOKE",len(rows),len(rows[0]["views"]),CHECK); return
    rows=[]
    for g in range(P["groups_dev"]+P["groups_held"]):
        for record in generate(g): rows+=extract(record)
        if g%8==7: print("groups",g+1,flush=True)
    results,preds=run(rows)
    ck("count",len(rows)==256)
    dump(a.out/"cells.json.gz",rows,True); dump(a.out/"predictions.json.gz",preds,True); dump(a.out/"results.json",{"results":results,"assertions":dict(CHECK),"rows":len(rows),"batteries":len(rows)*3,"fields":len(rows)*3*29,"monolith_sha":P["monolith_sha256"]})
    print("DONE",CHECK,flush=True)
if __name__=="__main__": main()
