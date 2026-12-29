#!/usr/bin/env python3
"""Independent readback of frozen evidence, no fit and no model library imports."""
import argparse,gzip,hashlib,json,itertools,math,pathlib,numpy as np
P=argparse.ArgumentParser();P.add_argument("dev");P.add_argument("held");P.add_argument("--out",required=True);a=P.parse_args();D=pathlib.Path(a.dev);H=pathlib.Path(a.held);cnt=0
def r(p):
    with (gzip.open(p,"rt") if p.suffix==".gz" else p.open()) as f:return json.load(f)
def check(x):
    global cnt
    assert bool(x)
    cnt+=1
def finite(x):return isinstance(x,(float,int)) and not isinstance(x,bool) and math.isfinite(x)
def eq(x,y):return x==y or (finite(x) and finite(y) and math.isclose(x,y,rel_tol=2e-12,abs_tol=2e-12))
dev=r(D/"dev_groups.json.gz");nd=r(D/"nulldev_groups.json.gz");nc=r(D/"nullcal_groups.json.gz");neg=r(D/"calneg_groups.json.gz")
held=r(H/"held_groups.json.gz");nh=r(H/"nullheld_groups.json.gz");fit=r(D/"fit.json.gz");pp=r(H/"predictions.json.gz");scores=r(H/"scores.json.gz");alias=r(H/"aliases.json.gz")
groups=[dev,nd,nc,neg,held,nh];check([len(x) for x in groups]==[96,24,48,48,96,64]);ids=[d["id"] for grp in groups for d in grp];check(len(ids)==len(set(ids)));check(len(alias)==12)
names=("micro","meso","macro");ends=(96,160,224);views=("full","raw","trend","residual");chs=("x","y");registry={f[2:] for f in fit["mapping"]["fields"]};check(len(registry)==29)
def vals(g,h,v,c):return {k:d["value"] for k,d in g["views"][h][v][c]["fields"].items()}
for grp in groups:
 for g in grp:
  arr=np.asarray(g["observed"]);check(arr.shape==(2,256));check(np.isfinite(arr).all());check(np.isfinite(np.asarray(g["physical"])).all());check(np.isfinite(np.asarray(g["instrument"])).all())
  for h,e in zip(names,ends):
   check(g["truth"][h]==int(g["family"].startswith("PH") and g["onset"] is not None and g["onset"]<e))
   if h not in g["views"]:check(g["id"].startswith("calneg") and h!="meso");continue
   for v in views:
    row=g["views"][h][v];check(row["n_acquired_total"]==2*e);check(row["support"]==[0 if v=="full" else 32,e]);check(row["warmup_count"]==(0 if v=="full" else 64))
    for c in chs:
     fd=row[c]["fields"];check(set(fd)==registry)
     for k,d in fd.items():
      check(d["typed_contract"]["physical_dimension_certified"] is False)
      check(d["class"] in ("C1","C2","C3","C4"))
      check(d["value"] is None or finite(d["value"]) or (k=="SpectralRegime" and isinstance(d["value"],str)))
      if d["value"] is not None:check(d["status"].startswith("AVAILABLE"))
      check("f/"+k in fit["mapping"]["typed"][d["typed_contract"]["shared_source"]])
for row in alias:
 check(row["truth_a"]["meso"]==1 and row["truth_b"]["meso"]==0);check(row["same_features"] and row["same_predictions"])
 check(hashlib.sha256(np.asarray(row["observed"],dtype="<f8").tobytes()).hexdigest()==row["observed_sha256"])
def score(g,h,v,c):
    st=fit["nullfit"][f"{h}/{v}/{c}"]["stats"];vv=vals(g,h,v,c)
    scores=[abs((vv[k]-med)/scale) for k,(med,scale) in st.items() if finite(vv[k])]
    return max(scores) if scores else None
def pr(s,cal):
    q=[x for x in cal if finite(x)]
    return (1+len([x for x in q if x>=s]))/(1+len(q)) if finite(s) else None
for h,v,c in itertools.product(names,views,chs):
 cell=fit["nullfit"][f"{h}/{v}/{c}"];st=cell["stats"]
 for k,(med,sc) in st.items():
    x=[vals(g,h,v,c)[k] for g in nd];x=[q for q in x if finite(q)];q=np.quantile(x,[.25,.5,.75]);check(eq(med,q[1]));check(eq(sc,(q[2]-q[0])/1.349));check(len(x)>=.6*len(nd))
 for g,s in zip(nc,cell["cal"]):check(eq(score(g,h,v,c),s))
globals_=[]
for i,g in enumerate(nc):
 x=[score(g,h,v,c) for h,v,c in itertools.product(names,views,chs)];s=max(x) if all(finite(y) for y in x) else None;globals_.append(s);check(eq(s,fit["nullfit"]["global"][i]))
