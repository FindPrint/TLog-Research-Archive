"""Arithmetic check of the pre-HELD auxiliary complete raw prefix; descriptive only."""
import pathlib,json,gzip,math
import numpy as np
P=pathlib.Path(__file__).parent
def load(p):
 p=P/p
 with (gzip.open(p,"rt") if p.suffix==".gz" else open(p)) as f:return json.load(f)
count=0;md=0.
def ck(b):
 global count;count+=1;assert b
def close(x,y):
 global count,md;count+=1;md=max(md,abs(x-y));assert math.isclose(x,y,rel_tol=1e-10,abs_tol=1e-10)
def good(v):return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)
def predict(mod,f):
 x=[]
 for s in mod["stats"]:
  z=f.get(s["feature"]);ok=good(z)
  if s["scale"] is not None:x.append(max(-20.,min(20.,(z-s["median"])/s["scale"])) if ok else 0.)
  if s["mask"]:x.append(float(not ok))
 u=mod["intercept"]+math.fsum(a*b for a,b in zip(x,mod["beta"]));return 1/(1+math.exp(-max(-700.,min(700.,u))))
origD=load("dev/dev_groups.json.gz");origH=load("held/held_groups.json.gz");origC=load("dev/cal_neg_groups.json.gz")
d=load("supplement_dev/dev_features.json.gz");h=load("supplement_held/held_features.json.gz");c=load("supplement_dev/cal_features.json.gz")
f=load("supplement_dev/fit.json");pred=load("supplement_held/predictions.json.gz");score=load("supplement_held/scores.json")
ck(len(d)==len(h)==108);ck(len(c)==48);ck(len(f["models"])==18)
for orig,aux in [(origD,d),(origH,h),(origC,c)]:
 for a,g in zip(orig,aux):
  ck(a["id"]==g["id"] and a["truth"]==g["truth"])
  for hh,end in zip(("micro","meso","macro"),(112,176,240)):
   if hh not in g["h"]:continue
   r=g["h"][hh];x=np.array(a["observed"][:end]);ck(r["support"]==[0,end]);ck(r["n"]==len(x));close(r["features"]["s/mean"],np.mean(x));close(r["features"]["s/std"],np.std(x))
for k,v in f["thresholds"].items():
 p=sorted(predict(f["models"][k],g["h"]["meso"]["features"]) for g in c)
 for a,b in zip(p,v["scores"]):close(a,b)
 ck(v["rank"]==45);close(v["threshold"],p[v["rank"]-1])
for a,b in zip(h,pred):
 ck(a["id"]==b["id"])
 for k,mod in f["models"].items():close(predict(mod,a["h"][k.split("/")[0]]["features"]),b["predictions"][k])
for k,v in score.items():
 y=[g["truth"][k.split("/")[1]] for g in pred];p=[g["predictions"][k] for g in pred]
 close(math.fsum((a-b)**2 for a,b in zip(y,p))/len(y),v["Brier"])
 if k in f["thresholds"]:
  z=f["thresholds"][k]["threshold"];alert=[a>z for a in p]
  close(v["FP"],sum(a and not b for a,b in zip(alert,y)));close(v["TP"],sum(a and b for a,b in zip(alert,y)))
print(json.dumps({"status":"PASS","assertions":count,"max_abs_difference":md,"models":18,"held_predictions":1944},indent=2))
