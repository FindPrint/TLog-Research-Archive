import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import numpy as np,json,pathlib,sys,hashlib,warnings,itertools,concurrent.futures,importlib.util,pickle
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from scipy.stats import binomtest
P=pathlib.Path(__file__).resolve().parent
src=P/'TLog_V3_2_5_Universel_Candidate.py';assert hashlib.sha256(src.read_bytes()).hexdigest()=='e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc'
sp=importlib.util.spec_from_file_location('tlog',src);t=importlib.util.module_from_spec(sp);sys.modules[sp.name]=t;sp.loader.exec_module(t)
FIELD=list(t.V25_BATTERY_NAMES);NUM=[k for k in FIELD if k!='SpectralRegime'];C={k:list(v) for k,v in t.V25_BATTERY_CLASSES.items()}
G={'G_curve':['Higuchi','Katz','Petrosian','Sevcik','BoxCounting'],'G_entropy':['PermutationEntropy','LZ76_Witness','SampleEn'],'G_DFA_RS':['DFA_Dim','Hurst','HurstRS_Raw'],'G_local_radius':['TwoNN','LevinaBickel'],'G_mass':['CorrelationD2','InformationD1'],'G_graph':['VisibilityGraph','GraphDimension'],'G_fisher':['FisherInfo'],'G_PCA':['PCAIntrinsic95','LocalPCA','MFA_Dim'],'G_spectral':['SpectralBeta','SpectralR2','SpectralDimension','SpectralDimensionBruteInfo','SpectralRegime'],'G_growth':['MaxLyapunov'],'G_multifractal':['MultifractalDeltaAlpha','SingularityFmax']}
assert sorted(sum(G.values(),[]))==sorted(FIELD)
PAST=[64,128,256];FUT=[64,128,256];DT=.1;RC=-2/(3*np.sqrt(3))
def clean(x):
 if isinstance(x,np.ndarray):return clean(x.tolist())
 if isinstance(x,np.generic):return clean(x.item())
 if isinstance(x,float) and not np.isfinite(x):return None
 if isinstance(x,dict):return {str(k):clean(v) for k,v in x.items()}
 if isinstance(x,(tuple,list)):return [clean(v) for v in x]
 return x
def dump(p,x):
 p=pathlib.Path(p);tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(clean(x),sort_keys=True,allow_nan=False,separators=(',',':')));tmp.replace(p)
def eq_fold(r,branch='upper'):
 roots=np.roots([1,0,-1,-r]);a=sorted(z.real for z in roots if abs(z.imag)<1e-7 and 1-3*z.real**2 < -1e-10)
 if not a:return np.nan
 return a[-1] if branch=='upper' else a[0]
def phys_fold(r):
 x=eq_fold(r,'upper' if r>RC else 'lower');lam=1-3*x*x
 if abs(r-RC)<1e-12 or lam>=0:return [np.nan]*5
 e=1e-5
 f=lambda xx:r+xx-xx**3
 lp=(f(x+e)-f(x-e))/(2*e)
 # response from finite control perturb on same stable branch; avoid crossing fold
 if abs(r-RC)>e:
  br='upper' if r>RC else 'lower';chi=(eq_fold(r+e,br)-eq_fold(r-e,br))/(2*e)
 else:chi=np.nan
 return [-1/lam,-1/lp,-1/lam,chi,np.nan]
def phys_hopf(mu,w):
 if abs(mu)<1e-12:return [np.nan]*5
 if mu<0:
  J=np.array([[mu,-w],[w,mu]]);e=1e-5
  f=lambda z:J@z-np.dot(z,z)*z
  Jp=np.column_stack([(f(e*u)-f(-e*u))/(2*e) for u in np.eye(2)])
  lp=np.trace(Jp)/2;dc=np.linalg.norm(np.linalg.solve(Jp,[1.,0.]))
  return [-1/mu,-1/lp,-1/mu,-1/lp,dc]
 # radial perturbation only, neutral phase excluded from DC
 amp=np.sqrt(mu);e=1e-5;f=lambda r:mu*r-r**3;lp=(f(amp+e)-f(amp-e))/(2*e)
 return [1/(2*mu),-1/lp,1/(2*mu),-1/lp,np.nan]
