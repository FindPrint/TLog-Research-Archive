"""Independent recurrence/label, serialized feature-order/fit and gate check, no source import."""
import os
for k in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):os.environ[k]="1"
import hashlib,json,math,itertools,ast,pathlib
import numpy as np
HERE=pathlib.Path(__file__).resolve().parent
def load(n):return json.loads((HERE/n).read_text())
def sha(n):return hashlib.sha256((HERE/n).read_bytes()).hexdigest()
P=load("protocol.json");assert sha("monolith.py")==P["source_sha256"]
# Source AST is used only to retrieve literal historical group field names, not executed.
astree=ast.parse((HERE/"monolith.py").read_text());groups=None
for node in astree.body:
 if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="V25_BATTERY_CLASSES" for t in node.targets):groups=list(ast.literal_eval(node.value).values());break
assert groups is not None
names=sum([list(g) for g in groups],[]);assert len(names)==29
W=P["windows"];H=P["horizons"];DT=P["dt"];CUT=P["cutoff"]
fit=load("fit.json");dev=load("DEV.json");ref=load("REF.json");held=load("HELD.json")
assert fit["script_sha"]==sha("s77b.py") and fit["protocol_sha"]==sha("protocol.json") and fit["source_sha"]==sha("monolith.py")
assert len(dev)==64 and len(held)==64 and len(ref)==32
checks=0;max_step=0.;max_kkt=0.;max_pred=0.;max_pre=0.
def chk(c):
 global checks
 assert c;checks+=1
def near(a,b,tol=1e-10):
 return bool(np.allclose(np.array(a,float),np.array(b,float),rtol=tol,atol=tol,equal_nan=True))
def step(prev,force,spec):
 a,b,r,fb,nonlinear=spec;x,y=prev
 # Equivalent analytic formula using expm1, independent recurrence implementation.
 ux=x*math.exp(a*DT)/math.sqrt(1+(b/a)*x*x*math.expm1(2*a*DT))
 return np.array([ux+.35*DT*(math.tanh(y) if nonlinear else y)+force[0],r*y+fb*DT*math.sin(x)+force[1]])
for split,rows in [("DEV",dev),("HELD",held)]:
 for g,row in enumerate(rows):
  chk(row["gid"]==g and row["split"]==split)
  chk(row["bits"]==list(list(itertools.product([0,1],repeat=6))[g]))
  state=np.array(row["truth_state_pre"]);force=np.array(row["forcing"]);twin=np.array(row["twin"])
  amp=row["intervention"]["amp"];unit=np.array(row["intervention"]["unit"])
  chk(amp in (.45,.9) and np.linalg.norm(unit)==1 and row["intervention"]["t"]==CUT)
  for j in range(1,len(state)):
   err=np.max(abs(step(state[j-1],force[j],row["latent_spec"])-state[j]));max_step=max(max_step,err);chk(err<1e-12)
  for d in range(3):
   chk(near(twin[d,0],state[-1]+amp*unit*d,1e-13))
   for j in range(1,twin.shape[1]):
    err=np.max(abs(step(twin[d,j-1],force[CUT+j],row["latent_spec"])-twin[d,j]));max_step=max(max_step,err);chk(err<1e-12)
  for wi,h in enumerate(H):
   delta=twin[1,1:h+1]-twin[0,1:h+1];delta2=twin[2,1:h+1]-twin[0,1:h+1]
   rms=math.sqrt(float(np.sum(delta*delta)/h));rms2=math.sqrt(float(np.sum(delta2*delta2)/h))
   radius=max(math.hypot(*p) for p in twin[1,1:h+1]);r=rms2/(2*rms) if rms>1e-12 else None
   cross=any(a[0]*b[0]<0 and abs(a[0]-b[0])>.2 for a,b in zip(twin[1,1:h+1],twin[0,1:h+1]))
   endpoint=math.hypot(*delta[-1])/amp;coord=[max(abs(d[j]) for d in delta)/amp for j in range(2)]
   label=[int(radius>1.8),int(r is not None and r<.8),int(cross),int(endpoint<.25),int(min(coord)>.25),int(endpoint>1.3)]
   chk(label==row["targets"][wi]);o=row["oracle"][wi]
   chk(near([radius,r,endpoint,*coord,rms,rms2],[o["max_radius"],o["dose_ratio"],o["endpoint_gain"],*o["coord_peak_per_amp"],o["rms"],o["rms_double"]]))
  chk(len(row["observed"])==CUT and len(row["probeA"])==2 and len(row["probeComp"])==2 and len(row["probeRed"])==2)
  for wi,w in enumerate(W):
   v=row["views"][wi];chk(v["w"]==w and v["cutoff"]==CUT and set(v["qualified"]["fields"])==set(names))
