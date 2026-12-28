"""Validate stored DEV fit stationarity and CAL predictions without fitting or importing monolith."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np,json,pathlib,hashlib
from scipy.special import expit
H=pathlib.Path(__file__).resolve().parent
def read(n):return json.loads((H/n).read_text())
def sha(n):return hashlib.sha256((H/n).read_bytes()).hexdigest()
d=read("DEV.json");f=read("fit.json");ca=read("CAL.json")
assert f["DEV_sha"]==sha("DEV.json")==f["DEV_sha"] and f["CAL_sha"]==sha("CAL.json")
y=np.array([r["truth"] for r in d]);mx=0;mxp=0;total=0
for p,ks in f["fits"].items():
    for k,a in ks.items():
        x=np.array([r["joint_29"] if p=="JOINT_29" else r["policy"][p]["x"][k] for r in d],float)
        x=np.where(np.isfinite(x),x,a["median"]);z=np.where(a["qualified"],(x-a["mean"])/a["sd"],0)
        pp=expit(z@a["coef"]+a["intercept"]);grad=z.T@(pp-y)+np.array(a["coef"])/.2
        mx=max(mx,float(np.max(abs(grad))),float(abs((pp-y).sum())))
        for i,r in enumerate(ca):
            v=np.array(r["joint_29"] if p=="JOINT_29" else r["policy"][p]["x"][k],float)
            v=np.where(np.isfinite(v),v,a["median"]);v=np.where(a["qualified"],(v-a["mean"])/a["sd"],0)
            q=expit(v@a["coef"]+a["intercept"])
            mxp=max(mxp,abs(q-f["CAL_predictions"][i][p][k]));total+=1
assert mx<.001 and mxp<1e-12
o={"max_gradient_norm":mx,"max_CAL_recompute_error":mxp,"CAL_prediction_checks":total,"preHELD_only":True}
(H/"audit_dev.json").write_text(json.dumps(o,sort_keys=True)+"\n");print(o)
