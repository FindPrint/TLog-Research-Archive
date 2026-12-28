#!/usr/bin/env python3
"""S77-B: paired interventions, independent physical proxy endpoints and 29 fields."""
import os
for k in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):os.environ[k]="1"
import argparse,hashlib,itertools,json,math,pathlib,warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import monolith as tlog
HERE=pathlib.Path(__file__).resolve().parent
P=json.loads((HERE/"protocol.json").read_text())
NAMES=list(tlog.V25_BATTERY_NAMES);GROUPS=[list(v) for v in tlog.V25_BATTERY_CLASSES.values()]
W=P["windows"];H=P["horizons"];DT=P["dt"];CUT=P["cutoff"]
STATUSES=["AVAILABLE_POINT","AVAILABLE_ZERO","AVAILABLE_CATEGORY","NON_ESTIMABLE","REFUSED_PREFLIGHT"]
SIMPLE_NAMES=["mean","std","median","mad","range","q10","q90","diff_std","lag1","diff_abs","net_change","half_level_shift","positive_fraction","finite_fraction"]
def digest(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def clean(x):
 if isinstance(x,dict):return {str(k):clean(v) for k,v in x.items()}
 if isinstance(x,(list,tuple)):return [clean(v) for v in x]
 if isinstance(x,np.ndarray):return clean(x.tolist())
 if isinstance(x,np.generic):return clean(x.item())
 if isinstance(x,float) and not math.isfinite(x):return None
 return x
def save(name,obj):
 (HERE/name).write_text(json.dumps(clean(obj),sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(",",":"))+"\n")
def load(name):return json.loads((HERE/name).read_text())
def ar(rng,phi,n):
 x=np.empty(n);x[0]=rng.normal()
 for i in range(1,n):x[i]=phi*x[i-1]+math.sqrt(1-phi*phi)*rng.normal()
 return x
def physical_flow(s,u,spec):
 # Exact integration of dx/dt=a*x-b*x^3 over DT, split with discrete coupled forcing.
 x,y=s; a,b,rel,fb,nonlinear=spec
 c=math.exp(a*DT)
 xnew=x*c/math.sqrt(1+(b/a)*x*x*(c*c-1))
 force=math.tanh(y) if nonlinear else y
 return np.array([xnew+DT*.35*force+u[0],rel*y+DT*fb*math.sin(x)+u[1]])
def generate(split,gid):
 ns=P["namespaces"][split];rng=np.random.default_rng([ns,gid])
 if split=="REF":
  phi=0. if gid<16 else .8
  return dict(split=split,gid=gid,quality="clean",resolution=None,phi=phi,y=ar(rng,phi,CUT),targets=None)
 bits=np.array(list(itertools.product([0,1],repeat=6))[gid],int)
 quality=P["quality_profiles"][np.random.default_rng([ns,9009]).permutation(64)[gid]//16]
 # a!=0 by construction; cubic split map keeps isolated flow finite; coupling is explicit.
 spec=[.50 if bits[2] else -.50,.55 if bits[0] else .13,.93 if bits[3] else .62,1.35 if bits[5] else .25,bool(bits[1])]
 L=CUT+max(H)+1;t=np.arange(L)
 k=3 if bits[4] else 1;omega=np.array([.12,.071*math.sqrt(2),.19*math.sqrt(3)])[:k]
 phase=rng.uniform(0,2*np.pi,(2,k));tones=np.cos(t[:,None,None]*omega+phase).sum(axis=-1)/math.sqrt(k)
 drive=.065*tones+.018*rng.normal(size=(L,2))
 state=np.empty((L,2));state[0]=rng.normal(scale=.45,size=2)
 for i in range(1,L):state[i]=physical_flow(state[i-1],drive[i],spec)
 amp=float(rng.choice([.45,.90]));direction=int(rng.integers(0,4));unit=np.eye(2)[direction//2]*(1 if direction%2==0 else -1)
 # Pulse at t=256, control and both doses use identical external forcing.
 twin=np.empty((3,max(H)+1,2));twin[:,0]=state[CUT]
 twin[1,0]+=amp*unit;twin[2,0]+=2*amp*unit
 for j in range(1,max(H)+1):
  for d in range(3):twin[d,j]=physical_flow(twin[d,j-1],drive[CUT+j],spec)
 assert np.array_equal(twin[0],state[CUT:])
 obs=state[:CUT]@np.array([1.,.3])+rng.normal(0,.025,CUT)
 res=None
 if quality=="quantized":res=.2;obs=np.round(obs/res)*res
 elif quality=="gapped":
  j=int(rng.integers(210,245));obs[j:j+5]=np.nan
 elif quality=="noisy":obs=obs+rng.normal(0,.5,CUT)
 # Equal post-probe budgets: actual independent y sensor vs another independent A sensor.
 # Four physical readings per arm, one A and second sensor for each of two twin states.
 probeA=twin[:2,1]@np.array([1.,.3])+rng.normal(0,.04,2)
 eps=rng.normal(0,.04,2)
 probeRed=twin[:2,1]@np.array([1.,.3])+eps
 probeComp=twin[:2,1,1]+eps
 if quality=="quantized":
  probeA=np.round(probeA/.2)*.2;probeRed=np.round(probeRed/.2)*.2;probeComp=np.round(probeComp/.2)*.2
 elif quality=="noisy":
  # Independently sampled sensor errors, paired second sensor noise across designs.
  probeA+=rng.normal(0,.5,2);extra=rng.normal(0,.5,2);probeRed+=extra;probeComp+=extra
 targets=[];oracle=[]
 for h in H:
  one=twin[1,:h+1]-twin[0,:h+1];two=twin[2,:h+1]-twin[0,:h+1]
  norm=np.linalg.norm(one,axis=1);norm2=np.linalg.norm(two,axis=1)
  rms=float(np.sqrt(np.mean(norm[1:]**2)));rms2=float(np.sqrt(np.mean(norm2[1:]**2)))
  env=float(np.max(np.linalg.norm(twin[1,1:h+1],axis=1)))
  ratio=rms2/(2*rms) if rms>1e-12 else None
  cross=bool(np.any((twin[1,1:h+1,0]*twin[0,1:h+1,0]<0)&(np.abs(one[1:,0])>.2)))
  recovery=float(norm[-1]/amp);participation=np.max(np.abs(one[1:]),axis=0)/amp
  vals=[int(env>1.8),int(ratio is not None and ratio<.8),int(cross),int(recovery<.25),int(np.min(participation)>.25),int(recovery>1.3)]
  targets.append(vals);oracle.append(dict(h=h,max_radius=env,dose_ratio=ratio,threshold_crossing=cross,endpoint_gain=recovery,coord_peak_per_amp=participation,rms=rms,rms_double=rms2))
 return dict(split=split,gid=gid,bits=bits,quality=quality,resolution=res,y=obs,
    latent_spec=spec,intervention=dict(amp=amp,direction=direction,unit=unit,t=CUT),
    truth_state_pre=state[:CUT+1],forcing=drive,twin=twin,oracle=oracle,targets=targets,
    probeA=probeA,probeRed=probeRed,probeComp=probeComp,reading_budget="w+4 for probe arms, exact shared t257")
def simple(x):
 finite=x[np.isfinite(x)]
 if len(finite)<4:return [None]*13+[len(finite)/len(x)]
 a=np.isfinite(x[:-1])&np.isfinite(x[1:]);d=x[1:][a]-x[:-1][a]
 ac=float(np.corrcoef(x[:-1][a],x[1:][a])[0,1]) if a.sum()>2 else None
 med=float(np.median(finite));mad=float(np.median(abs(finite-med)))
 half=[]
 for q in np.array_split(x,2):
  z=q[np.isfinite(q)];half.append(float(np.mean(z)) if len(z) else None)
 return [float(np.mean(finite)),float(np.std(finite)),med,mad,float(np.ptp(finite)),float(np.quantile(finite,.1)),float(np.quantile(finite,.9)),float(np.std(d)) if len(d) else None,ac,float(np.mean(abs(d))) if len(d) else None,float(finite[-1]-finite[0]),half[1]-half[0] if None not in half else None,float(np.mean(finite>0)),len(finite)/len(x)]
def bank_one(pair):
 split,gid=pair;r=generate(split,gid);y=r.pop("y");views=[]
 for w in W:
  x=y[-w:]
  with warnings.catch_warnings(record=True) as caught:
   warnings.simplefilter("always")
   b=tlog.s57_qualified_battery(x,backend="native",resolution=r["resolution"],order="ordered_time",dt=DT,clock_provenance="synthetic fixed DT, physical split-map steps")
  assert set(b["fields"])==set(NAMES)
  views.append(dict(w=w,simple=simple(x),qualified=b,quality_pass=(b["status"]=="AVAILABLE_DESCRIPTIVE" and r["quality"]!="noisy"),warnings=sorted(set(str(v.message) for v in caught)),cutoff=CUT))
 r["observed"]=y;r["views"]=views;return clean(r)
def bank(split,workers):
 specs=[(split,i) for i in range(P["groups"][split])]
 with ProcessPoolExecutor(max_workers=workers) as ex:rows=list(ex.map(bank_one,specs,chunksize=1))
 save(split+".json",rows);return rows
def ref_rank(v,pool):
 if v is None or not pool:return None
 a=np.array(pool);return float((np.sum(a<v)+.5*np.sum(a==v)+.5)/(len(a)+1))
def support_cols(f):
 k=f["known_support"]
 if not isinstance(k,dict):k={}
 def num(keys):
  for key in keys:
   q=k.get(key)
   if isinstance(q,(int,float)) and np.isfinite(q):return q
  return None
 return [float(f["status"]==s) for s in STATUSES]+[num(("n_used","n_observations","n_raw")),num(("vectors","n_vectors","n_embedded")),num(("m","m_embed")),num(("tau",)),float(f.get("support_qualification") in ("AVAILABLE_LOCAL_DESCRIPTIVE","AVAILABLE_POINT"))]
def feature_row(row,view,spec):
 vals=list(view["simple"])+[row["intervention"]["amp"]]+[float(row["intervention"]["direction"]==i) for i in range(4)]
 keys=["S:"+n for n in SIMPLE_NAMES]+["S:amplitude"]+[f"S:direction{i}" for i in range(4)]
 simpleidx=list(range(len(vals)));blocks={}
 for n in NAMES:
  f=view["qualified"]["fields"][n];v=f["value"]
  cols=[float(v==c) for c in spec["categories"]]+[float(v is None)] if f["kind"]=="categorical" else [v,float(v is None)]
  blocks[n]=list(range(len(vals),len(vals)+len(cols)));vals+=cols;keys += [f"RAW:{n}:{i}" for i in range(len(cols))]
 ranks=[]
 for n in NAMES:
  f=view["qualified"]["fields"][n]
  if f["kind"]!="numeric":continue
  for phi in ["0",".8"]:
   pool=spec["refs"][phi].get(n,[])
   ranks.append(len(vals));vals.append(ref_rank(f["value"],pool) if row["quality"]=="clean" else None);keys.append(f"C7:{n}:{phi}")
 quality=[]
 for n in NAMES:
  cols=support_cols(view["qualified"]["fields"][n]);quality+=list(range(len(vals),len(vals)+len(cols)));vals+=cols;keys += [f"C8:{n}:{i}" for i in range(len(cols))]
 quality.append(len(vals));vals.append(float(view["quality_pass"]));keys.append("C8:input_pass")
 probes={}
 for mode,second in [("RED","probeRed"),("COMP","probeComp")]:
  aa=row["probeA"];bb=row[second];cols=[aa[0],aa[1],aa[1]-aa[0],bb[0],bb[1],bb[1]-bb[0]]
  probes[mode]=list(range(len(vals),len(vals)+len(cols)));vals+=cols;keys += [f"PROBE:{mode}:{i}" for i in range(len(cols))]
 return vals,keys,simpleidx,blocks,ranks,quality,probes
def preprocess_fit(X):
 X=np.array([[float(v) if v is not None else np.nan for v in r] for r in X]);center=[];scale=[];active=[]
 for col in X.T:
  z=col[np.isfinite(col)]
  if len(z)==0:center.append(0.);scale.append(1.);active.append(False);continue
  med=float(np.median(z));mx=max(1.,float(np.max(abs(z))));sd=float(np.std(z));floor=max(64*np.spacing(mx),1e-10*mx)
  center.append(med);scale.append(sd if sd>floor else 1.);active.append(bool(sd>floor))
 return dict(center=center,scale=scale,active=active)
def transform(X,pp):
 X=np.array([[float(v) if v is not None else np.nan for v in r] for r in X]);c=np.array(pp["center"]);s=np.array(pp["scale"]);a=np.array(pp["active"])
 out=np.where(np.isfinite(X),(X-c)/s,0.);out[:,~a]=0.;return np.clip(out,-12,12)
def fit_ridge(X,Y,idx,wts):
 x=X[:,idx]*np.array(wts);mean=x.mean(axis=0);ybar=Y.mean(axis=0);xc=x-mean
 dual=np.linalg.solve(xc@xc.T+P["ridge_lambda"]*np.eye(len(xc)),Y-ybar);coef=xc.T@dual
 return dict(idx=idx,weights=wts,coef=coef,intercept=ybar-mean@coef)
def predict(X,f):
 return np.clip((X[:,f["idx"]]*np.array(f["weights"]))@np.array(f["coef"])+np.array(f["intercept"]),1e-6,1-1e-6)
def mode_specs(s,blocks,ranks,quality,probe,rng):
 raw=sum([blocks[n] for n in NAMES],[]);modes={}
 def add(k,idx):modes[k]=(idx,[1.]*len(idx))
 for k,idx in [("SIMPLE",s),("RAW29",s+raw),("C7",s+raw+ranks),("C8",s+raw+quality),("H8",s+raw+ranks+quality),("RED_PROBE",s+probe["RED"]),("COMP_PROBE",s+probe["COMP"]),("COMP_PROBE29",s+probe["COMP"]+raw),("RED_PROBE29",s+probe["RED"]+raw)]:add(k,idx)
 for n in NAMES:add("FIELD_"+n,s+blocks[n])
 for i,g in enumerate(GROUPS):
  rr=sum([blocks[n] for n in g],[]);name=str([2,3,5,6][i])
  add("H7_CLASS_"+name,s+rr);add("DROP"+name,s+[j for j in raw if j not in rr])
 def weighted(groups):
  idx=s.copy();ws=[1.]*len(s)
  for g in groups:
   cols=sum([blocks[str(n)] for n in g],[]);idx+=cols;ws += [math.sqrt(len(raw)/(len(groups)*len(cols)))]*len(cols)
  return idx,ws
 modes["H7_GROUP"]=weighted(GROUPS);sizes=np.cumsum([len(g) for g in GROUPS])[:-1]
 for i in range(16):modes[f"PSEUDO_{i:02}"]=weighted(np.split(rng.permutation(NAMES),sizes))
 return modes
def fit(dev,refs):
 obj={"protocol_sha":digest(HERE/"protocol.json"),"script_sha":digest(HERE/"s77b.py"),"source_sha":digest(HERE/"monolith.py"),"windows":{}}
 for wi,w in enumerate(W):
  cats=sorted({r["views"][wi]["qualified"]["fields"]["SpectralRegime"]["value"] for r in dev if r["views"][wi]["qualified"]["fields"]["SpectralRegime"]["value"] is not None})
  pools={}
  for phi,sel in [("0",0.),(".8",.8)]:
   pools[phi]={n:sorted([r["views"][wi]["qualified"]["fields"][n]["value"] for r in refs if r["phi"]==sel and r["views"][wi]["qualified"]["fields"][n]["kind"]=="numeric" and r["views"][wi]["qualified"]["fields"][n]["value"] is not None]) for n in NAMES}
  fs=dict(categories=cats,refs=pools);rows=[]
  for r in dev:
   vals,keys,s,blocks,ranks,quality,probe=feature_row(r,r["views"][wi],fs);rows.append(vals)
  pp=preprocess_fit(rows);X=transform(rows,pp);Y=np.array([r["targets"] for r in dev]).reshape(len(dev),-1)
  modes=mode_specs(s,blocks,ranks,quality,probe,np.random.default_rng([7710219,w,91]))
  models={k:fit_ridge(X,Y,idx,ws) for k,(idx,ws) in modes.items()}
  obj["windows"][str(w)]=dict(spec=fs,keys=keys,pp=pp,fits=models)
 save("fit.json",obj);return obj
def eval_bank(rows,f):
 out={}
 for wi,w in enumerate(W):
  q=f["windows"][str(w)];x=[]
  for r in rows:
   vals,keys,*_=feature_row(r,r["views"][wi],q["spec"]);assert keys==q["keys"];x.append(vals)
  X=transform(x,q["pp"]);out[str(w)]={k:predict(X,z).reshape(len(rows),len(H),6) for k,z in q["fits"].items()}
 return out
def paired(d,seed):
 d=np.array(d);rng=np.random.default_rng(seed)
 boots=np.mean(d[rng.integers(0,len(d),(4000,len(d)))],axis=1);obs=float(np.mean(d));perm=np.mean(rng.choice([-1,1],(19999,len(d)))*d,axis=1)
 return dict(gain=obs,ci95=np.quantile(boots,[.025,.975]),p=(1+int(np.sum(perm>=obs)))/20000,n=len(d))
def score(rows,preds):
 truth=np.array([r["targets"] for r in rows]);summary={}
 for w in W:
  q=preds[str(w)];summary[str(w)]={}
  for k,z in q.items():
   e=(z-truth)**2;er=(z>=.5)!=truth;summary[str(w)][k]=dict(brier_by_horizon_axis=e.mean(axis=0),errors_by_horizon_axis=er.sum(axis=0),brier_by_horizon=e.mean(axis=(0,2)))
 q=preds["128"];t=truth[:,1,:];loss={k:(v[:,1,:]-t)**2 for k,v in q.items()}
 gates=[]
 for i,(a,b,minimum,axis) in enumerate([("SIMPLE","RAW29",.01,None),("DROP6","RAW29",.01,5),("RAW29","H8",.01,None),("RED_PROBE","COMP_PROBE",.01,None),("COMP_PROBE","COMP_PROBE29",.01,None)]):
  d=loss[a]-loss[b];d=d.mean(axis=1) if axis is None else d[:,axis]
  g=paired(d,7710240+i);g.update(left=a,right=b,min_gain=minimum,target="joint" if axis is None else "endpoint_expansion");gates.append(g)
 qual=np.array([r["views"][1]["quality_pass"] for r in rows],bool);n=int(qual.sum());confidence=np.mean(abs(q["H8"][:,1,:]-.5),axis=1)
 sel=np.zeros(len(rows),bool);sel[np.argsort(-confidence,kind="stable")[:n]]=True
 a=loss["H8"].mean(axis=1);diff=(np.where(sel,a,0)-np.where(qual,a,0))*len(rows)/max(n,1)
 err=np.mean((q["H8"][:,1,:]>=.5)!=t,axis=1);g=paired(diff,7710245);g.update(left="confidence_equal_coverage",right="metrology",min_gain=.01,coverage=n/len(rows),risk_confidence=float(err[sel].mean()) if n else None,risk_metrology=float(err[qual].mean()) if n else None);gates.append(g)
 order=sorted(range(6),key=lambda i:gates[i]["p"]);prev=0
 for rank,i in enumerate(order):
  prev=max(prev,min(1,(6-rank)*gates[i]["p"]));gates[i]["holm_p"]=prev
 for i,g in enumerate(gates):
  g["pass"]=bool(g["gain"]>=g["min_gain"] and g["ci95"][0]>0 and g["holm_p"]<=.05 and (i!=5 or (g["coverage"]>=.5 and g["risk_metrology"]<=g["risk_confidence"])))
 pseudos=[k for k in loss if k.startswith("PSEUDO_")]
 return dict(scores=summary,gates=gates,truth_counts=truth.sum(axis=0),primary_means={k:float(v.mean()) for k,v in loss.items()},primary_expansion={k:float(v[:,5].mean()) for k,v in loss.items()},pseudo_equal_or_better=sum(loss[k].mean()<=loss["H7_GROUP"].mean() for k in pseudos),n_pseudo=len(pseudos))
def atlas(rows):
 b=np.array([r["bits"] for r in rows]);out=[]
 for wi,w in enumerate(W):
  for inds in list(itertools.combinations(range(6),2))+list(itertools.combinations(range(6),3)):
   parity=np.prod(2*b[:,inds]-1,axis=1);item=dict(w=w,factors=inds,fields={})
   for name in NAMES:
    fields=[r["views"][wi]["qualified"]["fields"][name] for r in rows];ok=np.array([f["value"] is not None for f in fields])
    plus=parity==1;minus=~plus;value=None
    if fields[0]["kind"]=="numeric" and (ok&plus).any() and (ok&minus).any():
     a=np.array([float(f["value"]) if f["value"] is not None else np.nan for f in fields]);value=float(np.mean(a[ok&plus])-np.mean(a[ok&minus]))
    item["fields"][name]=dict(available_plus=int((ok&plus).sum()),available_minus=int((ok&minus).sum()),availability_contrast=float(ok[plus].mean()-ok[minus].mean()),available_numeric_contrast=value)
   out.append(item)
 return out
def verify_source():assert digest(HERE/"monolith.py")==P["source_sha256"]
def main():
 p=argparse.ArgumentParser();p.add_argument("phase",choices=["dev","held","replay","refit"]);p.add_argument("--workers",type=int,default=3);p.add_argument("--token");a=p.parse_args();verify_source()
 if a.phase=="dev":
  assert not (HERE/"HELD.json").exists();fit(bank("DEV",a.workers),bank("REF",a.workers))
 if a.phase=="held":
  assert a.token==digest(HERE/"fit.json");f=load("fit.json");assert f["protocol_sha"]==digest(HERE/"protocol.json") and f["script_sha"]==digest(HERE/"s77b.py")
  rows=bank("HELD",a.workers);pred=eval_bank(rows,f);save("predictions.json",pred);save("results.json",score(rows,pred));save("factorial_interactions.json",atlas(rows))
 if a.phase=="replay":
  assert a.token==digest(HERE/"fit.json")
  specs=[(s,i) for s in ["DEV","HELD"] for i in [0,7,23,59]]
  with ProcessPoolExecutor(max_workers=a.workers) as ex:re=list(ex.map(bank_one,specs))
  banks={s:load(s+".json") for s in ["DEV","HELD"]};eq=[q==banks[s][i] for q,(s,i) in zip(re,specs)];assert all(eq)
  rows=banks["HELD"];p=eval_bank(rows,load("fit.json"));assert clean(p)==load("predictions.json");assert clean(score(rows,p))==load("results.json");assert clean(atlas(rows))==load("factorial_interactions.json")
  save("replay.json",dict(groups=len(eq),batteries=3*len(eq),exact=True,predictions_exact=True,results_exact=True,atlas_exact=True))
 if a.phase=="refit":
  before=(HERE/"fit.json").read_bytes();fit(load("DEV.json"),load("REF.json"));assert (HERE/"fit.json").read_bytes()==before
  save("dev_refit.json",dict(fit_sha=digest(HERE/"fit.json"),exact=True,held_used=False))
if __name__=="__main__":main()
