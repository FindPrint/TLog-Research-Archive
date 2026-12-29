#!/usr/bin/env python3
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[k]='1'
import argparse, hashlib, importlib.util, pathlib, sys, json, gzip, itertools, math, collections, concurrent.futures, warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
warnings.filterwarnings("ignore",category=RuntimeWarning)
SHA="84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3"
H=('micro','meso','macro'); ENDS=(64,112,176); N=208
PATHS=('LSQ','LQQ','QSL','LSL','LRK','LRB','SBS','LEL','LLL','QQQ','HHH','SSS')
SEEDS={'dev':850301,'held':850399,'nulldev':850311,'nullcal':850302,'nullheld':850391,'alias':850388,'inference':850397}
NN={'nulldev':24,'nullcal':48,'nullheld':64}
MONO=None
def digest(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def clean(x):
 if isinstance(x,dict):return {str(k):clean(v) for k,v in x.items()}
 if isinstance(x,(list,tuple,np.ndarray)):return [clean(v) for v in x]
 if isinstance(x,(np.bool_,bool)):return bool(x)
 if isinstance(x,np.integer):return int(x)
 if isinstance(x,(np.floating,float)):return float(x) if np.isfinite(x) else None
 return x
def save(p,x):
 p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True);b=json.dumps(clean(x),sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
 if p.suffix=='.gz':
  with p.open('wb') as f:
   with gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0) as z:z.write(b)
 else:p.write_bytes(b)
def read(p):
 p=pathlib.Path(p)
 with (gzip.open(p,'rt') if p.suffix=='.gz' else p.open()) as f:return json.load(f)
def init(path):
 global MONO
 assert digest(path)==SHA
 sp=importlib.util.spec_from_file_location('tlog85c',path);MONO=importlib.util.module_from_spec(sp);sys.modules[sp.name]=MONO;sp.loader.exec_module(MONO)
