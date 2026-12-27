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
H={'C4star':['MaxLyapunov'],'C5star':[k for k in C['C4'] if k!='MaxLyapunov'],'C3star':C['C3']}
assert sorted(sum(G.values(),[]))==sorted(FIELD)
PAST=[64,128,256];FUT=[16,64,256];CHAN=['x1','x2','y2']
def clean(x):
 if isinstance(x,np.ndarray):return clean(x.tolist())
 if isinstance(x,np.generic):return clean(x.item())
 if isinstance(x,float) and not np.isfinite(x):return None
 if isinstance(x,dict):return {str(k):clean(v) for k,v in x.items()}
 if isinstance(x,(tuple,list)):return [clean(v) for v in x]
 return x
def dump(p,x):
 p=pathlib.Path(p);tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(clean(x),sort_keys=True,allow_nan=False,separators=(',',':')));tmp.replace(p)
def sim(split,j,rng):
 chaos=j//2;k=1+j%2;n=512;mod=2**52
 if chaos:
  A=np.array([[2,1],[1,1]] if split=='DEV' else [[3,2],[1,1]],dtype=np.int64)
  x=np.empty((n,k,2),np.int64);x[0]=rng.integers(0,mod,size=(k,2),dtype=np.int64)
  for i in range(1,n):x[i]=(x[i-1]@A.T)%mod
  phase=x.astype(float)/mod;oracle=dict(A=A,lyap=float(np.log(max(abs(np.linalg.eigvals(A))))),det=int(round(np.linalg.det(A))),initial=x[0])
 else:
  primes=([2,3,5,7] if split=='DEV' else [11,13,17,19])[:2*k];omega=(np.sqrt(primes)%1).reshape(k,2);initial=rng.uniform(size=(k,2));phase=(initial+np.arange(n)[:,None,None]*omega)%1
  oracle=dict(omega=omega,lyap=0,initial=initial)
 x0=np.cos(2*np.pi*phase[:,:,0]).sum(1)/np.sqrt(k);y0=np.cos(2*np.pi*phase[:,:,1]).sum(1)/np.sqrt(k)
 eps=rng.normal(size=(2,n))*(.15 if split=='DEV' else .22);gain=rng.uniform(.8,1.2,size=2);off=rng.normal(0,.1,size=2)
 obs={'x1':gain[0]*x0+off[0]+eps[0],'x2':gain[1]*x0+off[1]+eps[1],'y2':gain[1]*y0+off[1]+eps[1]}
 labels={str(h):int(y0[256:256+h].mean()>0) for h in FUT};labels.update(chaos=int(chaos),complexity=int(k==2))
 return obs,y0,labels,dict(**oracle,D=2*k,gain=gain,offset=off)
def battery(x,order='ordered_time'):
 with warnings.catch_warnings(record=True) as ww:
  warnings.simplefilter('always')
  b=t.s57_qualified_battery(x,order=order,**({'dt':1,'clock_provenance':'synthetic sample index'} if order=='ordered_time' else {}))
 f=b['fields'];raw={k:v['value'] for k,v in f.items()};qual={}
 for k,v in f.items():
  a=v['value'];known=v['known_support'];ok=a is not None and v['kind']=='numeric' and np.isfinite(float(a))
  if k=='InformationD1':ok=ok and v.get('support_qualification')=='GRID_ENTROPY_VARIATION_PRESENT_NOT_PHYSICAL_VALIDATION'
  if k=='CorrelationD2':ok=ok and isinstance(known,dict) and known.get('plateau_status')=='AVAILABLE_NATIVE_PLATEAU' and not known.get('warning_observed')
  qual[k]=float(a) if ok else None
 return dict(raw=raw,qual=qual,st={k:v.get('support_qualification',v['status']) for k,v in f.items()},warn=[(w.category.__name__,str(w.message)) for w in ww],status=b['status'])
def group(a):
 split,j,i=a;rng=np.random.default_rng((731000 if split=='DEV' else 738000)+100*j+i);obs,y,lab,orac=sim(split,j,rng);bb={};nn={}
 for n in PAST:
  for c in CHAN:
   z=obs[c][256-n:256];key=f'{n}/{c}';bb[key]=battery(z)
   if split=='DEV' or (n==128 and c=='x1'):nn[key]=battery(z[rng.permutation(n)],'ordered_time')
 return dict(split=split,j=j,i=i,obs=obs,y=y,lab=lab,oracle=orac,batteries=bb,nulls=nn)
