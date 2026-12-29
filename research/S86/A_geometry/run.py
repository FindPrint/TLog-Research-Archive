import os
os.environ["OMP_NUM_THREADS"]=os.environ["OPENBLAS_NUM_THREADS"]=os.environ["MKL_NUM_THREADS"]="1"
import sys, pathlib, hashlib, importlib.util, json, gzip, itertools, concurrent.futures, zipfile, math, collections
import numpy as np
from sklearn.linear_model import Ridge
ROOT=pathlib.Path(__file__).resolve().parent
MONO=ROOT.parent.parent/"s85/shared/TLog_V3_3_0_Universel_Candidate.py"
SHA="84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3"
DS=[1,2,3,3.5,3.75,4,4.25,4.5,5,6,7,8,9,10]
HS={"micro":64,"meso":192,"macro":512}
REPS=8
SEED={"dev":8601001,"held":8602001}
M=None
def init():
 global M
 assert hashlib.sha256(MONO.read_bytes()).hexdigest()==SHA
 s=importlib.util.spec_from_file_location("tlog86a",MONO);M=importlib.util.module_from_spec(s);sys.modules[s.name]=M;s.loader.exec_module(M)
def clean(x):
 if isinstance(x,(float,np.floating)):return float(x) if np.isfinite(x) else None
 if isinstance(x,(int,np.integer)):return int(x)
 if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
 if isinstance(x,(tuple,list,np.ndarray)):return [clean(v) for v in x]
 return x
def gd(name):
 p=ROOT/name;return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,o):
 b=json.dumps(clean(o),sort_keys=True,separators=(",",":"),allow_nan=False).encode();p=ROOT/name;p.write_bytes(gzip.compress(b,mtime=0) if p.suffix==".gz" else b+b"\n")
def read(name):
 p=ROOT/name;return json.loads(gzip.decompress(p.read_bytes()) if p.suffix==".gz" else p.read_bytes())
def clouds(split,j,rep):
 d=DS[j];r=np.random.default_rng(np.random.SeedSequence([SEED[split],j,rep]));m=int(d);frac=d-m;f=rep%2+(2 if split=="held" else 0);n=512
 if f==0:x=r.uniform(-1,1,(n,m))
 elif f==1:x=2*r.beta(2,2,(n,m))-1
 elif f==2:
  z=r.normal(size=(n,m));x=z/np.maximum(np.linalg.norm(z,axis=1,keepdims=True),1e-100)*r.uniform(size=(n,1))**(1/m)
 else:x=2*r.beta(.65,1.8,(n,m))-1
 if frac:
  a=2**(-1/frac);digits=r.integers(0,2,(n,32));c=(1-a)*(digits@a**np.arange(32));x=np.column_stack([x,2*c-1])
 p=x.shape[1];out={}
 for label,ambient in [("low",p+2),("high",max(14,p+5))]:
  extra=np.zeros((n,ambient-p))
  if f==3:
   extra[:,0]=.6*np.sin(2*x[:,0]);extra[:,1]=.5*np.sum(x*x,axis=1)
  z=np.column_stack([x,extra]);q=np.linalg.qr(r.normal(size=(ambient,ambient)))[0]
  out[label]=z@q
 return out
def safe(f,*args,**kw):
 try:
  x=f(*args,**kw)
  return float(x) if x is not None and np.isfinite(x) else None
 except (ValueError,ArithmeticError,np.linalg.LinAlgError): return None
