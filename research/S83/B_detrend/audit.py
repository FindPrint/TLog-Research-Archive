"""Independent arithmetic audit of S83-B; no access to run.py or inference routines."""
import gzip,json,math,pathlib,hashlib,statistics,collections
import numpy as np
P=pathlib.Path(__file__).parent; H=("micro","meso","macro");ENDS=(112,176,240)
V=("raw","ols_trend","ols_residual","robust_trend","robust_residual");W=32
count=0;maxerr=0.
def load(p):
 p=P/p
 with (gzip.open(p,"rt") if p.suffix==".gz" else open(p)) as f:return json.load(f)
def ck(ok,msg=""):
 global count;count+=1;assert ok,msg
def close(a,b,rtol=1e-10,atol=1e-10):
 global count,maxerr;count+=1
 if a is None or b is None:assert a is None and b is None,(a,b);return
 e=abs(float(a)-float(b));maxerr=max(maxerr,e);assert math.isclose(a,b,rel_tol=rtol,abs_tol=atol),(a,b)
def finite(v):return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)
def shaarr(x):return hashlib.sha256(np.ascontiguousarray(x,dtype="<f8").tobytes()).hexdigest()
def alternate(x):
 # independent ordinary formula and Python median of pair slopes, all t strictly prior.
 x=np.array(x,float);N=len(x);a=np.full(N,np.nan);b=a.copy()
 t0=np.arange(-W,0);i,j=np.triu_indices(W,1)
 s=sum(t0);ss=sum(t0*t0);den=W*ss-s*s
 for t in range(W,N):
   z=x[t-W:t]
   if not (np.isfinite(x[t]) and np.all(np.isfinite(z))):continue
   zx=math.fsum(float(u)*float(v) for u,v in zip(t0,z));zy=math.fsum(float(u) for u in z)
   slope=(W*zx-s*zy)/den
   a[t]=(zy-slope*s)/W
   slopes=(z[j]-z[i])/(j-i);slope2=statistics.median(slopes)
   b[t]=statistics.median(z-slope2*t0)
 return {"raw":x,"ols_trend":a,"ols_residual":x-a,"robust_trend":b,"robust_residual":x-b}