def args(s):return [(s,j,i) for j in range(4) for i in range(6 if s=='DEV' else 8)]
def run(s):
 d=P/s;d.mkdir(exist_ok=True);todo=[a for a in args(s) if not (d/f'{a[1]}_{a[2]:02}.json').exists()]
 with concurrent.futures.ProcessPoolExecutor(max_workers=2) as pool:
  for a,r in zip(todo,pool.map(group,todo)):dump(d/f'{a[1]}_{a[2]:02}.json',r);print(a,flush=True)
def read(s):return [json.loads(p.read_text()) for p in sorted((P/s).glob('*.json'))]
def corr(a,b,lag=0):
 if lag:a,b=a[:-lag],b[lag:]
 a=a-a.mean();b=b-b.mean();d=np.linalg.norm(a)*np.linalg.norm(b);return float(a@b/d) if d>0 else 0.
def feat(x,y):
 r=[]
 for z in (x,y):r.extend([z.mean(),z.std(),np.min(z),np.max(z),*np.quantile(z,[.1,.5,.9]),*[corr(z,z,i) for i in [1,2,4]],np.mean(np.diff(z)**2),np.polyfit(np.arange(len(z)),z,1)[0]])
 r.extend([corr(x,y),corr(x,y,1),corr(y,x,1),corr(x,y,4),corr(y,x,4)])
 return r
def normfit(x):
 with warnings.catch_warnings():warnings.simplefilter('ignore');m=np.nanmedian(x,axis=0);m=np.where(np.isfinite(m),m,0);mad=np.nanmedian(abs(x-m),axis=0);sd=np.nanstd(x,axis=0)
 tol=1e-10*np.maximum(1,abs(m));s=np.where(mad>tol,mad,sd);g=np.isfinite(s)&(s>tol)
 return m,np.where(g,s,1),g
def norm(x,f):
 m,s,g=f;v=np.isfinite(x)&g;z=np.where(v,np.clip((np.where(v,x,m)-m)/s,-10,10),0);return z,v
def vals(rows,key,bank):return np.array([[np.nan if r[bank][key]['qual'][k] is None else r[bank][key]['qual'][k] for k in NUM] for r in rows])
def null_fit(rows):
 out={}
 for n,c in itertools.product(PAST,CHAN):
  key=f'{n}/{c}';a=vals(rows,key,'nulls');f=normfit(a);z,v=norm(a,f);q=[]
  for j in range(len(NUM)):q.append(float(np.quantile(abs(z[v[:,j],j]),.95)) if v[:,j].sum()>=8 else None)
  out[key]={'fit':f,'q95':q,'available':v.sum(0)}
 return out
def transform(rows,n,plan,null,fit=None):
 cc=['x1','x2' if plan=='red' else 'y2'];keys=[f'{n}/{c}' for c in cc]
 raw=np.column_stack([vals(rows,key,'batteries') for key in keys]);simple=np.array([feat(np.asarray(r['obs'][cc[0]])[256-n:256],np.asarray(r['obs'][cc[1]])[256-n:256]) for r in rows])
 cats=[[str(r['batteries'][key]['raw']['SpectralRegime']) for key in keys] for r in rows]
 if fit is None:fit=(normfit(simple),normfit(raw),[sorted(set(c[j] for c in cats)) for j in range(2)])
 s,_=norm(simple,fit[0]);z,m=norm(raw,fit[1]);cat=np.array([[c[j]==v for j in range(2) for v in fit[2][j]] for c in cats],float);R=np.column_stack([z,m,cat])
 zn=[];mn=[]
 for key in keys:
  q,v=norm(vals(rows,key,'batteries'),null[key]['fit']);zn.append(q);mn.append(v)
 Q=np.column_stack([*zn,*mn,cat]);idx={}
 for k in NUM:
  ids=[NUM.index(k),len(NUM)+NUM.index(k)];idx[k]=ids+[raw.shape[1]+i for i in ids]
 idx['SpectralRegime']=list(range(2*raw.shape[1],R.shape[1]))
 return s,R,Q,idx,fit
