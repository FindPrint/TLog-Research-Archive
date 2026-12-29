"""S86-B dynamical atlas; declared state/support dimension versus instrument."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import numpy as np, json,gzip,hashlib,pathlib,sys,importlib.util,itertools,collections
from concurrent.futures import ProcessPoolExecutor
from sklearn.linear_model import LogisticRegression,Ridge
from sklearn.preprocessing import StandardScaler
P=pathlib.Path(__file__).resolve().parent
MONO=P.parents[1]/'s85/shared/TLog_V3_3_0_Universel_Candidate.py'
SHA='84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3'
MODES=('linfast','linslow','saturation','near','bifcross','rotation','expanding','mixed','escape')
NS=(64,128,256); VIEWS=('axis1','projection')
TASKS=('bounded','saturation','slow','transition','rotation','chaos','complexity','escape')
T=1280;mod=2**61-1;m=None
def load():
 global m
 if m is None:
  assert hashlib.sha256(MONO.read_bytes()).hexdigest()==SHA
  sp=importlib.util.spec_from_file_location('tlog86b',MONO);m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m;sp.loader.exec_module(m)
 return m
def dump(p,obj):
 b=json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False,default=lambda x:x.item() if isinstance(x,np.generic) else x.tolist()).encode()
 if str(p).endswith('.gz'):p.write_bytes(gzip.compress(b,mtime=0))
 else:p.write_bytes(b)
def read(p):return json.loads(gzip.decompress(p.read_bytes()) if str(p).endswith('.gz') else p.read_bytes())
def valid(x):return type(x) in (float,int) and np.isfinite(x)
def state(split,d,mode,rep):
 # All stochastic noise and initial states distinct by split/rep/mode except the exact paired rotation/mixed hidden-state witness.
 base=86020000 if split=='DEV' else 86030000
 f=MODES.index(mode);r=np.random.default_rng(base+10000*f+100*d+rep)
 held=split=='HELD';x=np.zeros((T,d))
 truth=dict(state_dim=d,support_dim=None if mode in ('escape','bifcross') else d,
            support_shape='full Euclidean' if mode.startswith('lin') else 'open bounded cube' if mode in ('saturation','near','bifcross') else 'torus' if mode in ('rotation','expanding','mixed') else 'no stationary support',
            theoretical_exponent=None,jac_fixed=None,response_ratio=None,critical_control=None)
 if mode in ('rotation','expanding','mixed'):
  r0=np.random.default_rng(base+717000+100*d+rep) # pair rotation/mixed, same axis1
  initials=[int(v) for v in r0.integers(1,mod,size=d,dtype=np.int64)]
  # integer discretization of continuous torus; map exactly reproducible without binary float collapse
  steps=r0.integers(1,mod,size=d,dtype=np.int64)
  mult=3 if held else 2
  expanding=[mode=='expanding' or (mode=='mixed' and j%2==1) for j in range(d)]
  q=initials[:]
  for i in range(T):
   x[i]=[v/mod for v in q]
   q=[(mult*v)%mod if ex else (v+int(st))%mod for v,ex,st in zip(q,expanding,steps)]
  truth.update(theoretical_exponent=float(np.log(mult)) if any(expanding) else 0.,rotation_modes=int(d-sum(expanding)),expanding_modes=int(sum(expanding)),theory='continuous torus idealization; modular finite discretization')
 elif mode.startswith('lin'):
  a=.3 if mode=='linfast' else .985
  if held:a=.48 if mode=='linfast' else .975
  # HELD state matrix non-diagonal orthogonal conjugate of diagonal spectrum, genuinely different observation/process covariance.
  eig=a*np.linspace(.81,1,d);q,_=np.linalg.qr(r.normal(size=(d,d))) if held else (np.eye(d),None)
  A=(q*eig)@q.T;e=r.normal(size=(T,d));x[0]=r.normal(size=d)
  for i in range(1,T):x[i]=A@x[i-1]+.2*e[i]
  truth.update(jac_fixed=float(np.max(abs(eig))),response_ratio=1.,theory='nondegenerate stationary Gaussian linear; spectral radius',matrix=A.tolist())
 elif mode in ('saturation','near','bifcross'):
  # independent bounded stochastic noise; deterministic fixed-point skeleton used to define slowing/crossing, not null stochastic stability.
  a=.45 if mode=='saturation' else .985
  if held:a=.55 if mode=='saturation' else .975
  if mode=='bifcross':a=.8
  e=.045*r.normal(size=(T,d));g=lambda z:np.arctan(z) if held else np.tanh(z)
  x[0]=r.normal(size=d)*.05
  for i in range(1,T):
   a0=(1.4 if held else 1.3) if mode=='bifcross' and i>=T-96 else a
   x[i]=g(a0*x[i-1]+e[i])
  # independent analytic response to forcing; tanh or arctan saturation ratio derivative at 3 vs 0.
  ratio=(1/10 if held else 1/np.cosh(3)**2)
  truth.update(jac_fixed=a,response_ratio=ratio,critical_control=1. if mode=='bifcross' else None,cross_index=T-96 if mode=='bifcross' else None,theory='noiseless odd nonlinear skeleton; pitchfork gain=1')
 else:
  a=1.004 if held else 1.002;x[0]=r.uniform(.3,1,size=d)
  for i in range(1,T):x[i]=a*x[i-1]
  truth.update(theoretical_exponent=float(np.log(a)),jac_fixed=a,response_ratio=1.,theory='unbounded linear deterministic escape; not compact chaos')
 # deterministic common projection weights by d, rep, split, independent of mechanism
 rr=np.random.default_rng(base+822000+100*d+rep);w=rr.uniform(.5,1.5,d);w/=np.linalg.norm(w)
 return x,truth,w
def target(mode,n,d):
 tor=mode in ('rotation','expanding','mixed')
 fixed=mode in ('linfast','linslow','saturation','near')
 return {'bounded':int(mode in ('rotation','expanding','mixed','saturation','near','bifcross')),
 'saturation':int(mode in ('saturation','near','bifcross')) if mode not in ('rotation','expanding','mixed') else None,
 'slow':int(mode in ('linslow','near')) if fixed else None,
 'transition':int(mode=='bifcross' and n>96) if n>96 and mode in ('linfast','linslow','saturation','near','bifcross') else None,
 'rotation':int(mode in ('rotation','mixed')) if tor else None,
 'chaos':int(mode in ('expanding','mixed')) if tor else None,
 'complexity':int(mode=='mixed') if tor and d>1 else None,
 'escape':int(mode=='escape')}
def simple(x):
 z=x-np.mean(x);sd=np.std(z);q=z/max(sd,1e-15);p=np.abs(np.fft.rfft(q))**2
 return [float(np.mean(x)),float(sd),float(np.mean(q**3)),float(np.mean(q**4)),*[float(np.dot(q[:-k],q[k:])/len(q)) for k in (1,2,4)],float(np.sum(p[1:5])/max(1e-15,np.sum(p)))]
def measure(y,embed=6):
 b=load().s57_qualified_battery(y,backend='f3',m_embed=embed,order='ordered_time',dt=1.,clock_provenance='regular_declared_synthetic')
 fs={k:{j:v.get(j) for j in ('value','status','kind','class','known_support','typed_contract')} for k,v in b['fields'].items()};assert len(fs)==29
 return fs
def generation(t):
 split,d,mode,rep=t;x,truth,w=state(split,d,mode,rep)
 rows=[];nulls=[];embed=[];base_group=f'{split}:{d:02}:{mode}:{rep}'
 for n in NS:
  xx=x[-n:]
  for v in VIEWS:
   y=xx[:,0] if v=='axis1' else xx@w
   row=dict(group=base_group,n=n,view=v,d=d,mode=mode,rep=rep,truth=truth,target=target(mode,n,d),simple=simple(y),fields=measure(y),signal=y.tolist())
   rows.append(row)
 # matched nulls at fixed cost: 4 dimensions x 3 mechanisms x 1 replicate, n128 scalar projection.
 if d in (1,4,7,10) and rep==0 and mode in ('linfast','rotation','expanding'):
  y=x[-128:]@w;rr=np.random.default_rng((86080000 if split=='DEV' else 86090000)+100*d+MODES.index(mode))
  for kind in ('perm','iaaft'):
   for j in range(19):
    s=rr.permutation(y) if kind=='perm' else load().f3_iaaft_surrogate(y,rr)
    nulls.append(dict(group=base_group,kind=kind,rep=j,mode=mode,d=d,fields=measure(s),simple=simple(s),relative_spectral_error=float(np.linalg.norm(abs(np.fft.rfft(s))-abs(np.fft.rfft(y)))/max(np.linalg.norm(abs(np.fft.rfft(y))),1e-15))))
 if rep==0 and d in (1,4,7,10):
  y=x[-128:]@w
  for mm in (2,4,8):embed.append(dict(group=base_group,d=d,mode=mode,m=mm,fields=measure(y,mm)))
 return rows,nulls,embed
def build(split):
 p=P/(split+'.json.gz')
 if p.exists():return read(p)
 tasks=[(split,d,mode,r) for d in range(1,11) for mode in MODES if not(mode=='mixed' and d==1) for r in range(3)]
 with ProcessPoolExecutor(max_workers=2) as e:rr=list(e.map(generation,tasks))
 result={k:sum((x[i] for x in rr),[]) for i,k in enumerate(('rows','nulls','embed'))};dump(p,result);return result
def mapping(dev):
 names=sorted(dev['rows'][0]['fields']);h4=load().V25_BATTERY_CLASSES
 typed=collections.defaultdict(list)
 for k in names:typed[dev['rows'][0]['fields'][k]['typed_contract']['shared_source']].append(k)
 h8={'C2':list(h4['C1']),'C3':list(h4['C2']),'C4':['SpectralBeta','SpectralR2','SpectralDimension','SpectralDimensionBruteInfo','SpectralRegime','Hurst','HurstRS_Raw'],'C5':list(h4['C3'])+['SampleEn','MultifractalDeltaAlpha','SingularityFmax'],'C6':['MaxLyapunov']}
 assert sorted(sum(h8.values(),[]))==names
 return dict(names=names,H4={k:list(v) for k,v in h4.items()},H8_projection=h8,typed=dict(typed))
def prep(train,test,names):
 a=[];b=[];cols=[]
 for k in names:
  x=[r['fields'][k]['value'] for r in train];y=[r['fields'][k]['value'] for r in test]
  if k=='SpectralRegime':
   for c in sorted(set(z for z in x if isinstance(z,str))):
    a.append([float(z==c) for z in x]);b.append([float(z==c) for z in y]);cols.append(k)
  else:
   z=np.array([v for v in x if valid(v)])
   med=float(np.median(z)) if len(z) else 0.;sc=float(np.subtract(*np.percentile(z,[75,25]))) if len(z) else 0.
   trans=lambda q:[float(np.clip((v-med)/sc,-8,8)) if valid(v) and sc>max(1e-12,abs(med)*1e-12) else 0. for v in q]
   a.append(trans(x));b.append(trans(y));cols.append(k)
  f=lambda z:[float(valid(v) or isinstance(v,str)) for v in z]
  a.append(f(x));b.append(f(y));cols.append(k)
 s=StandardScaler().fit([r['simple'] for r in train]);aa=s.transform([r['simple'] for r in train]);bb=s.transform([r['simple'] for r in test])
 # mask/category statuses separate; weights within same field avoid more one-hot dimensions increasing its budget.
 count=collections.Counter(cols);w=np.array([1/np.sqrt(count[k]) for k in cols])
 return aa,bb,np.array(a).T*w,np.array(b).T*w,np.array(cols)
def design(aa,bb,a,b,cols,part=None,selected=None):
 if selected is not None:
  ix=np.isin(cols,selected);a,b,cols=a[:,ix],b[:,ix],cols[ix]
 if part:
  wmap={k:1/np.sqrt(len(v)) for v in part.values() for k in v}
  norm=np.sqrt(len(wmap)/sum(v*v for v in wmap.values()));w=np.array([wmap[k]*norm for k in cols]);a=a*w;b=b*w
 return np.c_[aa,a],np.c_[bb,b]
def brier(tr,te,mp,task,kind='all29',select=None):
 a,b,x,y,c=prep(tr,te,mp['names'])
 if kind=='simple':pass
 elif kind=='dimension_only':
  # deliberately declared oracle baseline (state D known), not available to monolith
  a=np.c_[a,[r['d'] for r in tr]];b=np.c_[b,[r['d'] for r in te]]
 else:a,b=design(a,b,x,y,c,mp.get(kind) if kind not in ('all29','subset') else None,select)
 model=LogisticRegression(C=.3,max_iter=1200,random_state=0).fit(a,[r['target'][task] for r in tr]);p=model.predict_proba(b)[:,1]
 return (p-np.array([r['target'][task] for r in te]))**2,p
def rows(d,n,v,task=None):
 return [r for r in d['rows'] if r['n']==n and r['view']==v and (task is None or r['target'][task] is not None)]
def evaluate(dev,held,mp):
 e={'orientation':{},'primary':{},'dimension':{},'aliases':[],'nulls':{},'embed':{},'ablation':{}}
 # primary projection view; compare axis1 at matched scalar budget.
 rr=np.random.default_rng(86040000)
 for t in TASKS:
  e['orientation'][t]={}
  for a,b in itertools.product(NS,NS):
   tr=rows(dev,a,'projection',t);te=rows(held,b,'projection',t)
   if len(set(r['target'][t] for r in tr))<2 or len(set(r['target'][t] for r in te))<2:continue
   out={}
   for mth in ('simple','all29','H4','H8_projection','typed','dimension_only'):
    loss,p=brier(tr,te,mp,t,mth);out[mth]=float(np.mean(loss))
    if a==b==128:
     e['primary'].setdefault(t,{})[mth]=loss.tolist()
   e['orientation'][t][f'{a}->{b}']=out
  tr=rows(dev,128,'axis1',t);te=rows(held,128,'axis1',t)
  e['primary'][t]['axis1_simple']=brier(tr,te,mp,t,'simple')[0].tolist()
  e['primary'][t]['axis1_all29']=brier(tr,te,mp,t,'all29')[0].tolist()
  tr=rows(dev,128,'projection',t);te=rows(held,128,'projection',t)
  # Compare fixed grouped paired gains (stratified by mode and dimension). Each row unique simulated trajectory except paired rotation/mixed.
  strata=collections.defaultdict(lambda:collections.defaultdict(list))
  for i,r in enumerate(te):strata[r['d']][r['rep']].append(i)
  indices=np.array([np.concatenate([v[j] for v in strata.values() for j in rr.choice(list(v),len(v),replace=True)]) for _ in range(3000)])
  e['primary'][t]['paired']={}
  for k in ('all29','H4','H8_projection','typed'):
   delta=np.array(e['primary'][t]['simple'])-np.array(e['primary'][t][k]);e['primary'][t]['paired'][k]=[float(delta.mean()),*np.quantile(delta[indices].mean(1),[.05/64,1-.05/64])]
  # complete individual and family add/drop primary at held projection, point estimates only.
  res={}
  for k in mp['names']:
   res[f'field/add/{k}']=float(np.mean(brier(tr,te,mp,t,'subset',[k])[0]))
   res[f'field/drop/{k}']=float(np.mean(brier(tr,te,mp,t,'subset',[x for x in mp['names'] if x!=k])[0]))
  for fam in ('H4','H8_projection','typed'):
   for k,v in mp[fam].items():
    res[f'{fam}/add/{k}']=float(np.mean(brier(tr,te,mp,t,'subset',v)[0]))
    res[f'{fam}/drop/{k}']=float(np.mean(brier(tr,te,mp,t,'subset',[x for x in mp['names'] if x not in v])[0]))
  e['ablation'][t]=res
 # dimension comparison, only known invariant support, not transitional/escape rows
 for n,v in itertools.product(NS,VIEWS):
  te=[r for r in rows(held,n,v) if r['truth']['support_dim'] is not None];tr=[r for r in rows(dev,n,v) if r['truth']['support_dim'] is not None]
  base=np.array([r['d'] for r in te]);a,b,x,y,c=prep(tr,te,mp['names']);pred={}
  for name,aa,bb in [('simple',a,b),('all29',np.c_[a,x],np.c_[b,y])]:
   model=Ridge(alpha=10).fit(aa,[r['d'] for r in tr]);p=model.predict(bb);pred[name]=float(np.mean(abs(p-base)))
  for k in ('TwoNN','LevinaBickel','CorrelationD2','InformationD1'):
   vals=np.array([r['fields'][k]['value'] if valid(r['fields'][k]['value']) else np.nan for r in te]);ok=np.isfinite(vals)
   pred[k]=dict(n=int(ok.sum()),total=len(vals),mae=float(np.mean(abs(vals[ok]-base[ok]))) if ok.any() else None,ref4_mismatch=int(np.sum((vals[ok]>4)!=(base[ok]>4))))
   pred[k]['by_d']={}
   for dd in range(1,11):
    z=vals[(base==dd)&ok]
    pred[k]['by_d'][dd]={'n':len(z),'below4':int(np.sum(z<4)),'at4':int(np.sum(z==4)),'above4':int(np.sum(z>4)),'mae':float(np.mean(abs(z-dd))) if len(z) else None}
   pred[k]['by_mode_at4']={}
   for mm in MODES:
    zs=[v for v,r in zip(vals,te) if r['mode']==mm and r['d']==4 and np.isfinite(v)]
    if zs:pred[k]['by_mode_at4'][mm]={'values':zs,'median':float(np.median(zs))}
  e['dimension'][f'{n}/{v}']=pred
 # exact aliases in same axis + comparison projection, no duplicate random independent interpretation
 for n,d,rep in itertools.product(NS,range(2,11),range(3)):
  pair=[r for r in rows(held,n,'axis1') if r['d']==d and r['rep']==rep and r['mode'] in ('rotation','mixed')]
  assert len(pair)==2
  e['aliases'].append(dict(n=n,d=d,rep=rep,signal_equal=pair[0]['signal']==pair[1]['signal'],fields_equal=pair[0]['fields']==pair[1]['fields'],opposite_chaos=pair[0]['target']['chaos']!=pair[1]['target']['chaos']))
 # Null ranks per independent null family; exact p resolution, conservative max statistic within comparable groups not used; descriptive individual field counts.
 source={r['group']:r for r in rows(held,128,'projection')}
 for nullkind in ('perm','iaaft'):
  for mode in ('linfast','rotation','expanding'):
   counts={}
   for name in mp['names']:
    hits=0;nn=0
    for d in (1,4,7,10):
     rs=[r for r in held['nulls'] if r['kind']==nullkind and r['mode']==mode and r['d']==d]
     obs=source[rs[0]['group']]['fields'][name]['value'];vals=[r['fields'][name]['value'] for r in rs]
     if not valid(obs) or not all(valid(v) for v in vals):continue
     # two-sided deviation from pooled median, exchangeable finite rank if surrogate valid
     pooled=np.array([obs]+vals);dist=abs(pooled-np.median(pooled));p=np.sum(dist>=dist[0]-1e-12)/20
     nn+=1;hits+=p<=.05
    counts[name]=[hits,nn]
   e['nulls'][nullkind+'/'+mode]=counts
 # Embedding sensitivity in same exact signal: any sign switches around 4 among qualified m=2,4,6,8
 for n in ('TwoNN','LevinaBickel'):
  cnt=0;den=0;detail=[]
  for g in sorted({r['group'] for r in held['embed']}):
   vals=[r['fields'][n]['value'] for r in held['embed'] if r['group']==g]+[source[g]['fields'][n]['value']]
   v=[x for x in vals if valid(x)]
   if len(v)>=2:
    den+=1;sw=min(v)<4<max(v);cnt+=sw;detail.append([g,v,sw])
  e['embed'][n]=dict(switches=cnt,total=den,values=detail)
 return e
if __name__=='__main__':
 if sys.argv[1]=='dev':
  d=build('DEV');dump(P/'mapping.json',mapping(d))
 elif sys.argv[1]=='held':
  d=read(P/'DEV.json.gz');h=build('HELD');dump(P/'result.json',evaluate(d,h,read(P/'mapping.json')))