def characterize(c):
 n,p=c.shape
 # Native direct Euclidean geometry, not temporal embedding.
 tn=M.two_nn_points_detail(c);lb=M.levina_bickel_cloud_detail(c)
 f=M.s80_f3_cloud_detail(c,order="unordered",seed=8608)
 z=c-c.mean(0);eig=np.linalg.svd(z,compute_uv=False)**2;s=eig.sum();ratio=s*s/np.sum(eig*eig)
 d2=M.s62_f3_d2_detail(c,theiler=0)
 # D1 legacy cap has order sensitivity, supply documented canonical cloud.
 cc=c[np.lexsort(c[:,::-1].T)]
 if n>420:cc=cc[np.random.default_rng(8608).choice(n,420,replace=False)]
 ge={"native_TwoNN":tn.get("value"),"native_LB":lb.get("value"),"F3_TwoNN":f["TwoNN"]["value"],"F3_LB":f["LevinaBickel"]["value"],"F3_D1_slope":safe(M.f3_information_dimension_d1,cc,theiler=0),"F3_D2_slope":d2["value"]}
 # PCA, rank, covariance participation: comparators not dimension truth.
 si={"ambient":p,"rank":int(np.linalg.matrix_rank(z)),"participation":ratio,"pca95":int(np.searchsorted(np.cumsum(eig)/s,.95)+1),"n_retained_F3":f["n_retained"]}
 proj=M.s57_qualified_battery(c[:,0],backend="f3",order="unordered",tau_override=1)
 fields={k:{"value":v["value"],"status":v["status"],"typed":v["typed_contract"]["shared_source"],"class":v["class"],"quantity":v["quantity_type"]} for k,v in proj["fields"].items()}
 assert len(fields)==29
 # reverse exact same physical cloud, no order. Qualified S80 canonical sample must not change.
 rev=M.s80_f3_cloud_detail(c[::-1],order="unordered",seed=8608)
 inv={"same_selected_hash":f["selected_multiset_sha256"]==rev["selected_multiset_sha256"],"same_TwoNN":f["TwoNN"]["value"]==rev["TwoNN"]["value"],"same_LB":f["LevinaBickel"]["value"]==rev["LevinaBickel"]["value"]}
 return clean({"geom":ge,"status":{"native_TwoNN":tn.get("status"),"native_LB":lb.get("status"),"F3_TwoNN":f["TwoNN"]["status"],"F3_LB":f["LevinaBickel"]["status"],"F3_D2_slope":d2.get("status")}, "simple":si,"projection":fields,"invariance":inv})
def task(sp):
 split,j,rep=sp;cs=clouds(*sp);views={}
 for am,c in cs.items():
  for h,n in HS.items():views[am+"/"+h]=characterize(c[:n])
 return {"id":[j,rep],"D":DS[j],"family":rep%2+(2 if split=="held" else 0),"views":views}
def groups(split):
 sp=[(split,j,r) for j in range(len(DS)) for r in range(REPS)]
 with concurrent.futures.ProcessPoolExecutor(max_workers=2,initializer=init) as pool:return list(pool.map(task,sp,chunksize=1))
def rows(gs,v):
 out=[]
 for g in gs:
  w=g["views"][v];d={"s/"+k:x for k,x in w["simple"].items()};d.update({"g/"+k:x for k,x in w["geom"].items()});d.update({"p/"+k:x["value"] for k,x in w["projection"].items()});d["q/avail_g"]=sum(x is not None for x in w["geom"].values());d["q/avail_p"]=sum(x["value"] is not None for x in w["projection"].values());out.append(d)
 return out
def defs_fit(rr):
 defs=[]
 for k in sorted(rr[0]):
  vals=[x[k] for x in rr]
  if any(isinstance(x,str) for x in vals):
   for cat in sorted(set(x for x in vals if isinstance(x,str))):defs.append([k,"cat",cat])
  else:
   a=np.array([x for x in vals if isinstance(x,(int,float))])
   if len(a)>=.6*len(vals):
    med=float(np.median(a));sd=float((np.quantile(a,.75)-np.quantile(a,.25))/1.349)
    if sd>max(1e-8,64*np.spacing(abs(med)+1)):defs.append([k,"num",[med,sd]])
  if any(x is None for x in vals) and not all(x is None for x in vals):defs.append([k,"mask",None])
 return defs
def apply(rr,defs):
 return np.asarray([[float(v==a) if t=="cat" else float(v is None) if t=="mask" else float(np.clip((v-a[0])/a[1],-10,10)) if isinstance(v,(int,float)) else 0. for k,t,a in defs for v in [row[k]]] for row in rr])
