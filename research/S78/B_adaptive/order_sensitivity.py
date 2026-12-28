"""Separate pre-HELD order-invariant common-model sensitivity."""
import s78b as b
from sklearn.linear_model import LogisticRegression
import numpy as np
from pathlib import Path
import argparse,json
def features(r,p,k,T,Y):
    q=r["policy"][p]
    hist=[(a,np.asarray(z)) for a,z in zip(q["actions"][:k],q["traces"][:k])]
    x=[]
    for a in range(4):
        z=[b.blocks(v) for a0,v in hist if a0==a]
        x.append(len(z));x.extend(np.mean(z,axis=0).tolist() if z else [None]*8)
    x.append(b.logodds(hist,T,Y))
    # Reversing existing observations must preserve representation up to roundoff.
    v=[]
    for a in range(4):
        zs=[b.blocks(z) for a0,z in reversed(hist) if a0==a]
        v.append(len(zs));v.extend(np.mean(zs,axis=0).tolist() if zs else [None]*8)
    v.append(b.logodds(list(reversed(hist)),T,Y))
    assert np.allclose(np.array(x,float),np.array(v,float),rtol=1e-10,atol=1e-10,equal_nan=True)
    return x
def fit(a,labels):
    a=np.array(a,float);good=np.isfinite(a);m=np.array([np.median(a[good[:,i],i]) if good[:,i].any() else 0 for i in range(a.shape[1])])
    mfull=np.where(good,a,m);mu=mfull.mean(axis=0);sd=mfull.std(axis=0);ok=sd>1e-10*np.maximum(1,np.abs(mu));sd=np.where(ok,sd,1)
    z=np.where(ok,(mfull-mu)/sd,0);clf=LogisticRegression(C=.2,max_iter=3000,solver="lbfgs",random_state=0,tol=1e-10).fit(z,labels,sample_weight=np.ones(len(labels))/len(b.POL))
    return {"median":m.tolist(),"mean":mu.tolist(),"sd":sd.tolist(),"qualified":ok.tolist(),"coef":clf.coef_[0].tolist(),"intercept":float(clf.intercept_[0])}
def pred(x,f):
    a=np.array(x,float);a=np.where(np.isfinite(a),a,f["median"]);z=np.where(f["qualified"],(a-f["mean"])/f["sd"],0.)
    return float(b.expit(z@f["coef"]+f["intercept"]))
def main():
    a=argparse.ArgumentParser();a.add_argument("mode",choices=["fit","held"]);a=a.parse_args()
    R=b.load("REF.json");T=np.array(R["templates"]);Y=np.array(R["labels"])
    if a.mode=="fit":
        assert not (b.HERE/"HELD.json").exists()
        D=b.load("DEV.json");f={}
        for k in (2,4):
            X=[features(r,p,k,T,Y) for r in D for p in b.POL];y=[r["truth"] for r in D for p in b.POL]
            f[str(k)]=fit(X,y)
        b.dump("order_fit.json",{"fits":f,"script_sha":b.sha("order_sensitivity.py"),"plan_sha":b.sha("ORDER_SENSITIVITY_PLAN.json"),"primary_fit_sha":b.sha("fit.json"),"dev_sha":b.sha("DEV.json"),"ref_sha":b.sha("REF.json")})
        print(b.sha("order_fit.json"))
    else:
        f=b.load("order_fit.json");assert f["script_sha"]==b.sha("order_sensitivity.py") and f["plan_sha"]==b.sha("ORDER_SENSITIVITY_PLAN.json") and f["primary_fit_sha"]==b.sha("fit.json") and f["dev_sha"]==b.sha("DEV.json") and f["ref_sha"]==b.sha("REF.json")
        H=b.load("HELD.json");pp=[{p:{str(k):pred(features(r,p,k,T,Y),f["fits"][str(k)]) for k in (2,4)} for p in b.POL} for r in H]
        b.dump("order_predictions.json",pp);ss={}
        subsets={"clean":lambda r:not r["alias"],"alias":lambda r:r["alias"],"clean_OOD":lambda r:not r["alias"] and r["family"] in ("lower","spiral","oblique"),"clean_common_factorial":lambda r:not r["alias"] and all(r["policy"][p]["declared_rank"]==4 for p in ("JOINT","CLASSICAL","RANDOM_BALANCED","FIXED_FACTORIAL"))}
        for s,fn in subsets.items():
            ii=[i for i,r in enumerate(H) if fn(r)];yy=np.array([H[i]["truth"] for i in ii]);ss[s]={}
            for p in b.POL:
                ss[s][p]={}
                for k in ("2","4"):
                    ps=np.array([pp[i][p][k] for i in ii]);ss[s][p][k]={"n":len(ii),"brier":float(np.mean((ps-yy)**2)) if ii else None,"errors":int(np.sum((ps>=.5)!=yy))}
        b.dump("order_results.json",{"fit_sha":b.sha("order_fit.json"),"held_sha":b.sha("HELD.json"),"scores":ss,"prediction_sha":b.sha("order_predictions.json"),"descriptive_only":True,"order_invariance_checks":len(H)*len(b.POL)*2})
if __name__=="__main__":main()
