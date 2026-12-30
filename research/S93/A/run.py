import argparse,sys,json,hashlib,math,pickle,warnings
from pathlib import Path
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.metrics import brier_score_loss
from scipy.signal import lfilter
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import TLog_V3_4_0_Universel_Candidate as M
FIELDS=list(M.f3_ESTIMATOR_CLASSES_29)
DIM=set(M.f3_DIM_FIELDS)
WS=[1,2,4]; W0=.5
N=768; idx_event=624
def dump(path,x):
    path.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n")
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def finite(x):return x if isinstance(x,str) else float(x) if x is not None and np.isfinite(x) else None
def ou(e, a, sig):
    return lfilter([sig],[1,-a],e)
def group(seed):
    rng=np.random.default_rng(seed)
    a=float(rng.uniform(.72,.94))
    z=rng.normal(size=N)
    base=ou(z,a,np.sqrt(1-a*a)); strength=rng.uniform(1.5,2.8)
    if seed%2==0:
        altered=base.copy()
        for i in range(idx_event,N):altered[i]=a*altered[i-1]+strength*np.sqrt(1-a*a)*z[i]
        artifact=base.copy();artifact[idx_event:]*=strength
    else:
        ap=1-(1-a)/strength
        altered=base.copy()
        for i in range(idx_event,N):altered[i]=ap*altered[i-1]+np.sqrt(1-ap*ap)*z[i]
        artifact=base.copy()
        for i in range(idx_event,N):artifact[i]=(.3+ap*.6)*artifact[i-1]+(1-(.3+ap*.6))*base[i]
    # independent same instrument noise for paired records
    noise=.03*rng.normal(size=N)
    out=[]
    for kind,x in zip(["intact","physical","instrument"],[base,altered,artifact]):
        x=x+noise
        views={}
        for w in WS:
            for cadence,step in [("fixed_count",w),("fixed_cadence",1)]:
                key=f"{w}/{step}"
                if key in views:continue
                t=x[N-w*96:N:step]
                v=M.f3_compute_29_estimators(t,m_embed=6,tau_override=1)
                assert set(v)==set(FIELDS)
                # simple terms: scale, levels, autocorrelation, increments. All measured on same support
                simple=[np.mean(t),np.std(t),np.mean(t[len(t)//2:])-np.mean(t[:len(t)//2]),np.std(t[len(t)//2:])-np.std(t[:len(t)//2]),np.corrcoef(t[:-1],t[1:])[0,1],np.std(np.diff(t))]
                views[key]={"n":len(t),"simple":[finite(q) for q in simple],"values":{k:finite(v[k]) for k in FIELDS}}
        out.append({"group":seed,"kind":kind,"label":int(kind=="physical"),"family":seed%2,"views":views})
    return out
def run(groups,workers):
    if workers==1:return sum([group(s) for s in groups],[])
    with ProcessPoolExecutor(workers) as ex:return sum(list(ex.map(group,groups)),[])
def featurize(rows,budget,method):
    vectors=[]
    for row in rows:
        vec=[]
        dprev={}
        for w in WS:
            view=row["views"][f"{w}/{w if budget=='fixed_count' else 1}"]
            vec.extend(view["simple"])
            if method=="SIMPLE":continue
            for k in FIELDS:
                d=view["values"][k]
                if k=="SpectralRegime":d=None if d is None else int(d=="powerlaw_fbm")
                val=d
                if k in DIM and d is not None:
                    if method=="COUNT":val=(d-4)*np.log(view["n"])
                    elif method=="WINDOW":val=(d-4)*np.log(w/W0)
                    elif method=="INTEGRAL":
                        # cumulative trapezoid only when all preceding supports resolved
                        if w==1: val=(d-4)*np.log(w/W0)
                        else:
                            old=dprev.get(k,(None,None))
                            val=None if old[0] is None or old[1] is None else old[1]+.5*(old[0]+d-8)*np.log(2)
                if k in DIM and method=="INTEGRAL":
                    dprev[k]=(d,val)
                vec.extend([np.nan if val is None else float(val),int(val is None)])
        vectors.append(vec)
    return np.array(vectors)
def fit(rows):
    y=np.array([r["label"] for r in rows])
    models={}
    for budget in ["fixed_count","fixed_cadence"]:
       for meth in ["SIMPLE","RAW","COUNT","WINDOW","INTEGRAL"]:
        x=featurize(rows,budget,meth)
        for name,model in [("LR",LogisticRegression(max_iter=2000,C=.1)),("ET",ExtraTreesClassifier(n_estimators=128,min_samples_leaf=4,max_features=.7,random_state=9301,n_jobs=1))]:
            p=make_pipeline(SimpleImputer(strategy="median",keep_empty_features=True),StandardScaler(),model)
            p.fit(x,y);models[(budget,meth,name)]=p
    return models
def assess(rows,models):
    y=np.array([r["label"] for r in rows])
    scores={};predict={}
    for key,model in models.items():
        budget,meth,name=key
        a="/".join(key);p=model.predict_proba(featurize(rows,budget,meth))[:,1]
        predict[a]=p
        scores[a]={"brier":float(np.mean((p-y)**2)),"intact_false_positive":int(sum(p[i]>=.5 for i,r in enumerate(rows) if r["kind"]=="intact")),"instrument_false_positive":int(sum(p[i]>=.5 for i,r in enumerate(rows) if r["kind"]=="instrument")),"physical_true_positive":int(sum(p[i]>=.5 for i,r in enumerate(rows) if r["kind"]=="physical"))}
    contrasts={}
    for budget in ["fixed_count","fixed_cadence"]:
        for model in ["LR","ET"]:
            key=f"{budget}/{model}"
            p=predict[f"{budget}/COUNT/{model}"];q=predict[f"{budget}/WINDOW/{model}"]
            delta=((p-y)**2-(q-y)**2).reshape(-1,3).mean(axis=1)
            boot=np.random.default_rng(193).integers(0,len(delta),(10000,len(delta)))
            contrasts[key]={"gain":float(delta.mean()),"relative_gain":float(delta.mean()/scores[f"{budget}/COUNT/{model}"]["brier"]),"ci99":[float(x) for x in np.quantile(delta[boot].mean(axis=1),[.005,.995])]}
    return scores,contrasts
def changes(rows):
    out={}
    for k in FIELDS:
        out[k]={}
        for label,pa,pb in [("cadence_same_w_4","4/4","4/1"),("window_same_n96","1/1","4/4"),("window_and_n","1/1","4/1")]:
            paired=[(r["views"][pa]["values"][k],r["views"][pb]["values"][k]) for r in rows]
            both=[(a,b) for a,b in paired if a is not None and b is not None]
            d={"pair_count":len(both),"changed":sum(a!=b for a,b in both)}
            if k!="SpectralRegime":
                d["median_abs_difference"]=float(np.median([abs(a-b) for a,b in both])) if both else None
                if k in DIM:d["sign_flip_d4"]=sum(np.sign(a-4)!=np.sign(b-4) for a,b in both)
            out[k][label]=d
    return out
def analytic():
    # d_eff(s)=4+a+b*s, s=ln(L/L0), exact Q(L)=exp(4s+a*s+b*s²/2)
    s=np.log(np.array([1,2,4,8,16],float));cases=[]
    for a,b in [(-1,0),(1,0),(-1,2/s[-1]),(1,-2/s[-1]),(-2,3/s[-1]),(0,1)]:
        d=4+a+b*s;q=np.exp(4*s+a*s+.5*b*s*s);ref=np.exp(4*s)
        observed=M.scale_tension(np.exp(s),q,ref);rescaled=M.scale_tension(100*np.exp(s),q,ref)
        e=float(np.trapezoid(d-4,s));terminal=float((d[-1]-4)*s[-1])
        mid=M.scale_tension(np.exp(s[:3]),q[:3],ref[:3])["cumulative"]+M.scale_tension(np.exp(s[2:]),q[2:],ref[2:])["cumulative"]
        assert abs(e-observed["cumulative"])<1e-12 and abs(mid-e)<1e-12 and abs(rescaled["cumulative"]-e)<1e-12
        cases.append(dict(a=a,b=float(b),integral=e,terminal=terminal,measured=observed["cumulative"],terminal_d=float(d[-1]),local=observed["local"]))
    return cases
def main():
    p=argparse.ArgumentParser();p.add_argument("stage",choices=["dev","held","replay"]);p.add_argument("--workers",type=int,default=2);args=p.parse_args()
    assert h(ROOT.parent/"TLog_V3_4_0_Universel_Candidate.py")=="e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e"
    if args.stage=="dev":
        rows=run(range(930000,930024),args.workers);dump(ROOT/"DEV.json",rows)
        with (ROOT/"models.pkl").open("wb") as f:pickle.dump(fit(rows),f)
        dump(ROOT/"PREHELD.json",{k:h(ROOT/k) for k in ["PROTOCOL_FR.md","run.py","DEV.json","models.pkl"]})
    else:
        for k,h0 in json.loads((ROOT/"PREHELD.json").read_text()).items():assert h(ROOT/k)==h0
        if args.stage=="held":
            rows=run(range(931000,931032),args.workers);dump(ROOT/"HELD.json",rows)
            with (ROOT/"models.pkl").open("rb") as f:models=pickle.load(f)
            scores,contrasts=assess(rows,models)
            dump(ROOT/"RESULTS.json",{"groups":32,"n_rows":len(rows),"unique_batteries":32*3*5,"scores":scores,"window_vs_count":contrasts,"change_by_field":changes(rows),"analytic":analytic()})
        else:
            rows=run(range(931000,931004),args.workers)
            held=json.loads((ROOT/"HELD.json").read_text())[:12]
            assert rows==held
            dump(ROOT/"REPLAY.json",{"groups":4,"rows":12,"batteries":60,"exact":True})
if __name__=="__main__":main()
