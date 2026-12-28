"""Independent check of continuous supplemental fit/results, using audited feature reconstruction."""
import runpy,json,pathlib,numpy as np
a=runpy.run_path(str(pathlib.Path(__file__).with_name("audit_s77b.py")))
load=a["load"];f=load("continuous_fit.json");of=load("fit.json");dev=a["dev"];held=a["held"];transform=a["transformed"];W=a["W"]
assert f["parent_fit_sha"]==a["sha"]("fit.json") and f["script_sha"]==a["sha"]("continuous.py") and f["plan_sha"]==a["sha"]("CONTINUOUS_AMENDMENT.json")
def truth(rows):return np.log(np.maximum(np.array([[x["endpoint_gain"] for x in r["oracle"]] for r in rows],float),1e-8))
train=truth(dev);test=truth(held);pred=load("continuous_predictions.json");result=load("continuous_results.json");maxerr=0.;maxgrad=0.;count=0
for wi,w in enumerate(W):
 X=transform(dev,wi,of["windows"][str(w)]);Xt=transform(held,wi,of["windows"][str(w)])
 for name,z in f["windows"][str(w)].items():
  cols=z["idx"];weights=np.array(z["weights"]);coef=np.array(z["coef"]);ic=np.array(z["intercept"])
  base=of["windows"][str(w)]["fits"][name];assert cols==base["idx"] and z["weights"]==base["weights"]
  x=X[:,cols]*weights;xt=Xt[:,cols]*weights;r=x@coef+ic-train
  grad=max(np.max(abs(x.T@r+8*coef)),np.max(abs(r.sum(axis=0))));assert grad<1e-7;maxgrad=max(maxgrad,float(grad))
  y=xt@coef+ic;err=float(np.max(abs(y-np.array(pred[str(w)][name]))));assert err<1e-10;maxerr=max(maxerr,err);count+=y.size
  assert np.allclose(np.mean((y-test)**2,axis=0),result["scores"][str(w)][name]["mse"],rtol=1e-12,atol=1e-12)
  assert np.allclose(np.mean(abs(y-test),axis=0),result["scores"][str(w)][name]["mae"],rtol=1e-12,atol=1e-12)
q={k:(np.array(v)[:,1]-test[:,1])**2 for k,v in pred["128"].items()}
for i,(l,r) in enumerate([("SIMPLE","RAW29"),("DROP6","RAW29"),("RED_PROBE","COMP_PROBE")]):
 d=q[l]-q[r];obs=float(d.mean());rng=np.random.default_rng(7710280+i);boots=d[rng.integers(0,len(d),(4000,len(d)))].mean(axis=1);perm=(rng.choice([-1,1],(19999,len(d)))*d).mean(axis=1)
 g=result["gates"][i];assert abs(obs-g["gain"])<1e-10 and np.allclose(np.quantile(boots,[.025,.975]),g["ci95"],atol=1e-10) and abs((1+np.sum(perm>=obs))/20000-g["p"])<1e-12
order=sorted(range(3),key=lambda i:result["gates"][i]["p"]);prev=0
for rank,i in enumerate(order):
 g=result["gates"][i];prev=max(prev,min(1,(3-rank)*g["p"]));assert prev==g["holm_p"] and g["pass"]==bool(g["gain"]>=.05 and g["ci95"][0]>0 and g["holm_p"]<=.05)
out={"predictions":count,"max_KKT":maxgrad,"max_prediction_difference":maxerr,"gates_recomputed":3,"held_refit":False}
pathlib.Path(__file__).with_name("audit_continuous.json").write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
print(json.dumps(out))
