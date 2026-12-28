#!/usr/bin/env python3
"""Independent serialized-oracle, feature-order, KKT, held-prediction and gate audit.
No import of generator or monolith, no retraining.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("OMP_NUM_THREADS","1")
import json,hashlib,math,pathlib
import numpy as np
R=pathlib.Path(__file__).resolve().parent
Q=json.loads((R/"protocol.json").read_text())
def load(f):return json.loads((R/f).read_text())
def sha(f):return hashlib.sha256((R/f).read_bytes()).hexdigest()
def read_manifest(f):
 for row in (R/f).read_text().splitlines():
  h,n=row.split(maxsplit=1);assert sha(n)==h,(n,h,sha(n))
read_manifest("PRE_DEV.sha256");read_manifest("FIT_FROZEN.sha256")
D=load("DEV.json");F=load("REF.json");HOLD=load("HELD.json");FIT=load("fit.json");PRED=load("predictions.json");RES=load("results.json")
W=Q["windows"];H=Q["horizons"];V=Q["views"]
CHECK=0;MAX_ORACLE=0.;MAX_SENSOR=0.;MAX_KKT=0.;MAX_PRED=0.;N_MODELS=0;N_PRED=0
def chk(a):global CHECK;assert a;CHECK+=1
def near(a,b,rtol=1e-10,atol=1e-10):
 global CHECK
 np.testing.assert_allclose(a,b,rtol=rtol,atol=atol);CHECK+=1
def pair(g,which,T):
 f=g["family"];p=g["params"];s=np.array(g[which],float);e=np.array(g["delta"],float);t=np.arange(T+1)
 if f=="generalized_baker":
  den=p["denominator"];u0=int(round(s[0]*den));u1=(u0+int(round(e[0]*den)))%den
  v0=float(s[1]);v1=float(np.clip(s[1]+e[1],0,1))
  x=np.empty((T+1,2));y=x.copy()
  for k in t:
   x[k]=[(u0*pow(p["q"],int(k),den)%den)/den,v0]
   y[k]=[(u1*pow(p["q"],int(k),den)%den)/den,v1]
   v0=p["b"]*v0+((u0*pow(p["q"],int(k),den)%den)*p["q"]//den)*(1-p["b"])/(p["q"]-1)
   v1=p["b"]*v1+((u1*pow(p["q"],int(k),den)%den)*p["q"]//den)*(1-p["b"])/(p["q"]-1)
 elif f=="bistable_flow":
  v=np.exp(-2*p["a"]*p["step"]*t)
  def z(a):return np.array([a[0]/np.sqrt(a[0]**2+(1-a[0]**2)*v),a[1]*np.exp(np.log(p["ry"])*t)]).T
  x=z(s);y=z(s+e)
 elif f=="stable_nonnormal":
  def z(a):return (p["r"]**t)[:,None]*np.array([a[0]+t*p["g"]/p["r"]*a[1],np.full(len(t),a[1])]).T
  x=z(s);y=z(s+e)
 else:
  def z(a):
   c=(complex(*a))*np.exp((math.log(p["r"])+1j*p["theta"])*t)
   return np.c_[c.real,c.imag]
  x=z(s);y=z(s+e)
 d=y-x;cen=0.
 if f=="generalized_baker":d[:,0]-=np.round(d[:,0]);cen=.5
 dist=np.linalg.norm(d,axis=1);rad=np.maximum(np.linalg.norm(x-cen,axis=1),np.linalg.norm(y-cen,axis=1))
 return x,y,dist,rad
def obs(f,x,s):
 if f=="generalized_baker":return np.sin(2*np.pi*x[:,0])/(2*np.pi)*s[0]+(x[:,1]-.5)*s[1]
 return x@s
for split,bank in [("DEV",D),("HELD",HOLD),("REF",F)]:
 for i,g in enumerate(bank):
  chk(g["split"]==split and g["gid"]==i and g["family"]==Q["families"][i%len(Q["families"])])
  x,z,d,rad=pair(g,"prior_x0",max(W)-1);a,b,dd,rr=pair(g,"held_probe_x0",max(H))
  near(d,g["prior_distance"]);near(rad,g["prior_radius"]);near(dd,g["future_distance"]);near(rr,g["future_radius"])
  MAX_ORACLE=max(MAX_ORACLE,float(np.max(abs(dd-np.array(g["future_distance"])))))
  target=[[int(np.max(rr[:h+1])>1.25),int(dd[h]<=dd[0]*.5),int(dd[h]>=dd[0]*2)] for h in H]
  chk(target==g["targets"])
  # Analytic Jacobian tangent directional response independently.
  f=g["family"];par=g["params"];de=b[0]-a[0]
  if f=="generalized_baker":de[0]-=np.round(de[0])
  e0=np.linalg.norm(de);logs=[]
  for h in H:
   if f=="generalized_baker":rates=np.array([h*math.log(par["q"]),h*math.log(par["b"])])
   elif f=="bistable_flow":
    fct=math.exp(-2*par["a"]*par["step"]*h);den=a[0,0]**2+(1-a[0,0]**2)*fct
    rates=np.array([math.log(fct)-1.5*math.log(den),h*math.log(par["ry"])])
   elif f=="stable_nonnormal":
    vec=par["r"]**h*np.array([de[0]+h*par["g"]/par["r"]*de[1],de[1]])
    logs.append(math.log(np.linalg.norm(vec)/e0));continue
   else:logs.append(h*math.log(par["r"]));continue
   logterm=np.array([math.log(abs(v)) if v else -np.inf for v in de])+rates
   logs.append(float(np.logaddexp.reduce(2*logterm)/2-math.log(e0)))
  near(logs,g["future_tangent_log"])
  s=np.array(g["sensor"]);xa=obs(f,x,s);zb=obs(f,z if split!="REF" else x,s)
  v=g["views"];aa=np.array(v["duplicate"]["a"]);du=np.array(v["duplicate"]["b"]);co=np.array(v["controlled"]["b"]);mi=np.array(v["mismatch"]["b"])
  chk(v["duplicate"]["a"]==v["controlled"]["a"]==v["mismatch"]["a"])
  near(co-du,zb-xa);near(mi-co,(v["mismatch"]["gain_actual"]-1)*zb+v["mismatch"]["offset_actual"])
  MAX_SENSOR=max(MAX_SENSOR,float(np.max(abs(co-du-(zb-xa)))))
  for view in V:
   vv=v[view];ch=vv["declared_challenge"]
   chk(ch==(abs(vv["gain_actual"]-1)+abs(vv["offset_actual"]) if view=="mismatch" and vv["challenge_visible"] else 0.))
   for w in W:
    cell=vv["windows"][str(w)];dv=d[:w];rv=rad[:w]
    near(cell["direct"],[dv[0],dv[-1],max(dv),np.mean(dv<=.5*dv[0]),np.mean(dv>=2*dv[0]),np.mean(rv>1.25)])
    xx=np.array(vv["a"][:w]);delta=np.array(vv["b"][:w])-xx;half=w//2
    def lag(x):
     return np.corrcoef(x[:-1],x[1:])[0,1] if min(np.std(x[:-1]),np.std(x[1:]))>=1e-14 else 0.
    rms=lambda k:np.sqrt(np.mean(k*k));direction=np.array(g["delta"])/np.linalg.norm(g["delta"])
    sstats=[np.mean(xx),np.std(xx),np.ptp(xx),lag(xx),np.mean(delta),np.std(delta),np.ptp(delta),np.mean(abs(delta)),rms(delta),rms(delta[:half]),rms(delta[half:]),abs(delta[-1]),abs(delta[-1])-abs(delta[0]),lag(delta),ch,g["noise_sd"],*direction,np.linalg.norm(g["delta"]),*s]
    near(sstats,cell["simple"])
    chk(len(cell["qualified"]["fields"])==29)
# Independently consume frozen ordered keys. No feature-generation import.
def row(g,v,w,keys,spec):
 c=g["views"][v]["windows"][str(w)];fields=c["qualified"]["fields"];nbase=21
 base=["control_mean","control_std","control_range","control_lag1","response_mean","response_std","response_range","response_abs_mean","response_rms","response_first_rms","response_last_rms","response_end_abs","response_delta_abs","response_lag1","declared_challenge","noise_sd","direction_cos","direction_sin","amplitude","sensor_cos","sensor_sin"]
 direct=["true_prior_distance0","true_prior_end","true_prior_peak","true_prior_return_fraction","true_prior_expand_fraction","true_prior_escape_fraction"]
 ans=[]
 for k in keys:
  if k in base:ans.append(c["simple"][base.index(k)]);continue
  if k in direct:ans.append(c["direct"][direct.index(k)]);continue
  n,part,*detail=k.split(":");f=fields[n];a=f["value"]
  if part=="raw":val=a if isinstance(a,(int,float)) else None
  elif part=="missing":val=float(a is None)
  elif part=="category":val=float(a==":".join(detail))
  elif part=="unknown":val=float(a is not None and a not in spec["categories"][n])
  elif part=="null_rank" or part=="rank_missing":
   rr=np.array(spec["null_ranks"][n],float);valid=len(rr)>0 and isinstance(a,(int,float)) and np.isfinite(a)
   val= float((np.sum(rr<a)+.5*np.sum(rr==a)+.5)/(len(rr)+1)) if valid and part=="null_rank" else None if part=="null_rank" else float(not valid)
  elif part=="status":val=float(f["status"]==detail[0])
  elif part=="numeric_support_count":val=float(sum(isinstance(o,(int,float)) and np.isfinite(o) for o in (f["known_support"] or {}).values()))
  elif part=="not_physical":val=float(f.get("physical_qualification")=="NOT_ESTABLISHED")
  else:raise RuntimeError(k)
  ans.append(val)
 return [float("nan") if a is None else float(a) for a in ans]
Y=np.array([np.array(g["targets"]).ravel() for g in D])
YH=np.array([g["targets"] for g in HOLD])
for v in V:
 for w in W:
  fit=FIT[v][str(w)];spec=fit["spec"]
  for n in spec["categories"]:
   vals=[g["views"][v]["windows"][str(w)]["qualified"]["fields"][n]["value"] for g in D]
   chk(spec["categories"][n]==sorted({x for x in vals if isinstance(x,str)}))
   vals=[g["views"][v]["windows"][str(w)]["qualified"]["fields"][n]["value"] for g in F]
   chk(spec["null_ranks"][n]==sorted(float(x) for x in vals if isinstance(x,(int,float)) and np.isfinite(x)))
  for mode,m in fit["models"].items():
   xd=np.array([row(g,v,w,m["keys"],spec) for g in D]);xh=np.array([row(g,v,w,m["keys"],spec) for g in HOLD])
   med=np.array([np.median(a[np.isfinite(a)]) if np.isfinite(a).any() else 0. for a in xd.T]);filled=np.where(np.isfinite(xd),xd,med);sd=np.std(filled,axis=0);active=sd>1e-10*np.maximum(1.,np.max(abs(filled),axis=0));scale=np.where(active,sd,1.)
   near(med,m["median"]);near(scale,m["scale"]);chk(active.tolist()==m["active"])
   wt=np.array(m["weights"]);coef=np.array(m["coef"]);bias=np.array(m["bias"])
   def norm(x):return np.clip((np.where(np.isfinite(x),x,med)-med)/scale,-12,12)[:,active]*wt[active]
   Z=norm(xd);Rr=Z@coef+bias-Y;kkt=Z.T@Rr+8*coef
   MAX_KKT=max(MAX_KKT,float(np.max(abs(kkt),initial=0)),float(np.max(abs(Rr.sum(0)))))
   chk(np.max(abs(kkt),initial=0)<1e-7 and np.max(abs(Rr.sum(0)))<1e-7)
   a=np.clip(norm(xh)@coef+bias,0,1).reshape(len(HOLD),len(H),3);expected=np.array(PRED[v][str(w)][mode])
   near(a,expected);MAX_PRED=max(MAX_PRED,float(np.max(abs(a-expected))));N_MODELS+=1;N_PRED+=a.size
   near(np.mean((a-YH)**2,axis=0),RES["scores"][v][str(w)][mode]["Brier"])
# Independent recomputation of all five gate differences and p/CI.
k=H.index(64);w="96";L=lambda v,m:(np.array(PRED[v][w][m])-YH)**2
deltas=[(L("duplicate","SIMPLE")[:,k]-L("controlled","SIMPLE")[:,k]).mean(1),
 (L("controlled","SIMPLE")[:,k]-L("controlled","RAW29")[:,k]).mean(1),
 L("controlled","DROPC6")[:,k,2]-L("controlled","RAW29")[:,k,2],
 L("controlled","C6")[:,k,2]-L("controlled","C6_RANK")[:,k,2]]
pa=np.stack([np.array(PRED[v][w]["H8"])[:,k] for v in ("controlled","mismatch")],axis=1)
cm=np.array(RES["selective_masks"]["confidence"]);qm=np.array(RES["selective_masks"]["metrology"])
def top(s):
 ix=np.argsort(-s.ravel(),kind="stable")[:len(HOLD)];mask=np.zeros(s.size,bool);mask[ix]=True;return mask.reshape(s.shape)
chk(np.array_equal(cm,top(np.mean(abs(pa-.5),2))))
qua=np.array([[-g["views"][v]["declared_challenge"] for v in ("controlled","mismatch")] for g in HOLD]);chk(np.array_equal(qm,top(qua)))
ls=np.mean((pa-YH[:,None,k])**2,axis=2);deltas.append(np.sum(ls*(cm.astype(int)-qm.astype(int)),axis=1))
pg=[]
for i,d in enumerate(deltas):
 r=np.random.default_rng([7710199,i]);n=len(d);obs=float(d.mean());boot=np.mean(d[r.integers(0,n,size=(4000,n))],1)
 perm=np.mean(d*np.where(r.integers(0,2,size=(19999,n))==0,-1,1),1)
 p=float((1+np.sum(perm>=obs))/(1+len(perm)));ci=np.quantile(boot,[.025,.975])
 near(obs,RES["gates"][i]["gain"]);near(ci,RES["gates"][i]["ci95"]);near(p,RES["gates"][i]["p"]);pg.append(p)
order=sorted(range(5),key=lambda i:pg[i]);prev=0.
for rank,i in enumerate(order):
 prev=max(prev,min(1.,pg[i]*(5-rank)));near(prev,RES["gates"][i]["holm_p"])
 g=RES["gates"][i];cond=(g["gain"]>=g["min_gain"] and g["ci95"][0]>0 and prev<=.05 and (i!=4 or g["risk_metrology"]<=g["risk_confidence"]))
 chk(cond==g["pass"])
err=(pa>=.5)!=YH[:,None,k]
near(np.mean(err[cm]),RES["gates"][4]["risk_confidence"]);near(np.mean(err[qm]),RES["gates"][4]["risk_metrology"])
out=dict(passed=True,assertions=CHECK,modes=N_MODELS,predictions_checked=N_PRED,max_oracle_delta=MAX_ORACLE,max_sensor_delta=MAX_SENSOR,max_normal_equation_residual=MAX_KKT,max_prediction_delta=MAX_PRED,held_refit=False,fit_sha=sha("fit.json"),gate_count=5,source_imported=False,scope="Independent serialized feature key and oracle recalculation; no use of generator, no HELD fit. Physical-probe comparator privileged, selection uses same held batch.")
(R/"audit.json").write_text(json.dumps(out,sort_keys=True,indent=2)+"\n");print(json.dumps(out))
