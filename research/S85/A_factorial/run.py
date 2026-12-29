import os
os.environ["OMP_NUM_THREADS"]=os.environ["OPENBLAS_NUM_THREADS"]=os.environ["MKL_NUM_THREADS"]="1"
import numpy as np
import pathlib, json, hashlib, gzip, sys, importlib.util, itertools, concurrent.futures, collections, zipfile
from sklearn.linear_model import LogisticRegression
ROOT=pathlib.Path(__file__).resolve().parent
SHA="84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3"
MONO=ROOT.parent/"shared/TLog_V3_3_0_Universel_Candidate.py"
HS={"micro":64,"meso":128,"macro":192}
REPS={"dev":12,"cal":16,"held":16}
SEEDS={"dev":850101,"cal":850201,"held":850301}
M=None
def init():
 global M
 assert hashlib.sha256(MONO.read_bytes()).hexdigest()==SHA
 spec=importlib.util.spec_from_file_location("tlog85a",MONO);M=importlib.util.module_from_spec(spec);sys.modules[spec.name]=M;spec.loader.exec_module(M)
def save(name,o):
 b=json.dumps(o,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
 p=ROOT/name
 p.write_bytes(gzip.compress(b,mtime=0) if p.suffix==".gz" else b+b"\n")
def read(name):
 p=ROOT/name;b=p.read_bytes();return json.loads(gzip.decompress(b) if p.suffix==".gz" else b)
def clean(x):
 if isinstance(x,(float,np.floating)):return float(x) if np.isfinite(x) else None
 if isinstance(x,(int,np.integer)):return int(x)
 if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
 if isinstance(x,(list,tuple,np.ndarray)):return [clean(v) for v in x]
 return x
def make(split,rep,D,P,S):
 r=np.random.default_rng(np.random.SeedSequence([SEEDS[split],rep,D,P,S]))
 u=r.uniform(-1.5,1.5,224);e=r.normal(0,.14,224);x=np.zeros(224)
 family=rep%2+2*(split=="held")
 a=r.uniform(.42,.67);b=r.uniform(.33,.49)
 for t in range(223):
  q=x[t];v=u[t]
  state=[np.tanh(2*q),q/(1+q*q),np.sin(2*q),np.tanh(q)+.24*np.tanh(3*q)][family]
  pert=[np.tanh(2*v),v/(1+v*v),np.sin(v),np.arctan(2*v)][family]
  x[t+1]=a*(state if D else q)+b*(pert if P else v)+e[t]
 x=x[32:];u=u[32:]
 g=[lambda x:np.tanh(2*x),lambda x:x+.9*x**3,lambda x:np.arctan(3*x),lambda x:np.sinh(1.5*x)][family]
 y0=g(x) if S else x
 y=y0+r.normal(0,.035,len(x)); redundant=y0+r.normal(0,.035,len(x));z=x+r.normal(0,.035,len(x))
 return u,y,redundant,z
def simple(x,u):
 a=x[:-1];b=x[1:];v=u[:-1]
 X=np.column_stack([np.ones(len(a)),a,v]);beta=np.linalg.lstsq(X,b,rcond=None)[0];e=b-X@beta
 # independent direct superposition residual diagnostic, not a causal test
 Y=np.column_stack([X,a*a,a**3,v*v,v**3,a*v])
 eps=b-Y@np.linalg.lstsq(Y,b,rcond=None)[0]
 var=np.mean((b-b.mean())**2)+1e-12
 return {"range":np.ptp(x),"lag1":beta[1],"gain":beta[2],"residual":np.mean(e*e)/var,"nonlinear_gain":(np.mean(e*e)-np.mean(eps*eps))/var,"lag_resid":np.mean(e[1:]*e[:-1])/var,"std":np.std(x),"enddelta":x[-1]-x[0],"absdiff":np.mean(abs(np.diff(x)))}
def battery(x):
 b=M.s57_qualified_battery(x,backend="f3",order="ordered_time",dt=1.,clock_provenance="regular_declared_synthetic")
 assert len(b["fields"])==29
 return {k:{"value":v["value"],"status":v["status"],"class":v["class"],"kind":v["kind"],"typed":v["typed_contract"]["shared_source"]} for k,v in b["fields"].items()}
def core(u,channels):
 out={}
 for h,n in HS.items():
  out[h]={}
  for k,x in channels.items():
   out[h][k]={"simple":simple(x[:n],u[:n]),"fields":battery(x[:n])}
 return clean(out)
def task(spec):
 split,rep,D,P,S=spec
 u,y,r,z=make(*spec)
 return {"group":[rep,D,P,S],"views":core(u,{"y":y,"r":r,"z":z})}
def groups(split):
 specs=[(split,r,*f) for f in itertools.product([0,1],repeat=3) for r in range(REPS[split])]
 with concurrent.futures.ProcessPoolExecutor(max_workers=2,initializer=init) as pool:return list(pool.map(task,specs,chunksize=2))
def flatten(g,h,mode):
 out={};row=g["views"][h]
 for ch in ["y",("r" if mode=="red" else "z")]:
  k="first" if ch=="y" else "second"
  for j,v in row[ch]["simple"].items():out[k+"/s/"+j]=v
  for j,v in row[ch]["fields"].items():out[k+"/f/"+j]=v["value"]
  out[k+"/available"]=sum(v["value"] is not None for v in row[ch]["fields"].values())/29
 return out
def transform_fit(rows):
 defs=[]
 for k in sorted(rows[0]):
  vals=[r[k] for r in rows]
  if any(isinstance(v,str) for v in vals):
   for v in sorted(set(v for v in vals if isinstance(v,str))):defs.append([k,"cat",v])
  else:
   a=np.array([v for v in vals if isinstance(v,(float,int)) and np.isfinite(v)])
   if len(a)>=max(4,len(vals)*.6):
    med=float(np.median(a));scale=float((np.quantile(a,.75)-np.quantile(a,.25))/1.349)
    if scale>max(1e-8,64*np.spacing(abs(med)+1)):defs.append([k,"num",[med,scale]])
  if any(v is None for v in vals) and not all(v is None for v in vals):defs.append([k,"mask",None])
 return defs
def transform(rows,defs):
 return np.array([[float(v==arg) if kind=="cat" else float(v is None) if kind=="mask" else float(np.clip((v-arg[0])/arg[1],-10,10)) if isinstance(v,(int,float)) else 0. for k,kind,arg in defs for v in [r[k]]] for r in rows])
def sets(example,defs):
 fields=example["views"]["meso"]["y"]["fields"]
 h4=collections.defaultdict(list);typed=collections.defaultdict(list)
 for k,v in fields.items():h4[v["class"]].append(k);typed[v["typed"]].append(k)
 h8={"C1":["range","enddelta"],"C2":h4["C1"],"C3":h4["C2"],"C4":["lag1","SpectralBeta","SpectralR2","SpectralDimension","SpectralDimensionBruteInfo","SpectralRegime","Hurst","HurstRS_Raw"],"C5":h4["C3"]+["SampleEn","MultifractalDeltaAlpha","SingularityFmax"],"C6":["MaxLyapunov"],"C7":[],"C8":["available"]}
 base=[i for i,(k,_,_) in enumerate(defs) if "/s/" in k];full=list(range(len(defs)))
 out={"simple":base,"all29+C8":full}
 for grp,mapping in (("H4",h4),("H8",h8),("typed",typed),("individual",{k:[k] for k in fields})):
  for name,keys in mapping.items():
   ix=[i for i,(k,_,_) in enumerate(defs) if k.rsplit("/",1)[-1] in keys]
   out[f"{grp}/add/{name}"]=sorted(set(base+ix))
   out[f"{grp}/drop/{name}"]=[i for i in full if i not in ix or i in base]
 return out
def score(x,fit):
 return 1/(1+np.exp(-np.clip(x[:,fit["indices"]]@np.array(fit["coef"])+fit["bias"],-40,40)))
def fit_all(dev,cal):
 out={}
 yd=np.array([g["group"][1:] for g in dev]);yc=np.array([g["group"][1:] for g in cal])
 for mode,h in itertools.product(["red","comp"],HS):
  k=mode+"/"+h;rows=[flatten(g,h,mode) for g in dev];defs=transform_fit(rows);x=transform(rows,defs);xc=transform([flatten(g,h,mode) for g in cal],defs)
  fits={}
  for name,idx in sets(dev[0],defs).items():
   if not idx:continue
   for j in range(3):
    model=LogisticRegression(C=.2,max_iter=400,solver="liblinear",random_state=85).fit(x[:,idx],yd[:,j])
    f={"indices":idx,"coef":model.coef_[0].tolist(),"bias":float(model.intercept_[0])}
    p=score(xc,f)
    # finite calibration positive threshold: strict exceedance of rank ceil(.95*(N+1)), no extrapolation
    neg=np.sort(p[yc[:,j]==0]);rank=int(np.ceil(.95*(len(neg)+1)))
    f["threshold"]=float(neg[rank-1]) if rank<=len(neg) else 1.
    fits[name+"/"+str(j)]=f
  out[k]={"defs":defs,"fits":fits}
 return out
def held_eval(gs,model):
 y=np.array([g["group"][1:] for g in gs]);res={}
 for k,v in model.items():
  mode,source=k.split("/")
  for target in HS:
   x=transform([flatten(g,target,mode) for g in gs],v["defs"])
   for name,f in v["fits"].items():
    j=int(name.rsplit("/",1)[-1]);t=y[:,j];p=score(x,f);pred=p>=.5
    # calibration threshold transported without refitting; C7 null negatives condition on mixed factors
    positive=p>f["threshold"];negative=p<.2;covered=positive|negative
    res[k+"/"+target+"/"+name]={"brier":float(np.mean((p-t)**2)),"errors":int(np.sum(pred!=t)),"fpr":float(np.mean(positive[t==0])),"tpr":float(np.mean(positive[t==1])),"coverage":float(covered.mean()),"risk":float(np.mean(positive[covered]!=t[covered])) if covered.any() else None,"prediction":p.tolist()}
 return res
def alias():
 # Exact y identity: world A x linear plus nonlinear observation; world B state h(x), identity observation.
 init();r=np.random.default_rng(859001);n=192;u=r.uniform(-1,1,n);x=np.zeros(n)
 for t in range(n-1):x[t+1]=.6*x[t]+.4*u[t]+r.normal(0,.03)
 y=x+x**3;rn=y+r.normal(0,.02,n)
 a=core(u,{"y":y,"r":rn,"z":x});b=core(u,{"y":y.copy(),"r":rn.copy(),"z":y})
 assert all(a[h]["y"]==b[h]["y"] and a[h]["r"]==b[h]["r"] for h in HS)
 return {"redundant_equal_all_scales":True,"direct_state_rms_difference":float(np.sqrt(np.mean((x-y)**2))),"budget_per_world":2*n,"world_A":"linear latent, nonlinear sensor","world_B":"nonlinear latent coordinate map, identity sensor (response may be nonlinear)"}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def zip_files(name,names):
 p=ROOT/name
 with zipfile.ZipFile(p,"w",zipfile.ZIP_DEFLATED) as z:
  manifest={n:digest(ROOT/n) for n in names}
  for n in names:
   zi=zipfile.ZipInfo(n,(2026,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;z.writestr(zi,(ROOT/n).read_bytes())
  z.writestr("MANIFEST.json",json.dumps(manifest,sort_keys=True))
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None
  for n,h in manifest.items():assert hashlib.sha256(z.read(n)).hexdigest()==h
 print(name,p.stat().st_size,digest(p),flush=True)
if __name__=="__main__":
 if sys.argv[1]=="freeze":
  for s in ["dev","cal"]:
   print(s,flush=True);save(s+".json.gz",groups(s))
  save("fit.json.gz",fit_all(read("dev.json.gz"),read("cal.json.gz")))
  zip_files("S85_A_PREHELD.zip",["run.py","PROTOCOL.md","dev.json.gz","cal.json.gz","fit.json.gz"])
 elif sys.argv[1]=="held":
  with zipfile.ZipFile(ROOT/"S85_A_PREHELD.zip") as z:
   assert z.testzip() is None
   for n,h in json.loads(z.read("MANIFEST.json")).items():assert digest(ROOT/n)==h
  save("held.json.gz",groups("held"));save("results.json.gz",held_eval(read("held.json.gz"),read("fit.json.gz")));save("alias.json",alias())
 elif sys.argv[1]=="replay":
  assert read("results.json.gz")==held_eval(read("held.json.gz"),read("fit.json.gz"))
  assert read("alias.json")==alias()
  print("replay exact")