def sim(split,j,i,rng):
 time=np.arange(512);held=split=='HELD';ev=([280,312,344,360,392,440] if not held else [280,296,312,328,344,360,392,440])[i];noise=(.018 if not held else .025);state=np.zeros((512,2));ctrl=np.zeros(512);phy=np.empty((512,5));actual=None
 if j in (0,3):
  if j==0:ctrl=np.clip(RC+(.00068 if not held else .00082)*(ev-time),-.52,.1)
  else:ctrl=RC+.28-.23*np.minimum(time/400,1)
  state[0,0]=eq_fold(ctrl[0]);eps=rng.normal(size=511)
  for q in range(511):
   x=state[q,0];state[q+1,0]=x+DT*(ctrl[q]+x-x**3)+noise*np.sqrt(DT)*eps[q]
  phy=np.array([phys_fold(r) for r in ctrl]);actuals=np.flatnonzero((time>=ev)&(state[:,0]<0)) if j==0 else []
  actual=int(actuals[0]) if len(actuals) else None
 elif j==1:
  ctrl=np.clip((.0016 if not held else .0019)*(time-ev),-.7,.27);w=rng.uniform(.8,1.1) if not held else rng.uniform(1.2,1.6);state[0]=rng.normal(0,.01,2);eps=rng.normal(size=(511,2))
  for q in range(511):
   a,b=state[q];rad=a*a+b*b;mu=ctrl[q];den=np.sqrt(1+rad*(np.expm1(2*mu*DT)/mu if mu!=0 else 2*DT));scale=np.exp(mu*DT)/den;co,si=np.cos(w*DT),np.sin(w*DT);state[q+1]=scale*np.array([co*a-si*b,si*a+co*b])+noise*np.sqrt(DT)*eps[q]
  phy=np.array([phys_hopf(mu,w) for mu in ctrl]);actuals=np.flatnonzero((time>=ev)&(np.linalg.norm(state,axis=1)>.2));actual=int(actuals[0]) if len(actuals) else None
 else:
  tau=rng.uniform(3.,5.) if not held else rng.uniform(4.,6.);a=np.exp(-DT/tau);sigma=.09 if not held else .11
  if j==2:ctrl[ev:]=rng.uniform(.7,1.0);actual=ev
  state[0,0]=sigma*rng.normal()
  for q in range(511):state[q+1,0]=ctrl[q]+a*(state[q,0]-ctrl[q])+sigma*np.sqrt(1-a*a)*rng.normal()
  # exact OU response probe independent of observed process
  e=1e-5;probe=np.log((a*e-(-a*e))/(2*e))/DT
  phy=np.tile([tau,-1/probe,tau,-1/probe,np.nan],(512,1))
 obs=state[:,0]+rng.normal(0,.012 if not held else .02,512)
 if j==4:
  # acquisition drift only, causal lowpass gain varies before pseudo-event
  gain=1+.006*time;obs=obs*gain;zz=obs.copy()
  for q in range(1,512):
   a=.15+.8*min(q/ev,1);zz[q]=a*zz[q-1]+(1-a)*obs[q]
  obs=zz+.002*time
 else:obs=obs*rng.uniform(.85,1.15)+rng.normal(0,.03)
 lab={str(h):int(j in (0,1,2) and ev<256+h) for h in FUT};lab['slow']=int(phy[255,0]/phy[0,0]>=1.25)
 assert np.isfinite(state).all() and np.isfinite(obs).all() and np.isfinite(phy[:256,:4]).all()
 return dict(state=state,obs=obs,control=ctrl,physical=phy,lab=lab,event=ev,actual_state_crossing=actual,physical_event=j in (0,1,2),slow_ratio=phy[255,0]/phy[0,0])
def ac(z,lag):a=z[:-lag]-np.mean(z[:-lag]);b=z[lag:]-np.mean(z[lag:]);d=np.linalg.norm(a)*np.linalg.norm(b);return float(a@b/d) if d>0 else 0.
def simple(z):return [z.mean(),z.std(),np.min(z),np.max(z),*np.quantile(z,[.1,.5,.9]),*[ac(z,i) for i in [1,4,16]],np.mean(np.diff(z)**2),np.polyfit(np.arange(len(z))*DT,z,1)[0]]
def direct(s,n):
 i=slice(256-n,256);p=s['physical'][i];c=s['control'][i];a=np.linalg.norm(s['state'][i],axis=1)
 # finite-range confinement measurements, no claim asymptotic
 c1=[a.mean(),a.max(),a.std(),a[-1],a[0]]
 # response estimates on prefix only, plus availability
 c4=[p[0,1],p[-1,1],p[-1,1]/p[0,1],p[0,3],p[-1,3],p[-1,3]/p[0,3],p[-1,4]]
 ctrl=[c[0],c[-1],c.mean(),np.polyfit(np.arange(n)*DT,c,1)[0]]
 return {'C1':c1,'C4':c4,'control':ctrl}
