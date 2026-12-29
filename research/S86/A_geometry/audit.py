"""Independent held-score and gate reconstruction; 14 individual deterministic geometries regenerated."""
import os
os.environ["OMP_NUM_THREADS"]=os.environ["OPENBLAS_NUM_THREADS"]=os.environ["MKL_NUM_THREADS"]="1"
import pathlib,json,gzip,zipfile,hashlib,itertools
import numpy as np
P=pathlib.Path(__file__).resolve().parent
def rd(k):
 p=P/k;return json.loads(gzip.decompress(p.read_bytes()) if p.suffix==".gz" else p.read_bytes())
def main():
 ncheck=0
 def check(v):
  nonlocal ncheck
  assert v,ncheck;ncheck+=1
 with zipfile.ZipFile(P/"S86_A_PREHELD.zip") as z:
  check(z.testzip() is None)
  for k,h in json.loads(z.read("MANIFEST.json")).items():check(hashlib.sha256((P/k).read_bytes()).hexdigest()==h)
 for split in ["dev","held"]:
  gs=rd(split+".json.gz");check(sorted(tuple(g["id"]) for g in gs)==list(itertools.product(range(14),range(8))))
  for g in gs:
   check(set(g["views"])=={a+"/"+h for a in ["low","high"] for h in ["micro","meso","macro"]})
   for w in g["views"].values():
    check(len(w["projection"])==29)
    check(w["simple"]["rank"]<=w["simple"]["ambient"])
 gs=rd("held.json.gz");f=rd("fit.json.gz");r=rd("pred.json.gz");s=rd("summary.json")
 for v,fit in f.items():
  rows=[]
  for g in gs:
   u=g["views"][v];d={}
   for k,t,arg in fit["defs"]:
    p,key=k.split("/",1)
    if p=="s":x=u["simple"][key]
    elif p=="g":x=u["geom"][key]
    elif p=="p":x=u["projection"][key]["value"]
    else:
     seq=list(u["geom"].values()) if key=="avail_g" else [w["value"] for w in u["projection"].values()]
     x=sum(e is not None for e in seq)
    if t=="num":z=max(-10.,min(10.,(x-arg[0])/arg[1])) if isinstance(x,(float,int)) else 0.
    elif t=="mask":z=float(x is None)
    else:z=float(x==arg)
    d[len(d)]=z
   rows.append(list(d.values()))
  X=np.asarray(rows)
  for k,fitm in fit["models"].items():
   pp=np.sum(X[:,fitm["indices"]]*np.array(fitm["coef"]),axis=1)+fitm["intercept"]
   check(np.max(abs(pp-np.asarray(r[v][k])))<1e-10)
  for k in gs[0]["views"][v]["geom"]:
   raw=[g["views"][v]["geom"][k] for g in gs]
   check(raw==r[v]["raw/"+k])
   if k in fit["calibrators"]:
    a,b=fit["calibrators"][k];check([None if x is None else a+b*x for x in raw]==r[v]["cal/"+k])
  truth=np.array([g["D"] for g in gs])
  for k,pp in r[v].items():
   q=np.asarray([np.nan if p is None else p for p in pp]);ok=np.isfinite(q)
   check(abs(float(ok.mean())-s["metrics"][v][k]["coverage"])<1e-15)
   if ok.any():check(abs(np.abs(q[ok]-truth[ok]).mean()-s["metrics"][v][k]["mae"])<1e-12)
 check(s["passed"]==sum(x["pass"] for x in s["gates"]))
 import run
 run.init()
 for g in gs:
  if g["id"][1]==0:check(run.task(("held",*g["id"]))==g)
 print(json.dumps({"assertions":ncheck,"regenerated_groups":14,"scores_tolerance":1e-10},sort_keys=True))
if __name__=="__main__":main()