def simp(x):
 n=len(x);m=math.fsum(x)/n;v=x-m;var=math.fsum(v*v)/n;t=np.arange(n);q=n//2
 spec=abs(np.fft.rfft(v))**2;spec[0]=0.
 return {"mean":m,"std":math.sqrt(var),"range":max(x)-min(x),"end_delta":x[-1]-x[0],"return_abs":abs(x[-1]-x[0]),
 "slope":math.fsum((t-(n-1)/2)*v)/math.fsum((t-(n-1)/2)**2),
 "mean_abs_diff":math.fsum(abs(np.diff(x)))/(n-1),"lag1":math.fsum(v[:-1]*v[1:])/(n-1)/var if var else None,
 "lag4":math.fsum(v[:-4]*v[4:])/(n-4)/var if var else None,
 "low_power":math.fsum(spec[1:max(2,len(spec)//8)])/math.fsum(spec) if math.fsum(spec)>0 else None,
 "halves_mean_delta":math.fsum(x[q:])/len(x[q:])-math.fsum(x[:q])/q,
 "halves_var_delta":float(np.var(x[q:])-np.var(x[:q]))}
def null_max(vals,st):
 q=[abs((vals[k]-med)/scale) for k,(med,scale) in st.items() if finite(vals[k])]
 return max(q) if q else None
def rank(s,cal):
 return (1+sum(v>=s for v in cal if finite(v)))/(1+sum(finite(v) for v in cal)) if finite(s) else None
def feats(g,h,nf):
 o={}
 for v,row in g["views"][h].items():
  pre=v+"/";val={k:z["value"] for k,z in row["fields"].items()}
  for k,x in val.items():o[pre+"f/"+k]=x if k!="SpectralRegime" else float(x=="powerlaw_fbm") if isinstance(x,str) else None
  for k,x in row["simple"].items():o[pre+"s/"+k]=x
  st=nf[h][v];score=null_max(val,st["stats"])
  o[pre+"null_score"]=score;o[pre+"null_rank"]=rank(score,st["cal"])
  o[pre+"availability"]=sum(x is not None for x in val.values())/29
  o[pre+"continuity"]=row["valid_slots"]/row["n"]
 return o
def pred(model,f):
 arr=[]
 for st in model["stats"]:
  x=f.get(st["feature"]);ok=finite(x)
  if st["scale"] is not None:arr.append(min(20.,max(-20.,(x-st["median"])/st["scale"])) if ok else 0.)
  if st["mask"]:arr.append(float(not ok))
 z=math.fsum(a*b for a,b in zip(arr,model["beta"]))+model["intercept"]
 return 1/(1+math.exp(-min(700,max(-700,z))))
def wilson(k,n):
 if n==0:return None
 p=k/n;z=1.959963984540054
 return (p+z*z/(2*n)+z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)))/(1+z*z/n)
d=load("dev/dev_groups.json.gz");g=load("held/held_groups.json.gz");c=load("dev/cal_neg_groups.json.gz")
fit=load("dev/fit.json");po=load("held/predictions.json.gz");s=load("held/summary.json")
ck(len(d)==len(g)==108);ck(len(c)==48);ck(len(po)==108)
ck(len({shaarr(a["observed"]) for a in d+g+c})==264)
for a in d+g+c:
 for h,end in zip(H,ENDS):ck(a["truth"][h]==int(a["family"].startswith("PH") and a["onset"] is not None and a["onset"]<end))
 t=alternate(a["observed"])
 for h,end in zip(H,ENDS):
  if h not in a["views"]:continue
  for v,row in a["views"][h].items():
   ck(row["n"]==end-W==row["valid_slots"]);ck(row["exact_support"]==[W,end]);ck(len(row["fields"])==29)
   alt=simp(t[v][W:end])
   for k,z in row["simple"].items():close(z,alt[k])
   for k,f in row["fields"].items():
    ck(f["typed_contract"]["physical_dimension_certified"]==False)
    if f["value"] is None:ck(f["status"] in ("NON_ESTIMABLE","REFUSED_PREFLIGHT"))
 # exact physical vs instrumental support is independent known generator truth, not features
 if a["family"].startswith("INST"):ck(np.any(np.array(a["instrument"])!=0.))
 else:ck(not np.any(np.array(a["instrument"])!=0.))
 for tr,re in (("ols_trend","ols_residual"),("robust_trend","robust_residual")):ck(np.allclose(t[tr][W:]+t[re][W:],t["raw"][W:],rtol=2e-15,atol=2e-15))
 if a["onset"] is not None:
  st=max(W,a["onset"]+W);en=ENDS[-1]
  if en-st>=12:
   for v in V:close(a["post_settling_slope"][v],simp(t[v][st:en])["slope"])
  else:ck(a["post_settling_slope"] is None)
# Verify every held model prediction, and every saved CAL threshold arithmetic.
nf=fit["nullfit"]
for a,b in zip(g,po):
 ck(a["id"]==b["id"])
 for h in H:
  f=feats(a,h,nf)
  for k,m in fit["models"].items():
   if k.startswith(h+"/"):close(pred(m,f),b["predictions"][k])
cf=[feats(a,"meso",nf) for a in c]
for k,th in fit["thresholds"].items():
 p=sorted(pred(fit["models"][k],f) for f in cf)
 for x,y in zip(p,th["scores"]):close(x,y)
 r=math.ceil(.90*(len(p)+1));ck(th["rank"]==r);close(th["threshold"],p[r-1])
for k,z in s["models"].items():
 t=k.split("/")[1];p=[a["predictions"][k] for a in po];y=[a["truth"][t] for a in po]
 close(math.fsum((a-b)**2 for a,b in zip(p,y))/len(p),z["all"]["Brier"])
 if k in fit["thresholds"]:
   th=fit["thresholds"][k]["threshold"];alert=[x>th for x in p];tp=sum(a and b for a,b in zip(alert,y));fp=sum(a and not b for a,b in zip(alert,y))
   ck(tp==z["all"]["TP"] and fp==z["all"]["FP"]);close(z["all"]["wilson95_FPR_upper"],wilson(fp,len(y)-sum(y)))
nd=load("dev/null_dev.json.gz");nc=load("dev/null_cal.json.gz");nh=load("held/null_held.json.gz");nr=load("held/null_decisions.json.gz")
ck(len(nd)==24 and len(nc)==48 and len(nh)==64)
for h in H:
 for v in V:
  q=nf[h][v]
  for i,a in enumerate(nc):close(null_max(a["h"][h][v],q["stats"]),q["cal"][i])
for a,b in zip(nh,nr):
 score=max(null_max(a["h"][h][v],nf[h][v]["stats"]) for h in H for v in V)
 close(score,b["score"]);close(rank(score,nf["global_cal"]),b["p"])
k=sum(a["p"]<=.05 for a in nr);ck(k==s["gate7_null"]["false_alerts"]);close(wilson(k,len(nr)),s["gate7_null"]["wilson95_upper"])
q="meso/meso/";loss=lambda a,k:(a["truth"]["meso"]-a["predictions"][q+k])**2
patterns=[("raw/simple","raw/29"),("raw/29","robust_residual/29"),("robust_residual/29","robust_pair/29"),("raw/29","robust_pair/29"),("raw/29","ols_pair/29")]
for i,(a,b) in enumerate(patterns):
 vals=[loss(p,a)-loss(p,b) for p in po if i!=2 or (p["family"] in ("PH_level","PH_trend") and p["truth"]["meso"]==1)]
 G=s["gates"][i];ck(G["n"]==len(vals));close(G["gain"],math.fsum(vals)/len(vals))
 r=np.random.Generator(np.random.PCG64(np.random.SeedSequence([838200,i+1,0])));v=np.array(vals);N=len(v)
 j=r.integers(N,size=(5000,N));bs=v[j].sum(axis=1)/N
 for x,y in zip(np.quantile(bs,[.025,.975]),G["ci95"]):close(x,y)
 signs=r.choice(np.array([-1.,1.]),size=(9999,N));p=(1+np.count_nonzero(signs@v/N>=v.mean()))/10000
 close(p,G["p"])
order=sorted(range(5),key=lambda k:s["gates"][k]["p"]);r=0.
for j,k in enumerate(order):r=max(r,min(1.,s["gates"][k]["p"]*(5-j)));close(r,s["gates"][k]["holm_p"])
al=load("held/aliases.json.gz");ck(len(al)==24)
for a in al:
 ck(a["same_features"] and a["same_predictions"]);ck(shaarr(a["shared_observed"])==a["observed_sha256"])
 ck(a["physical_truth_right"]==dict.fromkeys(H,0));ck(all(a["physical_truth_left"][h]==int(a["onset"]<end) for h,end in zip(H,ENDS)))
st=load("dev/structural.json");ck(len(st)==6)
for a in st:ck(a["29_fields_refused"] and a["prefix_exact_all_5"] and a["affine_equivariance_all_5"] and a["invalid_derived_slots"]==33)
print(json.dumps({"status":"PASS","assertions":count,"max_abs_difference":maxerr,"predictions":len(po)*len(fit["models"]),"group_count":len(d)+len(g)},indent=2))