def battery(z):
 with warnings.catch_warnings(record=True) as ww:
  warnings.simplefilter('always');b=t.s57_qualified_battery(z,order='ordered_time',dt=DT,clock_provenance='synthetic time dt=.1')
 f=b['fields'];raw={k:v['value'] for k,v in f.items()};qual={}
 for k,v in f.items():
  a=v['value'];known=v['known_support'];ok=a is not None and v['kind']=='numeric' and np.isfinite(float(a))
  if k=='InformationD1':ok=ok and v.get('support_qualification')=='GRID_ENTROPY_VARIATION_PRESENT_NOT_PHYSICAL_VALIDATION'
  if k=='CorrelationD2':ok=ok and isinstance(known,dict) and known.get('plateau_status')=='AVAILABLE_NATIVE_PLATEAU' and not known.get('warning_observed')
  qual[k]=float(a) if ok else None
 return dict(raw=raw,qual=qual,st={k:v.get('support_qualification',v['status']) for k,v in f.items()},warn=[(w.category.__name__,str(w.message)) for w in ww],status=b['status'],simple=simple(z))
def group(a):
 split,j,i=a;rng=np.random.default_rng((741000 if split=='DEV' else 748000)+100*j+i);s=sim(split,j,i,rng);e=s['event'];b={};d={}
 for n in PAST:b[str(n)]=battery(s['obs'][256-n:256]);d[str(n)]=direct(s,n)
 for name,sl in [('before',slice(e-64,e)),('around',slice(e-32,e+32)),('after',slice(e+1,e+65))]:b[name]=battery(s['obs'][sl])
 return dict(split=split,j=j,i=i,**s,batteries=b,direct=d)
def args(s):return [(s,j,i) for j in range(6) for i in range(6 if s=='DEV' else 8)]
def run(s):
 d=P/s;d.mkdir(exist_ok=True);todo=[a for a in args(s) if not (d/f'{a[1]}_{a[2]:02}.json').exists()]
 with concurrent.futures.ProcessPoolExecutor(max_workers=2) as pool:
  for a,r in zip(todo,pool.map(group,todo)):dump(d/f'{a[1]}_{a[2]:02}.json',r);print(a,flush=True)
def read(s):return [json.loads(p.read_text()) for p in sorted((P/s).glob('*.json'))]
def normfit(x):
 with warnings.catch_warnings():warnings.simplefilter('ignore');m=np.nanmedian(x,axis=0);m=np.where(np.isfinite(m),m,0);mad=np.nanmedian(abs(x-m),axis=0);sd=np.nanstd(x,axis=0)
 tol=1e-10*np.maximum(1,abs(m));s=np.where(mad>tol,mad,sd);g=np.isfinite(s)&(s>tol)
 return m,np.where(g,s,1),g
def norm(x,f):
 m,s,g=f;v=np.isfinite(x)&g;z=np.where(v,np.clip((np.where(v,x,m)-m)/s,-10,10),0);return z,v
def transform(rows,n,fit=None):
 key=str(n);raw=np.array([[r['batteries'][key]['qual'][k] if r['batteries'][key]['qual'][k] is not None else np.nan for k in NUM] for r in rows]);simple=np.array([r['batteries'][key]['simple'] for r in rows])
 phy=np.array([[np.nan if v is None else v for v in r['direct'][key]['C1']+r['direct'][key]['C4']+r['direct'][key]['control']] for r in rows])
 cat=[str(r['batteries'][key]['raw']['SpectralRegime']) for r in rows]
 if fit is None:fit=(normfit(simple),normfit(raw),normfit(phy),sorted(set(cat)))
 s,_=norm(simple,fit[0]);z,m=norm(raw,fit[1]);q,v=norm(phy,fit[2]);cc=np.array([[c==a for a in fit[3]] for c in cat],float)
 R=np.column_stack([z,m,cc]);Q=np.column_stack([q,v]);idx={k:[i,i+len(NUM)] for i,k in enumerate(NUM)};idx['SpectralRegime']=list(range(2*len(NUM),R.shape[1]))
 return s,R,Q,idx,fit