# Rebuild feature schema from saved fields, independent of s77b.
statuses=["AVAILABLE_POINT","AVAILABLE_ZERO","AVAILABLE_CATEGORY","NON_ESTIMABLE","REFUSED_PREFLIGHT"]
snames=["mean","std","median","mad","range","q10","q90","diff_std","lag1","diff_abs","net_change","half_level_shift","positive_fraction","finite_fraction"]
def num(k,choices):
 for j in choices:
  z=k.get(j)
  if isinstance(z,(int,float)) and np.isfinite(z):return z
 return None
def values_for(row,v,fs):
 vals={f"S:{n}":x for n,x in zip(snames,v["simple"])}
 vals["S:amplitude"]=row["intervention"]["amp"]
 for i in range(4):vals[f"S:direction{i}"]=float(row["intervention"]["direction"]==i)
 for n in names:
  f=v["qualified"]["fields"][n];y=f["value"]
  x=[float(y==c) for c in fs["categories"]]+[float(y is None)] if f["kind"]=="categorical" else [y,float(y is None)]
  for i,z in enumerate(x):vals[f"RAW:{n}:{i}"]=z
  if f["kind"]=="numeric":
   for k in ["0",".8"]:
    pool=fs["refs"][k].get(n,[])
    rank=(sum(z<y for z in pool)+.5*sum(z==y for z in pool)+.5)/(len(pool)+1) if row["quality"]=="clean" and y is not None and pool else None
    vals[f"C7:{n}:{k}"]=rank
  k=f["known_support"] if isinstance(f["known_support"],dict) else {}
  x=[float(f["status"]==s) for s in statuses]+[num(k,("n_used","n_observations","n_raw")),num(k,("vectors","n_vectors","n_embedded")),num(k,("m","m_embed")),num(k,("tau",)),float(f.get("support_qualification") in ("AVAILABLE_LOCAL_DESCRIPTIVE","AVAILABLE_POINT"))]
  for i,z in enumerate(x):vals[f"C8:{n}:{i}"]=z
 vals["C8:input_pass"]=float(v["quality_pass"])
 for mode,k in [("RED","probeRed"),("COMP","probeComp")]:
  aa=row["probeA"];bb=row[k];x=[aa[0],aa[1],aa[1]-aa[0],bb[0],bb[1],bb[1]-bb[0]]
  for i,z in enumerate(x):vals[f"PROBE:{mode}:{i}"]=z
 return vals
def transformed(rows,wi,f):
 arr=[]
 for r in rows:
  d=values_for(r,r["views"][wi],f["spec"]);chk(set(d)==set(f["keys"]) and len(d)==len(f["keys"]))
  arr.append([d[k] for k in f["keys"]])
 arr=np.array(arr,float);p=f["pp"];cent=np.array(p["center"]);scale=np.array(p["scale"]);active=np.array(p["active"])
 if rows is dev:
  for i,col in enumerate(arr.T):
   z=col[np.isfinite(col)]
   if not len(z):exp=(0.,1.,False)
   else:
    mx=max(1.,float(np.max(abs(z))));std=float(np.std(z));ac=std>max(64*np.spacing(mx),1e-10*mx);exp=(float(np.median(z)),std if ac else 1.,ac)
   chk(near(exp[:2],[cent[i],scale[i]],1e-13) and exp[2]==active[i])
 out=np.where(np.isfinite(arr),(arr-cent)/scale,0.);out[:,~active]=0
 return np.clip(out,-12,12)