nr=r(H/"null_decisions.json.gz")
for g,rr in zip(nh,nr):
 check(g["id"]==rr["id"]);x=[]
 for h,v,c in itertools.product(names,views,chs):
    q=score(g,h,v,c);check(eq(rr["cell_scores"][f"{h}/{v}/{c}"],q));x.append(q)
 s=max(x) if all(finite(y) for y in x) else None;check(eq(rr["score"],s));check(eq(rr["p"],pr(s,globals_)))
def rawfeatures(g,h):
 feat={}
 for c in ("x","y","cross"):
    for k,v in g["warmup"][c].items():feat[f"warm/{c}/s/{k}"]=v
 for v in views:
    row=g["views"][h][v]
    for k,z in row["cross"].items():feat[f"{v}/cross/s/{k}"]=z
    for c in chs:
      prefix=f"{v}/{c}/"
      for k,z in row[c]["simple"].items():feat[prefix+"s/"+k]=z
      vv=vals(g,h,v,c)
      for k,z in vv.items():feat[prefix+"f/"+k]=z
      s=score(g,h,v,c);feat[prefix+"null_score"]=s;feat[prefix+"null_rank"]=pr(s,fit["nullfit"][f"{h}/{v}/{c}"]["cal"])
      feat[prefix+"availability"]=sum(x is not None for x in vv.values())/29;feat[prefix+"continuity"]=1
 return feat
def matrix(gs,h):
 fs=[rawfeatures(g,h) for g in gs];out=[]
 for k,t,arg in fit["transforms"][h]["defs"]:
    aa=[f.get(k) for f in fs]
    if t=="cat":z=[x==arg for x in aa]
    elif t=="mask":z=[x is None or (not finite(x) and not isinstance(x,str)) for x in aa]
    else:
      med,sc=arg;z=[max(-10,min(10,(v-med)/sc)) if finite(v) else 0 for v in aa]
    out.append(z)
 return np.asarray(out,float).T
def predict(x,m):
 rows=x[:,m["idx"]]
 if m["products"]:rows=np.column_stack([rows]+[np.clip(x[:,a]*x[:,b],-10,10) for a,b in m["products"]])
 z=m["intercept"]+rows@np.asarray(m["beta"])
 return 1/(1+np.exp(-np.clip(z,-700,700)))
actual={}
for h in names:
 X=matrix(held,h)
 Xn=matrix(neg,h) if h=="meso" else None
 for key,model in fit["models"].items():
    if not key.startswith(h+"/"):continue
    yp=predict(X,model);actual[key]=yp
    for i,p in enumerate(pp):check(p["id"]==held[i]["id"]);check(eq(yp[i],p["predictions"][key]))
    if key in fit["thresholds"]:
      th=fit["thresholds"][key];cal=sorted(predict(Xn,model));check(th["rank"]==math.ceil(.9*(len(cal)+1)));check(eq(th["threshold"],cal[th["rank"]-1]))
      for x,y in zip(cal,th["scores"]):check(eq(x,y))
    _,t,*_=key.split("/");yy=np.asarray([g["truth"][t] for g in held]);loss=(yp-yy)**2
    check(eq(loss.mean(),scores["model_scores"][key]["all"]["Brier"]))
    if key in fit["thresholds"]:
        alert=yp>fit["thresholds"][key]["threshold"];tab=scores["model_scores"][key]["all"];check(tab["TP"]==int((alert&(yy==1)).sum()));check(tab["FP"]==int((alert&(yy==0)).sum()))
    if names.index(h)<names.index(t):
      mask=np.asarray([g["truth"][h]==0 for g in held]);check(eq(loss[mask].mean(),scores["model_scores"][key]["at_risk"]["Brier"]))
for i,g in enumerate(scores["gates"][:5]):
 aa=g["comparator"];bb=g["candidate"];h,t,*_=aa.split("/");y=np.asarray([x["truth"][t] for x in held])
 mask=np.asarray([x["truth"][h]==0 for x in held]) if i==4 else np.ones(len(held),bool)
 d=((actual[aa]-y)**2-(actual[bb]-y)**2)[mask];check(eq(d.mean(),g["gain"]));check(g["n"]==len(d));check(g["passed"]==(g["holm"]<=.05 and g["gain"]>=.01 and g["ci95"][0]>0))
for dr in (D,H):
 st=r(dr/"startup_control.json");x=np.asarray(st["rows"]);check(x.shape==(256,2));check(np.allclose(x.var(axis=0,ddof=1),st["variance_unbiased"],rtol=1e-14));check(np.allclose((x*x).mean(axis=0),st["second_moment"],rtol=1e-14))
 check(eq(st["expected_ratio"],1.275/(65*66/(64*63))))
summary={"assertions":cnt,"models":len(fit["models"]),"predictions":len(pp)*len(fit["models"]),"groups":[len(g) for g in groups],"alias_pairs":len(alias),"all_passed":True}
pathlib.Path(a.out).write_text(json.dumps(summary,sort_keys=True)+"\n");print(summary)