def variants(s,R,Q,idx):
 def add(names):return np.column_stack([s,R[:,sum([idx[k] for k in names],[])]])
 def phys(ids):return Q[:,ids+[16+i for i in ids]]
 # C1 direct amplitude 0:5; C4 direct response5:12; physical control12:16
 c1=phys(list(range(5)));c4=phys(list(range(5,12)))
 out={'simple':s,'raw29':add(FIELD),'direct':np.column_stack([s,Q]),'direct29':np.column_stack([s,Q,R]),'H7_C1':np.column_stack([s,c1]),'H7_C4':np.column_stack([s,c4]),'H7_C3':add(C['C2']),'H7_C3C4':np.column_stack([add(C['C2']),c4])}
 for k,names in {**C,**G}.items():
  out[f'add_{k}']=add(names);out[f'remove_{k}']=add([q for q in FIELD if q not in names])
 for k in FIELD:out[f'add_{k}']=add([k]);out[f'remove_{k}']=add([q for q in FIELD if q!=k])
 # exact H5 same membership / features; C7/H5 C5 transversal masks already present
 assert np.array_equal(out['H7_C3'],out['add_C2'])
 return out
def et_allowed(name):return name in ('simple','raw29','direct','direct29','H7_C1','H7_C4','H7_C3','H7_C3C4') or any(name in ('add_'+k,'remove_'+k) for k in {**C,**G})
def fit():
 rows=read('DEV');assert len(rows)==36;models={};fs={};th={};counts={}
 for n in PAST:
  s,R,Q,idx,f=transform(rows,n);fs[n]=f;vs=variants(s,R,Q,idx);labs=[str(h) for h in FUT]+(['slow'] if n==128 else [])
  for lab in labs:
   y=np.array([r['lab'][lab] for r in rows]);counts[f'{n}/{lab}']=np.bincount(y,minlength=2)
   for name,v in vs.items():
    for seed in ([-1,0,1,2] if et_allowed(name) else [-1]):
     key=n,lab,name,seed
     if len(set(y))<2:models[key]=None;continue
     m=LogisticRegression(C=1,max_iter=2000) if seed<0 else ExtraTreesClassifier(n_estimators=32,max_depth=4,min_samples_leaf=3,random_state=74901+seed,n_jobs=1)
     m.fit(v,y);models[key]=m;th[key]=float(np.quantile(abs(m.predict_proba(v)[:,1]-.5),.2))
 (P/'DEV_MODELS.pkl').write_bytes(pickle.dumps(dict(fit=fs,models=models,thresholds=th),protocol=4))
 dump(P/'DEV_FIT.json',dict(models=len(models),fitted=sum(m is not None for m in models.values()),counts=counts,variants=list(vs),field_contracts={k:{**t.typed_field_contract(k),'class':next(c for c,v in C.items() if k in v),'typed_family':next(c for c,v in G.items() if k in v)} for k in FIELD},H5='H4 exact aliases; qualification transversal',H7={'C1':'direct amplitude finite','C2':C['C1'],'C3':C['C2'],'C4':'direct response','C5':C['C3'],'C6':C['C4'],'C7':'transversal masks'}))