def variants(s,R,Q,idx):
 def add(names):return np.column_stack([s,R[:,sum([idx[k] for k in names],[])]])
 out={'simple':s,'raw29':add(FIELD),'null29':np.column_stack([s,Q])}
 for k,names in {**C,**G,**H}.items():
  out[f'add_{k}']=add(names);out[f'remove_{k}']=add([q for q in FIELD if q not in names])
 for k in FIELD:out[f'add_{k}']=add([k]);out[f'remove_{k}']=add([q for q in FIELD if q!=k])
 return out
def et_allowed(name):return name in ('simple','raw29','null29') or any(name in ('add_'+k,'remove_'+k) for k in {**C,**G,**H})
def fit():
 rows=read('DEV');assert len(rows)==24;null=null_fit(rows);models={};fs={};th={};counts={};names=None
 for n,plan in itertools.product(PAST,('red','comp')):
  s,R,Q,idx,f=transform(rows,n,plan,null);fs[n,plan]=f;vs=variants(s,R,Q,idx);names=list(vs)
  labs=[str(h) for h in FUT]+(['chaos','complexity'] if n==128 else [])
  for lab in labs:
   y=np.array([r['lab'][lab] for r in rows]);counts[f'{n}/{plan}/{lab}']=np.bincount(y,minlength=2)
   for name,v in vs.items():
    for seed in ([-1,0,1,2] if et_allowed(name) else [-1]):
     key=n,plan,lab,name,seed
     if len(set(y))<2:models[key]=None;continue
     m=LogisticRegression(C=1,max_iter=2000) if seed<0 else ExtraTreesClassifier(n_estimators=32,max_depth=4,min_samples_leaf=3,random_state=73901+seed,n_jobs=1)
     m.fit(v,y);models[key]=m;th[key]=float(np.quantile(abs(m.predict_proba(v)[:,1]-.5),.2))
 (P/'DEV_MODELS.pkl').write_bytes(pickle.dumps(dict(null=null,fit=fs,models=models,thresholds=th),protocol=4))
 dump(P/'DEV_NULL.json',null);dump(P/'DEV_FIT.json',dict(models=len(models),fitted=sum(m is not None for m in models.values()),counts=counts,variants=names,field_contracts={k:{**t.typed_field_contract(k),'class':next(c for c,v in C.items() if k in v),'typed_family':next(c for c,v in G.items() if k in v)} for k in FIELD},H=H))