def rng(split,i=0,j=0):return np.random.default_rng(np.random.SeedSequence([SEEDS[split],i,j]))
def make(split,i,route,alias=False):
 r=rng(split,i); held=split in ('held','nullheld','alias')
 t1=66+int(r.integers(-17,18));t2=123+int(r.integers(-18,19));t1=max(42,t1);t2=max(t1+20,t2)
 if alias:t1=86;t2=138
 mode=np.array([route[0] if t<t1 else route[1] if t<t2 else route[2] for t in range(N)])
 x=np.zeros(N);y=np.zeros(N);x[0]=r.uniform(.12,.83);y[0]=r.uniform(-.4,.4)
 e=r.normal(size=(2,N));noise=r.normal(size=(2,N));is_y_nl=i%2==1;sensor=(i//2)%2
 a=r.uniform(.35,.68) if not held else r.uniform(.45,.78);coef=r.uniform(.28,.50);p=.31+(.14*r.random())
 bias=.58*(1-4*abs(np.arange(N)/(N-1)-.5))
 for t in range(1,N):
  m=mode[t];z=x[t-1];prev=mode[t-1]
  if m=='L':q=a*z+.10*e[0,t]
  elif m=='S':q=.69*np.tanh(z)+.10*e[0,t] if not held else .64*z/(1+abs(z))+.10*e[0,t]
  elif m=='R':q=.965*z+.025*e[0,t]
  elif m in 'KB':
   zz=np.tanh(z) if prev!=m and prev not in 'KB' else z
   q=(1+(0. if m=='K' else .28))*zz-zz**3
  elif m=='Q':
   q0=(.11+.78/(1+np.exp(-z))) if prev!='Q' else z
   q=4*q0*(1-q0) if not held else (q0/p if q0<p else (1-q0)/(1-p))
  elif m=='E':q=1.025*z+.012*e[0,t]
  elif m=='H':q=z+.18*(bias[t]+z-z**3)
  x[t]=q
  # y has a declared stable response, either linear or non-linear in x, with independent process fluctuations
  f=np.tanh(q) if is_y_nl else q
  y[t]=coef*y[t-1]+.24*f+.07*e[1,t]
 phy=np.stack([x,y]);obs=np.empty_like(phy)
 for j,v in enumerate(phy):
  g=1+.12*(j+1)
  if sensor:obs[j]=g*(.25*v+np.arcsinh(v)) if held else g*(.25*v+np.tanh(v))
  else:obs[j]=g*v
  obs[j]+=.028*noise[j]+.14*(j-1)
 labels={'nonlin':{},'chaos':{},'critical':{},'mixed':{},'confined_chaos':{}}
 for h,n in zip(H,ENDS):
  m=mode[n-1]
  labels['nonlin'][h]=int(m in 'SKBQH')
  labels['chaos'][h]=int(m=='Q');labels['critical'][h]=int(m=='K')
  labels['mixed'][h]=int((m in 'SKBQH')!=is_y_nl)
  labels['confined_chaos'][h]=int(m=='Q')
 transitions={a+'/'+b:int(np.any(mode[ENDS[j]-1:ENDS[k]-1]!=mode[ENDS[j]:ENDS[k]])) for j,a in enumerate(H) for k,b in enumerate(H) if j<k}
 return dict(id=f'{split}_{i:04d}',route=route,mode=''.join(mode),labels=labels,transitions=transitions,observed=obs,physical=phy,sensor=sensor,response_nonlinear=is_y_nl,breakpoints=[t1,t2],bias=bias if route=='HHH' else None)
def good(x):return isinstance(x,(int,float,np.number)) and not isinstance(x,(bool,np.bool_)) and np.isfinite(x)
def corr(a,b):
 a=a-a.mean();b=b-b.mean();d=np.sqrt((a@a)*(b@b));return float(a@b/d) if d>0 else None
def simple(x):
 n=len(x);v=x-x.mean();spec=np.abs(np.fft.rfft(v))**2;spec[0]=0.;q=n//2
 return {'mean':x.mean(),'std':x.std(),'range':np.ptp(x),'end_delta':x[-1]-x[0],'mean_abs_diff':np.mean(abs(np.diff(x))),'lag1':corr(x[:-1],x[1:]),'lag4':corr(x[:-4],x[4:]),'low_power':sum(spec[1:max(2,len(spec)//8)])/sum(spec) if sum(spec)>0 else None,'halves_mean_delta':x[q:].mean()-x[:q].mean(),'halves_var_delta':x[q:].var()-x[:q].var()}
def characterize(g,only=None):
 g['views']={}
 for h,n in zip(H,ENDS):
  if only and h!=only:continue
  xx,yy=g['observed'][:,:n];f={}
  for c,x in zip(('x','y'),(xx,yy)):
   b=MONO.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=1.,clock_provenance='regular_declared_synthetic')
   assert len(b['fields'])==29
   f[c]={'simple':simple(x),'fields':b['fields'],'status':b['status'],'support':[0,n]}
  f['cross']={'lag0':corr(xx,yy),'x_to_y':corr(xx[:-1],yy[1:]),'y_to_x':corr(yy[:-1],xx[1:]),'x2_to_y':corr(xx[:-1]**2,yy[1:]),'y2_to_x':corr(yy[:-1]**2,xx[1:])}
  f['n_acquired']=2*n;g['views'][h]=f
 return clean(g)
def task(s):
 split,i,path=s;return characterize(make(split,i,path))
def groups(split,pool):
 paths=[('LLL','SSS','QQQ')[i%3] for i in range(NN[split])] if split in NN else [p for p in PATHS for i in range(8)]
 return list(pool.map(task,((split,i,p) for i,p in enumerate(paths)),chunksize=2))
def vals(g,h,c):return {k:v['value'] for k,v in g['views'][h][c]['fields'].items()}
def stats(a):
 v=np.array([x for x in a if good(x)],float)
 if len(v)<max(4,.6*len(a)):return None
 m=float(np.median(v));s=float((np.quantile(v,.75)-np.quantile(v,.25))/1.349)
 if s<=max(1e-8,64*np.spacing(abs(m)+1)):return None
 return [m,s]
def nscore(v,st):
 d=[abs((v[k]-m)/s) for k,(m,s) in st.items() if good(v.get(k))]
 return max(d) if d else None
def nullfit(d,cal):
 z={}
 for h,c in itertools.product(H,('x','y')):
  st={k:s for k in vals(d[0],h,c) if (s:=stats([vals(x,h,c)[k] for x in d]))}
  z[h+'/'+c]={'stats':st,'cal':[nscore(vals(g,h,c),st) for g in cal]}
 z['global']=[max(r) if all(good(x) for x in r) else None for r in zip(*(x['cal'] for x in z.values()))]
 return z
def rank(v,a):return (1+sum(x>=v for x in a if good(x)))/(1+sum(good(x) for x in a)) if good(v) else None
def flat(g,h,nf):
 o={}
 for c in ('x','y'):
  r=g['views'][h][c];v=vals(g,h,c);p=c+'/'
  for k,x in r['simple'].items():o[p+'s/'+k]=x
  for k,x in v.items():o[p+'f/'+k]=x
  st=nf[h+'/'+c];q=nscore(v,st['stats']);o[p+'null_score']=q;o[p+'null_rank']=rank(q,st['cal']);o[p+'availability']=sum(x is not None for x in v.values())/29
 for k,v in g['views'][h]['cross'].items():o['cross/s/'+k]=v
 return o
def transform_fit(f):
 defs=[]
 for k in sorted(f[0]):
  a=[x[k] for x in f]
  if k.endswith('/f/SpectralRegime'):
   for cat in sorted(set(x for x in a if isinstance(x,str))):defs.append([k,'cat',cat])
  else:
   st=stats(a)
   if st:defs.append([k,'num',st])
  if any(x is None for x in a) and any(x is not None for x in a):defs.append([k,'mask',None])
 return defs
def apply(f,defs):
 X=[]
 for k,t,v in defs:
  a=[q[k] for q in f]
  X.append([float(x==v) for x in a] if t=='cat' else [float(x is None) for x in a] if t=='mask' else [float(np.clip((x-v[0])/v[1],-10,10)) if good(x) else 0. for x in a])
 return np.array(X).T
def mapping(example):
 h4={k:['f/'+x for x in v] for k,v in MONO.V25_BATTERY_CLASSES.items()};fields=['f/'+k for k in sorted(MONO.V25_BATTERY_NAMES)];typed=collections.defaultdict(list)
 for k,v in example['views']['micro']['x']['fields'].items():typed[v['typed_contract']['shared_source']].append('f/'+k)
 h8={'C1':['s/range','s/end_delta'],'C2':h4['C1'],'C3':h4['C2']+['s/halves_mean_delta','s/halves_var_delta'],'C4':['s/lag1','s/lag4','s/low_power']+['f/'+x for x in ('SpectralBeta','SpectralR2','SpectralDimension','SpectralDimensionBruteInfo','SpectralRegime','Hurst','HurstRS_Raw')],'C5':h4['C3']+['f/'+x for x in ('SampleEn','MultifractalDeltaAlpha','SingularityFmax')],'C6':['f/MaxLyapunov'],'C7':['null_score','null_rank'],'C8':['availability']}
 assert sorted(q for v in h8.values() for q in v if q.startswith('f/'))==fields
 return dict(H4=h4,H8=h8,typed=dict(typed),fields=fields)
def specs(defs,mp,primary):
 base=[k for k,t,v in defs if '/s/' in k]
 def cols(fs):return [c+'/'+x for c in ('x','y') for x in fs]
 h8=list(dict.fromkeys(itertools.chain.from_iterable(mp['H8'].values())))
 out={'simple':[base,[]],'29':[base+cols(mp['fields']),[]],'H4':[base+cols(mp['fields']),[]],'H8':[base+cols(h8),[]]}
 pairs=[('Higuchi','TwoNN'),('DFA_Dim','MaxLyapunov'),('CorrelationD2','SampleEn'),('LevinaBickel','Hurst')]
 out['H8_products']=[base+cols(h8),[(c+'/f/'+a,d+'/f/'+b) for a,b in pairs for c,d in [('x','y'),('y','x')]]]
 if primary:
  for name,sets in [('individual',{k:[k] for k in mp['fields']}),*[(f,mp[f]) for f in ('H4','H8','typed')]]:
   allcols=list(dict.fromkeys(itertools.chain.from_iterable(sets.values())))
   for k,fs in sets.items():
    out[name+'/add/'+k]=[base+cols(fs),[]];out[name+'/drop/'+k]=[base+cols([z for z in allcols if z not in fs]),[]]
 return out
def design(X,defs,s):
 keys,pairs=s;idx=[i for i,v in enumerate(defs) if v[0] in keys];nm={k:i for i,(k,t,v) in enumerate(defs) if t=='num'}
 pd=[(nm[a],nm[b]) for a,b in pairs if a in nm and b in nm]
 Z=X[:,idx]
 if pd:Z=np.column_stack([Z]+[np.clip(X[:,a]*X[:,b],-10,10) for a,b in pd])
 return Z,idx,pd
def fitmodel(X,defs,s,y):
 Z,idx,pd=design(X,defs,s);m=float(np.mean(y))
 if not len(idx) or len(set(y))==1:return dict(idx=[],pairs=[],beta=[],intercept=float(np.log((sum(y)+.5)/(len(y)-sum(y)+.5))))
 fit=LogisticRegression(C=.3,max_iter=500,tol=1e-8).fit(Z,y)
 return dict(idx=idx,pairs=pd,beta=fit.coef_[0],intercept=fit.intercept_[0])
def pred(X,m):
 z=X[:,m['idx']]
 if m['pairs']:z=np.column_stack([z]+[np.clip(X[:,a]*X[:,b],-10,10) for a,b in m['pairs']])
 a=np.clip(z@np.asarray(m['beta'])+m['intercept'],-40,40)
 return 1/(1+np.exp(-a))
def ylabels(g,a,b,l):return g['transitions'][a+'/'+b] if l=='transition' else g['labels'][l][b]
def fitall(g,nf,mp):
 fits={}
 for j,a in enumerate(H):
  F=[flat(x,a,nf) for x in g];defs=transform_fit(F);X=apply(F,defs);models={}
  for k,b in enumerate(H):
   for lab in ('nonlin','chaos','critical')+(('transition',) if j<k else ()):
    yy=[ylabels(x,a,b,lab) for x in g]
    for name,s in specs(defs,mp,a==b=='meso' and lab=='nonlin').items():
     models[b+'/'+lab+'/'+name]=fitmodel(X,defs,s,yy)
  fits[a]={'defs':defs,'models':models}
 return fits
def evaluate(g,fit,nf):
 preds={}
 for a,r in fit.items():
  X=apply([flat(x,a,nf) for x in g],r['defs'])
  for name,m in r['models'].items():preds[a+'/'+name]=pred(X,m)
 return preds
def wilson(k,n):
 p=k/n;z=1.95996398454;d=1+z*z/n;mid=(p+z*z/(2*n))/d;hh=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/d;return [mid-hh,mid+hh]
def infer(g,preds):
 scores={};diffs={}
 for k,v in preds.items():
  a,b,lab,_=k.split('/',3);y=np.array([ylabels(x,a,b,lab) for x in g]);d=(np.array(v)-y)**2
  scores[k]={'brier':d.mean(),'errors':int(sum((np.array(v)>=.5)!=y)),'positives':int(sum(y))};diffs[k]=d
 gates=[];r=rng('inference')
 pairs=[('meso/meso/nonlin/simple','meso/meso/nonlin/29'),('meso/meso/nonlin/29','meso/meso/nonlin/H8_products'),('micro/macro/transition/simple','micro/macro/transition/29'),('micro/macro/transition/29','micro/macro/transition/H8_products'),('meso/macro/chaos/simple','meso/macro/chaos/H8_products')]
 for a,b in pairs:
  d=diffs[a]-diffs[b];boot=d[r.integers(len(d),size=(10000,len(d)))].mean(1);p=(1+sum(np.mean(d*r.choice([-1,1],size=(10000,len(d))),axis=1)>=np.mean(d)))/10001
  gates.append({'baseline':a,'candidate':b,'gain':d.mean(),'CI':np.quantile(boot,[.025,.975]),'p':p})
 order=np.argsort([x['p'] for x in gates]);last=0
 for i,j in enumerate(order):
  last=max(last,min(1,(5-i)*gates[j]['p']));gates[j]['holm']=last;gates[j]['pass']=bool(gates[j]['gain']>=.01 and gates[j]['CI'][0]>0 and last<.05)
 return scores,gates
def main():
 ap=argparse.ArgumentParser();ap.add_argument('phase',choices=['dev','held']);ap.add_argument('--mono',required=True);ap.add_argument('--out',required=True);ap.add_argument('--fit-dir');ap.add_argument('--jobs',type=int,default=2);a=ap.parse_args();out=pathlib.Path(a.out);out.mkdir(exist_ok=True,parents=True)
 init(a.mono)
 with concurrent.futures.ProcessPoolExecutor(max_workers=a.jobs,initializer=init,initargs=(a.mono,)) as p:
  if a.phase=='dev':
   g=groups('dev',p);save(out/'dev.json.gz',g);print('dev',len(g),flush=True)
   nd=groups('nulldev',p);nc=groups('nullcal',p);save(out/'nulldev.json.gz',nd);save(out/'nullcal.json.gz',nc);nf=nullfit(nd,nc);mp=mapping(g[0]);fit=fitall(g,nf,mp);save(out/'fit.json.gz',dict(fit=fit,null=nf,mapping=mp));print('fit',sum(len(x['models']) for x in fit.values()),flush=True)
   return
  f=read(pathlib.Path(a.fit_dir)/'fit.json.gz');g=groups('held',p);save(out/'held.json.gz',g);print('held',len(g),flush=True)
  nh=groups('nullheld',p);save(out/'nullheld.json.gz',nh);print('nullheld',len(nh),flush=True)
 preds=evaluate(g,f['fit'],f['null']);scores,gates=infer(g,preds);save(out/'predictions.json.gz',preds)
 null=[]
 for z in nh:
  ss=[nscore(vals(z,h,c),f['null'][h+'/'+c]['stats']) for h,c in itertools.product(H,('x','y'))]
  q=rank(max(ss),f['null']['global']) if all(good(x) for x in ss) else None
  null.append(dict(id=z['id'],p=q,alert=q is not None and q<=.05))
 k=sum(x['alert'] for x in null);w=wilson(k,len(null));gates.append(dict(name='G6',pass_=bool(w[1]<=.1),count=k,wilson=w))
 alias=[]
 for i in range(12):
  x=characterize(make('alias',i,'LLL',True),'micro');y=characterize(make('alias',i,'LQQ',True),'micro')
  # Identical random draws and identical law through first 64 observations.
  r=f['fit']['micro'];F=[flat(z,'micro',f['null']) for z in (x,y)];X=apply(F,r['defs']);pp={k:pred(X,m) for k,m in r['models'].items()}
  same=bool(np.array_equal(np.array(x['observed'])[:,:64],np.array(y['observed'])[:,:64]) and all(v[0]==v[1] for v in pp.values()) and x['transitions']['micro/macro']!=y['transitions']['micro/macro'])
  alias.append(dict(id=i,truth=[x['transitions']['micro/macro'],y['transitions']['micro/macro']],same=same,predictions=pp))
 gates.append(dict(name='G7',pass_=all(x['same'] for x in alias),pairs=len(alias)))
 # Programmed transitions and state overlap; hysteresis branch descriptive.
 transitions=collections.Counter();coexist={}
 for z in g:
  for a,b in zip(z['mode'][:-1],z['mode'][1:]):
   if a!=b:transitions[a+'>'+b]+=1
  for h,n in zip(H,ENDS):
   c=coexist.setdefault(h,collections.Counter());m=z['mode'][n-1];c[m]+=1;c['mixed']+=z['labels']['mixed'][h];c['confined_chaos']+=z['labels']['confined_chaos'][h]
 hyst=[]
 for z in g:
  if z['route']=='HHH':
   bx=np.array(z['bias']);xx=np.array(z['physical'])[0];# near zero on each traversal
   u=abs(bx[:N//2]).argmin();v=N//2+abs(bx[N//2:]).argmin()
   hyst.append(dict(id=z['id'],bias_up=bx[u],bias_down=bx[v],x_up=xx[u],x_down=xx[v]))
 save(out/'summary.json',dict(scores=scores,gates=gates,null=null,aliases=alias,transition_counts=transitions,coexist=coexist,hysteresis=hyst))
 print('complete',len(preds),'models',flush=True)
if __name__=='__main__':main()