def score():
 rows=read('HELD');assert len(rows)==48;obj=pickle.loads((P/'DEV_MODELS.pkl').read_bytes());scores=[];pred={};gates=[];strata=[];rng=np.random.default_rng(749900)
 for n in PAST:
  s,R,Q,idx,_=transform(rows,n,obj['fit'][n]);vs=variants(s,R,Q,idx)
  for (nn,lab,name,seed),m in obj['models'].items():
   if nn!=n:continue
   y=np.array([r['lab'][lab] for r in rows]);key=f'{n}/{lab}/{name}/{seed}'
   if m is None:pred[key]=[None]*len(y);scores.append(dict(n=n,lab=lab,name=name,seed=seed,status='NO_DEV_CLASSES'));continue
   p=m.predict_proba(vs[name])[:,1];pred[key]=p;err=(p>=.5)!=y;sel=abs(p-.5)>=obj['thresholds'][(nn,lab,name,seed)]
   scores.append(dict(n=n,lab=lab,name=name,seed=seed,status='AVAILABLE',positive=int(y.sum()),total=len(y),brier=np.mean((p-y)**2),errors=int(err.sum()),nll=-np.mean(y*np.log(np.clip(p,1e-12,1))+(1-y)*np.log(np.clip(1-p,1e-12,1))),coverage=sel.mean(),risk=err[sel].mean() if sel.any() else None))
   if name in ('simple','raw29','direct','direct29','H7_C3','H7_C4','H7_C3C4'):
    for j in range(6):
     keep=np.array([r['j']==j for r in rows]);strata.append(dict(n=n,lab=lab,name=name,seed=seed,family=j,n_group=int(keep.sum()),positives=int(y[keep].sum()),alerts=int((p[keep]>=.5).sum()),errors=int(err[keep].sum()),brier=np.mean((p[keep]-y[keep])**2)))
 for lab,left,right in [('transition','simple','raw29'),('transition','direct','direct29'),('transition','H7_C4','H7_C3C4'),('slow','H7_C3','H7_C3C4')]:
  for model,seeds in [('L2',[-1]),('ET',[0,1,2])]:
   ds=[]
   ori=list(itertools.product(PAST,FUT)) if lab=='transition' else [(128,'slow')]
   for n,h in ori:
    k=str(h);y=np.array([r['lab'][k] for r in rows]);a=[pred[f'{n}/{k}/{left}/{si}'] for si in seeds];b=[pred[f'{n}/{k}/{right}/{si}'] for si in seeds]
    if any(v[0] is None for v in a+b):continue
    ds.append(np.mean([(aa-y)**2-(bb-y)**2 for aa,bb in zip(a,b)],axis=0))
   if len(ds)!=len(ori):gates.append(dict(lab=lab,left=left,right=right,model=model,status='UNAVAILABLE',p=1.));continue
   grp=np.mean(ds,axis=0);ci=np.quantile(grp[rng.integers(len(grp),size=(5000,len(grp)))].mean(1),[.025,.975]);nz=grp!=0;p=binomtest(int((grp>0).sum()),int(nz.sum()),.5,alternative='greater').pvalue if nz.any() else 1.
   gates.append(dict(lab=lab,left=left,right=right,model=model,gain=grp.mean(),ci=ci,p=p,status='AVAILABLE'))
 running=0
 for i,g in enumerate(sorted(gates,key=lambda g:g['p'])):
  running=max(running,min(1,g['p']*(len(gates)-i)));g['holm']=running;g['pass']=bool(g.get('gain',0)>=.01 and g.get('ci',[-1])[0]>0 and running<=.05)
 dump(P/'scores.json',scores);dump(P/'predictions.json',pred);dump(P/'gates.json',gates);dump(P/'strata.json',strata)
def exact():
 rng=np.random.default_rng(749701);rows=[]
 for split,j in itertools.product(['DEV','HELD'],range(6)):
  r=sim(split,j,0,rng);a=r['physical'];valid=np.isfinite(a[:,0])&np.isfinite(a[:,1]);err=np.max(abs(a[valid,0]-a[valid,1])/a[valid,0])
  assert err<1e-4 and abs(r['event']-280)==0
  if j in (0,1,3):assert r['lab']['slow']==1
  else:assert r['lab']['slow']==0
  assert r['lab']['64']==int(j in (0,1,2))
  rows.append(dict(split=split,j=j,relative_tau_probe_error=err,slow_ratio=r['slow_ratio'],lab=r['lab']))
 dump(P/'exact.json',rows)
if __name__=='__main__':
 c=sys.argv[1]
 if c in ('DEV','HELD'):run(c)
 elif c=='exact':exact()
 elif c=='fit':fit()
 elif c=='score':score()
 elif c=='replay':
  for a in [('DEV',0,0),('DEV',4,2),('HELD',1,1),('HELD',5,7)]:
   p=P/f'replay_{a[0]}_{a[1]}_{a[2]}.json';dump(p,group(a));assert p.read_bytes()==(P/a[0]/f'{a[1]}_{a[2]:02}.json').read_bytes()
  print('4/4 exact')