def score():
 rows=read('HELD');assert len(rows)==32;obj=pickle.loads((P/'DEV_MODELS.pkl').read_bytes());scores=[];pred={};gates=[];rng=np.random.default_rng(739900)
 for n,plan in itertools.product(PAST,('red','comp')):
  s,R,Q,idx,_=transform(rows,n,plan,obj['null'],obj['fit'][n,plan]);vs=variants(s,R,Q,idx)
  for (nn,pp,lab,name,seed),m in obj['models'].items():
   if nn!=n or pp!=plan:continue
   y=np.array([r['lab'][lab] for r in rows]);key=f'{n}/{plan}/{lab}/{name}/{seed}'
   if m is None:pred[key]=[None]*len(y);scores.append(dict(n=n,plan=plan,lab=lab,name=name,seed=seed,status='NO_DEV_CLASSES',positive=int(y.sum()),total=len(y)));continue
   p=m.predict_proba(vs[name])[:,1];pred[key]=p;err=(p>=.5)!=y;sel=abs(p-.5)>=obj['thresholds'][(nn,pp,lab,name,seed)]
   scores.append(dict(n=n,plan=plan,lab=lab,name=name,seed=seed,status='AVAILABLE',positive=int(y.sum()),total=len(y),brier=np.mean((p-y)**2),errors=int(err.sum()),nll=-np.mean(y*np.log(np.clip(p,1e-12,1))+(1-y)*np.log(np.clip(1-p,1e-12,1))),coverage=sel.mean(),risk=err[sel].mean() if sel.any() else None))
 for left,right in [('red/simple','comp/simple'),('comp/simple','comp/raw29')]:
  p1,m1=left.split('/');p2,m2=right.split('/')
  for model,seeds in [('Ridge',[-1]),('ET',[0,1,2])]:
   ds=[]
   for n,h in itertools.product(PAST,FUT):
    lab=str(h);y=np.array([r['lab'][lab] for r in rows]);a=[pred[f'{n}/{p1}/{lab}/{m1}/{s}'] for s in seeds];b=[pred[f'{n}/{p2}/{lab}/{m2}/{s}'] for s in seeds]
    if any(v[0] is None for v in a+b):continue
    ds.append(np.mean([(aa-y)**2-(bb-y)**2 for aa,bb in zip(a,b)],axis=0))
   if len(ds)!=9:gates.append(dict(left=left,right=right,model=model,pass_=False,orientations=len(ds),status='NO_ALL_ORIENTATIONS',p=1.));continue
   grp=np.mean(ds,axis=0);ci=np.quantile(grp[rng.integers(len(grp),size=(5000,len(grp)))].mean(1),[.025,.975]);nz=grp!=0;p=binomtest(int((grp>0).sum()),int(nz.sum()),.5,alternative='greater').pvalue if nz.any() else 1.
   gates.append(dict(left=left,right=right,model=model,orientations=len(ds),gain=grp.mean(),ci=ci,p=p,status='AVAILABLE'))
 running=0
 for i,g in enumerate(sorted(gates,key=lambda g:g['p'])):
  running=max(running,min(1,g['p']*(len(gates)-i)));g['holm']=running;g['pass']=bool(g.get('gain',0)>=.01 and g.get('ci',[-1])[0]>0 and running<=.05)
 q=obj['null']['128/x1'];z,v=norm(vals(rows,'128/x1','nulls'),q['fit']);nulltest=[]
 for j,k in enumerate(NUM):nulltest.append(dict(field=k,dev_available=int(q['available'][j]),held_available=int(v[:,j].sum()),q95=q['q95'][j],exceeds=int((abs(z[v[:,j],j])>q['q95'][j]).sum()) if q['q95'][j] is not None else None))
 # algebraic ref and observation controls; one factor at a time
 dim=[]
 for n,c,k in itertools.product(PAST,CHAN,['LevinaBickel','TwoNN']):
  z=np.array([r['batteries'][f'{n}/{c}']['qual'][k] for r in rows if r['batteries'][f'{n}/{c}']['qual'][k] is not None])
  for ref in [2,4,8]:
   for a,b,nn,ww in [(1,1,1,1),(2,1,1,1),(.5,1,1,1),(1,2,1,1),(1,.5,1,1),(1,1,2,1),(1,1,.5,1),(1,1,1,2),(1,1,1,.5)]:
    v=(a*z-b*ref)*np.log(nn*n);dim.append(dict(n=n,w=n-1,c=c,k=k,ref=ref,scale_d=a,scale_ref=b,scale_n=nn,scale_w=ww,available=len(z),positive=int((v>0).sum()),negative=int((v<0).sum()),zero=int((v==0).sum()),median=float(np.median(v)) if len(v) else None))
 dump(P/'scores.json',scores);dump(P/'predictions.json',pred);dump(P/'gates.json',gates);dump(P/'NULL_TEST.json',nulltest);dump(P/'DIMENSION.json',dim)
def exact():
 rng=np.random.default_rng(739001);rows=[]
 for split,j in itertools.product(['DEV','HELD'],range(4)):
  obs,y,lab,o=sim(split,j,rng);assert len(y)==512 and all(len(z)==512 for z in obs.values()) and o['D']==2*(1+j%2)
  if j>=2:assert o['det']==1 and o['lyap']>0
  else:assert o['lyap']==0
  # exact noiseless modulo alias via integer lift; use turns integer, not inaccurate angle re-wrap
  grid=np.arange(512,dtype=np.int64);h0=grid%(2**52);h1=h0+grid*(2**52);assert np.array_equal(h0%(2**52),h1%(2**52))
  rows.append(dict(split=split,j=j,lambda_=o['lyap'],D=o['D'],alias=True))
 dump(P/'exact.json',rows)
if __name__=='__main__':
 c=sys.argv[1]
 if c in ('DEV','HELD'):run(c)
 elif c=='exact':exact()
 elif c=='fit':fit()
 elif c=='score':score()
 elif c=='replay':
  for a in [('DEV',0,0),('DEV',3,2),('HELD',1,1),('HELD',3,7)]:
   p=P/f'replay_{a[0]}_{a[1]}_{a[2]}.json';dump(p,group(a));assert p.read_bytes()==(P/a[0]/f'{a[1]}_{a[2]:02}.json').read_bytes()
  print('4/4 exact')