def fits(gs):
 ans={};y=np.array([g["D"] for g in gs])
 for key in gs[0]["views"]:
  rr=rows(gs,key);defs=defs_fit(rr);X=apply(rr,defs);base=[i for i,(k,_,_) in enumerate(defs) if k.startswith("s/")];ge=[i for i,(k,_,_) in enumerate(defs) if k.startswith(("g/","q/avail_g"))];full=list(range(len(defs)));project=[i for i,(k,_,_) in enumerate(defs) if k.startswith(("p/","q/avail_p"))]
  ss={"simple":base,"simple+geometry":base+ge,"simple+projection29":base+project,"all":full}
  pr=gs[0]["views"][key]["projection"]
  h4=collections.defaultdict(list);typed=collections.defaultdict(list)
  for p,q in pr.items():h4[q["class"]].append(p);typed[q["typed"]].append(p)
  h8={"C1":[],"C2":h4["C1"],"C3":h4["C2"],"C4":["SpectralBeta","SpectralR2","SpectralDimension","SpectralDimensionBruteInfo","SpectralRegime","Hurst","HurstRS_Raw"],"C5":h4["C3"]+["SampleEn","MultifractalDeltaAlpha","SingularityFmax"],"C6":["MaxLyapunov"],"C7":[],"C8":[]}
  for fam,mp in [("H4",h4),("H8",h8),("typed",typed),("individual",{k:[k] for k in pr})]:
   for k,ls in mp.items():
    ii=[i for i,(a,_,_) in enumerate(defs) if a.startswith("p/") and a[2:] in ls]
    ss[f"{fam}/add/{k}"]=sorted(set(base+ii));ss[f"{fam}/drop/{k}"]=[i for i in full if i not in ii]
  models={}
  for k,ii in ss.items():
   if not ii:continue
   fit=Ridge(alpha=10.).fit(X[:,ii],y)
   models[k]={"indices":ii,"coef":fit.coef_.tolist(),"intercept":float(fit.intercept_)}
  calibrators={}
  for name in gs[0]["views"][key]["geom"]:
   vals=np.array([g["views"][key]["geom"][name] if g["views"][key]["geom"][name] is not None else np.nan for g in gs]);valid=np.isfinite(vals)
   if valid.sum()>=.6*len(y) and np.std(vals[valid])>1e-8:
    b,a=np.polyfit(vals[valid],y[valid],1);calibrators[name]=[float(a),float(b)]
  ans[key]={"defs":defs,"models":models,"calibrators":calibrators}
 return ans
def evaluate(gs,fs):
 y=np.asarray([g["D"] for g in gs]);res={}
 for key,f in fs.items():
  X=apply(rows(gs,key),f["defs"]);out={}
  for name,model in f["models"].items():
   p=X[:,model["indices"]]@np.array(model["coef"])+model["intercept"];out[name]=p.tolist()
  for name in gs[0]["views"][key]["geom"]:
   vals=[g["views"][key]["geom"][name] for g in gs];out["raw/"+name]=vals
   if name in f["calibrators"]:
    a,b=f["calibrators"][name];out["cal/"+name]=[None if v is None else a+b*v for v in vals]
  res[key]=out
 return res
def archive(name,files):
 p=ROOT/name;mf={k:gd(k) for k in files}
 with zipfile.ZipFile(p,"w",zipfile.ZIP_DEFLATED) as z:
  for k in files:
   i=zipfile.ZipInfo(k,(2026,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,(ROOT/k).read_bytes())
  z.writestr("MANIFEST.json",json.dumps(mf,sort_keys=True))
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None
  for k,v in mf.items():assert hashlib.sha256(z.read(k)).hexdigest()==v
 print(name,p.stat().st_size,gd(name),flush=True)
if __name__=="__main__":
 if sys.argv[1]=="freeze":
  save("dev.json.gz",groups("dev"));save("fit.json.gz",fits(read("dev.json.gz")));archive("S86_A_PREHELD.zip",["run.py","PROTOCOL.md","dev.json.gz","fit.json.gz"])
 elif sys.argv[1]=="held":
  with zipfile.ZipFile(ROOT/"S86_A_PREHELD.zip") as z:
   assert z.testzip() is None
   for k,v in json.loads(z.read("MANIFEST.json")).items():assert gd(k)==v
  save("held.json.gz",groups("held"));save("pred.json.gz",evaluate(read("held.json.gz"),read("fit.json.gz")))
 elif sys.argv[1]=="replay":
  assert read("pred.json.gz")==evaluate(read("held.json.gz"),read("fit.json.gz"));print("exact replay")