preds=load("predictions.json");results=load("results.json");truth=np.array([x["targets"] for x in held]);Y=np.array([r["targets"] for r in dev]).reshape(len(dev),-1)
nmodels=0;npred=0
for wi,w in enumerate(W):
 f=fit["windows"][str(w)];X=transformed(dev,wi,f);R=transformed(held,wi,f)
 for phi,sel in [("0",0.),(".8",.8)]:
  for n in names:
   q=sorted([r["views"][wi]["qualified"]["fields"][n]["value"] for r in ref if r["phi"]==sel and r["views"][wi]["qualified"]["fields"][n]["kind"]=="numeric" and r["views"][wi]["qualified"]["fields"][n]["value"] is not None]);chk(q==f["spec"]["refs"][phi][n])
 for k,z in f["fits"].items():
  cols=z["idx"];weights=np.array(z["weights"]);coef=np.array(z["coef"]);ic=np.array(z["intercept"])
  xx=X[:,cols]*weights;rr=R[:,cols]*weights
  resid=xx@coef+ic-Y
  grad=xx.T@resid+P["ridge_lambda"]*coef
  delta=max(np.max(abs(grad)),np.max(abs(resid.sum(axis=0))));max_kkt=max(max_kkt,float(delta));chk(delta<1e-7)
  pred=np.clip(rr@coef+ic,1e-6,1-1e-6).reshape(len(held),len(H),6);saved=np.array(preds[str(w)][k]);err=float(np.max(abs(pred-saved)));max_pred=max(max_pred,err);chk(err<1e-12)
  nmodels+=1;npred+=pred.size
  score=(saved-truth)**2;er=(saved>=.5)!=truth;s=results["scores"][str(w)][k]
  chk(near(score.mean(axis=0),s["brier_by_horizon_axis"]));chk(np.array_equal(er.sum(axis=0),s["errors_by_horizon_axis"]));chk(near(score.mean(axis=(0,2)),s["brier_by_horizon"]))
# Independently check exact primary contrast gains and Holm/gate logic including coverage.
q={k:np.array(v) for k,v in preds["128"].items()};t=truth[:,1,:];loss={k:(v[:,1,:]-t)**2 for k,v in q.items()}
diffs=[]
for a,b,axis in [("SIMPLE","RAW29",None),("DROP6","RAW29",5),("RAW29","H8",None),("RED_PROBE","COMP_PROBE",None),("COMP_PROBE","COMP_PROBE29",None)]:
 d=loss[a]-loss[b];diffs.append(d.mean(axis=1) if axis is None else d[:,axis])
qual=np.array([r["views"][1]["quality_pass"] for r in held],bool);n=int(qual.sum());confidence=np.mean(abs(q["H8"][:,1,:]-.5),axis=1);sel=np.zeros(len(held),bool);sel[np.argsort(-confidence,kind="stable")[:n]]=True
a=loss["H8"].mean(axis=1);diffs.append((np.where(sel,a,0)-np.where(qual,a,0))*len(held)/max(n,1))
err=np.mean((q["H8"][:,1,:]>=.5)!=t,axis=1);chk(near(err[sel].mean(),results["gates"][5]["risk_confidence"]));chk(near(err[qual].mean(),results["gates"][5]["risk_metrology"]))
for i,d in enumerate(diffs):
 g=results["gates"][i];rng=np.random.default_rng(7710240+i);bs=np.mean(d[rng.integers(0,len(d),(4000,len(d)))],axis=1);obs=float(d.mean());perm=(rng.choice([-1,1],(19999,len(d)))*d).mean(axis=1)
 chk(near(obs,g["gain"]));chk(near(np.quantile(bs,[.025,.975]),g["ci95"]));chk(near((1+np.sum(perm>=obs))/20000,g["p"]))
order=sorted(range(6),key=lambda i:results["gates"][i]["p"]);prev=0
for rank,i in enumerate(order):
 g=results["gates"][i];prev=max(prev,min(1,(6-rank)*g["p"]));chk(near(prev,g["holm_p"]));chk(g["pass"]==bool(g["gain"]>=g["min_gain"] and g["ci95"][0]>0 and g["holm_p"]<=.05 and (i!=5 or (g["coverage"]>=.5 and g["risk_metrology"]<=g["risk_confidence"]))))
out=dict(checks=checks,models=nmodels,predictions=npred,max_recurrence_error=max_step,max_fit_kkt=max_kkt,max_prediction_error=max_pred,all_gates_recomputed=True,held_refit=False)
(HERE/"audit.json").write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
print(json.dumps(out))
