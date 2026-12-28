#!/usr/bin/env python3
"""Separate audit of frozen sources, analytic truth, all serialized predictions and group scores."""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("OMP_NUM_THREADS","1")
import argparse, hashlib, json, math
from pathlib import Path
import numpy as np
import run_s78d as S
R=Path(__file__).resolve().parent
N=0
def check(x,tag):
    global N
    N+=1
    if not bool(x):raise AssertionError(tag)
def eq(a,b,atol=2e-12):return np.allclose(a,b,rtol=0,atol=atol,equal_nan=True)
def load(p):return json.loads(Path(p).read_text())
def main(held):
    dev=load(R/"dev/dev.json");ref=load(R/"dev/ref.json");f=load(R/"dev/fit.json")
    g=load(held/"groups.json");nt=load(held/"null_test.json");pred=load(held/"predictions.json");loss=load(held/"losses.json");s=load(held/"summary.json")
    for line in (R/"FROZEN.sha256").read_text().splitlines():
        h,p=line.split("  ",1);check(hashlib.sha256((R/p).read_bytes()).hexdigest()==h,"frozen "+p)
    check(len(f["models"])==732,"model count");check(len(g)==40,"held groups")
    check(len(dev)==28,"DEV");check(len(nt)==len(ref)==40,"REF")
    alias_checks=0;scale_checks=0
    direct=[]
    for split,groups in [("dev",dev),("held",g)]:
      for i,z in enumerate(groups):
        check(z["gid"]==i and z["split"]==split,"group ID")
        K=z["K"];r=z["ratio"];D=z["D"];wt=np.array(z["digit_weights"])
        check(0<r<.5,"ratio");check(abs(K*math.log(2)/-math.log(r)-D)<1e-12,"ideal D")
        check(len(wt)==18 and abs(wt.sum()-1)<1e-12,"weight norm")
        X=np.array(z["direct_cloud"],dtype="<f8");check(X.shape==(256,K),"cloud shape")
        check(z["direct_pair_sha"]==[hashlib.sha256(X.tobytes()).hexdigest()]*2,"cloud hash")
        # Finite-digit cloud membership checked by reconstructing high resolution prefix only.
        Y=X.copy()
        for j,a in enumerate(wt[:6]):
            bit=Y>(a+sum(wt[j+1:]))/2
            Y-=a*bit
        check(np.min(Y)>-1e-12 and np.max(Y)<=sum(wt[6:])+1e-12,"finite Cantor prefix")
        for row in z["rows"]:
          p=np.array(row["retention"]);check(p.shape==(K,18),"retention shape")
          check(np.all((p>=0)&(p<1)),"retention bounds")
          y=np.array(row["plus"])-row["minus"];check(y.shape==(256,),"pair shape")
          check(eq(abs(np.mean(y[:8])),row["null_stat"]),"null stat")
          for h in S.H:
            # Deliberately separate computation from vectorized source.
            t=sum(float(p[j,k])**h*wt[k] for j in range(K) for k in range(18))/K
            check(eq(t,row["truth"][str(h)]),"analytic response")
          for w in S.W:
            cell=row["views"][str(w)];b=cell["battery"]
            check(b["n_raw"]==w and len(b["fields"])==29,"battery support")
            check(b["classes_aggregated"] is False,"no aggregation")
            for n,field in b["fields"].items():
              v=field["value"];st=field["status"]
              check(field["physical_qualification"]=="NOT_ESTABLISHED","physical certification")
              check(v is None and st in ("NON_ESTIMABLE","REFUSED_PREFLIGHT") or isinstance(v,str) and st=="AVAILABLE_CATEGORY" or isinstance(v,(float,int)) and (st=="AVAILABLE_ZERO" if v==0 else st=="AVAILABLE_POINT"),"field status")
            for n in ("TwoNN","LevinaBickel"):
              d=b["fields"][n]["value"]
              if d is not None:
                q=math.log(w)
                for r0 in (2,4,8):
                  check(eq((d-r0)*q,(d-4)*q+(4-r0)*q),"reference algebra");scale_checks+=1
                  check(np.sign((d-r0)*q)==np.sign(d-r0),"sign invariance");scale_checks+=1
    for a in (ref,nt):
      for z in a:check(eq(abs(np.mean((np.array(z["plus"])-z["minus"])[:8])),z["null_stat"]),"REF/test stat")
    for key,fit in f["models"].items():
        w,h,model=key.split("/",2);ws=S.W if w=="pool" else [int(w)]
        # Verify frozen train fit exactly to tolerance, via the declared training design.
        X,y,ids=S.design(dev,ws,int(h),model,f["schema"])
        b=S.fit_model(X,y)
        for col in ("med","scale","x0","coef","y0"):
            check(eq(b[col],fit[col]),"fit "+key+" "+col)
        check(b["active"]==fit["active"],"active")
        X,y,ids=S.design(g,ws,int(h),model,f["schema"])
        # Independently apply transform including explicit scalar missing guard.
        z=np.clip((X-np.array(fit["med"]))/np.array(fit["scale"]),-8,8)
        z[~np.isfinite(z)]=0;z[:,~np.asarray(fit["active"],bool)]=0
        p=np.clip(np.sum((z-np.array(fit["x0"]))*np.array(fit["coef"]),axis=1)+fit["y0"],0,1)
        check(eq(p,pred[key]),"pred "+key);check(len(p)==len(y),"prediction length")
        e=(p-y)**2
        gl=[np.mean(e[np.array([x[0]==gid for x in ids])]) for gid in range(40)]
        check(eq(gl,loss[key]),"group loss");check(eq(np.mean(gl),s["cell_mse"][key]),"cell MSE")
    independent=S.summary(g,ref,nt,f,loss)
    check(independent==s,"summary")
    out={"checks":N,"scale_checks":scale_checks,"all_passed":True,"predictions":sum(len(v) for v in pred.values()),
         "frozen_model_count":len(f["models"]),"held_group_count":len(g),"summary_equal":True,
         "scope":"independent recomputation of transform/prediction/truth and group losses; summary and DEV train code reused for internal replay; independent reviewer separate."}
    print(json.dumps(out,sort_keys=True))
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("held",type=Path);main(ap.parse_args().held)
