#!/usr/bin/env python3
import argparse
import numpy as np
import s77b as b
H=b.H; W=b.W
MODES=["SIMPLE","RAW29","DROP6","RED_PROBE","COMP_PROBE","COMP_PROBE29"]
def target(rows):return np.array([[np.log(max(q["endpoint_gain"],1e-8)) for q in r["oracle"]] for r in rows])
def data(rows,wi,window):
 x=[]
 for r in rows:
  v,keys,*_=b.feature_row(r,r["views"][wi],window["spec"])
  assert keys==window["keys"];x.append(v)
 return b.transform(x,window["pp"])
def training():
 old=b.load("fit.json"); rows=b.load("DEV.json");y=target(rows)
 out=dict(parent_fit_sha=b.digest(b.HERE/"fit.json"),script_sha=b.digest(b.HERE/"continuous.py"),plan_sha=b.digest(b.HERE/"CONTINUOUS_AMENDMENT.json"),windows={})
 for wi,w in enumerate(W):
  f=old["windows"][str(w)];X=data(rows,wi,f);out["windows"][str(w)]={}
  for k in MODES:
   z=f["fits"][k];out["windows"][str(w)][k]=b.fit_ridge(X,y,z["idx"],z["weights"])
 b.save("continuous_fit.json",out)
def evaluate():
 of=b.load("fit.json");f=b.load("continuous_fit.json");assert f["parent_fit_sha"]==b.digest(b.HERE/"fit.json");assert f["script_sha"]==b.digest(b.HERE/"continuous.py");assert f["plan_sha"]==b.digest(b.HERE/"CONTINUOUS_AMENDMENT.json")
 rows=b.load("HELD.json");y=target(rows);pred={};s={}
 for wi,w in enumerate(W):
  X=data(rows,wi,of["windows"][str(w)]);pred[str(w)]={};s[str(w)]={}
  for k,z in f["windows"][str(w)].items():
   p=(X[:,z["idx"]]*np.array(z["weights"]))@np.array(z["coef"])+np.array(z["intercept"])
   pred[str(w)][k]=p;s[str(w)][k]=dict(mse=np.mean((p-y)**2,axis=0),mae=np.mean(abs(p-y),axis=0))
 l={k:(v[:,1]-y[:,1])**2 for k,v in pred["128"].items()};g=[]
 for i,(a,z) in enumerate([("SIMPLE","RAW29"),("DROP6","RAW29"),("RED_PROBE","COMP_PROBE")]):
  q=b.paired(l[a]-l[z],7710280+i);q.update(left=a,right=z,min_gain=.05);g.append(q)
 order=sorted(range(3),key=lambda i:g[i]["p"]);prev=0
 for rank,i in enumerate(order):
  q=g[i];prev=max(prev,min(1,(3-rank)*q["p"]));q["holm_p"]=prev;q["pass"]=bool(q["gain"]>=.05 and q["ci95"][0]>0 and q["holm_p"]<=.05)
 floor=[sum(r["oracle"][i]["endpoint_gain"]<=1e-8 for r in rows) for i in range(len(H))]
 b.save("continuous_predictions.json",pred);b.save("continuous_results.json",dict(scores=s,gates=g,floor_counts=floor,targets=y))
def main():
 p=argparse.ArgumentParser();p.add_argument("phase",choices=["fit","held","replay"]);p.add_argument("--token");a=p.parse_args()
 if a.phase=="fit":
  assert not (b.HERE/"HELD.json").exists();training()
 elif a.phase=="held":
  assert a.token==b.digest(b.HERE/"continuous_fit.json");evaluate()
 else:
  assert a.token==b.digest(b.HERE/"continuous_fit.json");files=["continuous_predictions.json","continuous_results.json"];before=[(b.HERE/f).read_bytes() for f in files];evaluate();assert before==[(b.HERE/f).read_bytes() for f in files]
  b.save("continuous_replay.json",dict(exact=True,held_refit=False))
if __name__=="__main__":main()
