"""Independent scoring implementation; no fitting. Optional eight blinded group replays."""
import os
os.environ["OMP_NUM_THREADS"]=os.environ["OPENBLAS_NUM_THREADS"]=os.environ["MKL_NUM_THREADS"]="1"
import gzip,json,hashlib,pathlib,zipfile,sys,itertools
import numpy as np
P=pathlib.Path(__file__).resolve().parent
def read(name):
 return json.loads(gzip.decompress((P/name).read_bytes()) if name.endswith(".gz") else (P/name).read_bytes())
def main():
 tests=0
 def check(ok):
  nonlocal tests
  assert ok,tests
  tests+=1
 with zipfile.ZipFile(P/"S85_A_PREHELD.zip") as z:
  check(z.testzip() is None)
  for k,v in json.loads(z.read("MANIFEST.json")).items():check(hashlib.sha256((P/k).read_bytes()).hexdigest()==v)
 for split,reps in (("dev",12),("cal",16),("held",16)):
  g=read(split+".json.gz")
  check(sorted(tuple(v["group"]) for v in g)==sorted(itertools.product(range(reps),[0,1],[0,1],[0,1])))
  for v in g:
   for row in v["views"].values():
    for chan in row.values():check(len(chan["fields"])==29)
 gs=read("held.json.gz"); fits=read("fit.json.gz"); rs=read("results.json.gz")
 y=np.asarray([v["group"][1:] for v in gs])
 def matrix(gs,h,mode,defs):
  X=[]
  for g in gs:
   row=g["views"][h];chans={"first":row["y"],"second":row["r" if mode=="red" else "z"]}
   cells=[]
   for key,kind,arg in defs:
    a,*parts=key.split("/"); chan=chans[a]
    if parts[0]=="available":v=sum(q["value"] is not None for q in chan["fields"].values())/29
    elif parts[0]=="f":v=chan["fields"][parts[1]]["value"]
    else:v=chan["simple"][parts[1]]
    if kind=="mask":cells.append(float(v is None))
    elif kind=="cat":cells.append(float(v==arg))
    elif v is None or not isinstance(v,(float,int)):cells.append(0.)
    else:cells.append(max(-10,min(10,(v-arg[0])/arg[1])))
   X.append(cells)
  return np.asarray(X)
 cal=read("cal.json.gz");cy=np.asarray([v["group"][1:] for v in cal])
 for k,v in fits.items():
  mode,h=k.split("/");cx=matrix(cal,h,mode,v["defs"])
  for name,f in v["fits"].items():
   j=int(name.rsplit("/",1)[-1]);cp=1/(1+np.exp(-np.clip(np.sum(cx[:,f["indices"]]*np.array(f["coef"]),axis=1)+f["bias"],-40,40)))
   neg=np.sort(cp[cy[:,j]==0]);rank=int(np.ceil(.95*(len(neg)+1)));q=neg[rank-1] if rank<=len(neg) else 1.
   check(abs(q-f["threshold"])<1e-12)
  for target in ("micro","meso","macro"):
   X=matrix(gs,target,mode,v["defs"])
   for name,f in v["fits"].items():
    rr=rs[k+"/"+target+"/"+name];j=int(name.rsplit("/",1)[-1]);t=y[:,j]
    p=1/(1+np.exp(-np.clip(np.sum(X[:,f["indices"]]*np.array(f["coef"]),axis=1)+f["bias"],-40,40)))
    check(np.max(abs(p-np.asarray(rr["prediction"])))<1e-12)
    # Threshold and decisions checked on recorded predictions to avoid a floating point equality tie when BLAS reduction changes last bit.
    p=np.asarray(rr["prediction"]);pos=p>f["threshold"];neg=p<.2;cov=pos|neg
    check(abs(np.mean((p-t)**2)-rr["brier"])<1e-14)
    check(int(np.sum((p>=.5)!=t))==rr["errors"])
    check(float(np.mean(pos[t==0]))==rr["fpr"])
    check(float(np.mean(pos[t==1]))==rr["tpr"])
    check(float(np.mean(cov))==rr["coverage"])
    check(float(np.mean(pos[cov]!=t[cov]))==rr["risk"] if cov.any() else rr["risk"] is None)
 import run
 run.init()
 for g in [q for q in gs if q["group"][0]==0]:
  check(run.task(("held",*g["group"]))==g)
 check(read("alias.json")==run.alias())
 print(json.dumps({"assertions":tests,"exact_eight_group_regenerations":True,"max_tolerance_probability":1e-12,"model_scores_independent":len(rs),"cal_thresholds_independent":sum(len(x["fits"]) for x in fits.values())},sort_keys=True))
if __name__=="__main__":main()
