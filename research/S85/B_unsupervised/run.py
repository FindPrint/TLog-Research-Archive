"""S85-B: unsupervised organization of 29 typed fields, held family transfer."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import numpy as np, json, gzip, hashlib, pathlib, sys, importlib.util, warnings
from concurrent.futures import ProcessPoolExecutor
from scipy.cluster.hierarchy import linkage,cut_tree
from scipy.spatial.distance import squareform
from scipy.stats import rankdata
from sklearn.metrics import silhouette_score,adjusted_rand_score
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
P=pathlib.Path(__file__).resolve().parent
MONO=P.parent/'shared/TLog_V3_3_0_Universel_Candidate.py'
SHA='84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3'
SCALES=(64,128,256); VIEWS=('raw','sensor','cadence')
DEV=('ar1','ar2','ma1','logistic','tent','doubling','threshold','hetero','sine_noise')
HELD=('ar3','arma','ma2','chebyshev','skewtent','tripling','cubic_noise','switch_noise','bilinear')
m=None
def load():
 global m
 if m is None:
  assert hashlib.sha256(MONO.read_bytes()).hexdigest()==SHA
  sp=importlib.util.spec_from_file_location('tlog85b',MONO);m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m;sp.loader.exec_module(m)
 return m
def data(f,r):
 x=np.zeros(1200);x[:3]=r.uniform(.15,.85,3);e=r.normal(size=len(x))
 for i in range(3,len(x)):
  a,b,c=x[i-1],x[i-2],x[i-3];z=e[i]
  if f=='ar1':v=.8*a+z
  elif f=='ar2':v=1.05*a-.43*b+z
  elif f=='ma1':v=z+.7*e[i-1]
  elif f=='ar3':v=.65*a-.2*b+.1*c+z
  elif f=='arma':v=.6*a+z-.5*e[i-1]
  elif f=='ma2':v=z+.65*e[i-1]-.4*e[i-2]
  elif f=='logistic':v=3.97*a*(1-a)
  elif f=='tent':v=1.98*min(a,1-a)
  elif f=='doubling':v=(2*a)%1 + 1e-12*np.sin(i) # avoid finite binary collapse; deterministic forcing disclosed
  elif f=='chebyshev':v=4*a*(1-a)
  elif f=='skewtent':v=a/.37 if a<.37 else (1-a)/.63
  elif f=='tripling':v=(3*a)%1
  elif f=='threshold':v=(.85 if a>0 else -.4)*a+z
  elif f=='hetero':v=.45*a+np.sqrt(.2+.3*a*a)*z
  elif f=='sine_noise':v=1.5*np.sin(a)+.6*z
  elif f=='cubic_noise':v=np.tanh(1.7*a-.2*b)+.45*z
  elif f=='switch_noise':v=(.7 if z>0 else -.65)*a+.7*z
  elif f=='bilinear':v=.3*a+.35*np.tanh(a)*z+z
  elif f=='rotation':v=(a+.618033988749895)%1
  else:raise ValueError(f)
  x[i]=v
 return x[-512:]
def simple(x):
 z=x-np.mean(x);sd=np.std(z);q=z/max(sd,1e-15);acf=lambda k:float(np.dot(q[:-k],q[k:])/len(q))
 p=np.abs(np.fft.rfft(q))**2
 return [float(np.mean(x)),float(sd),float(np.mean(q**3)),float(np.mean(q**4)),acf(1),acf(2),acf(4),float(np.sum(p[1:5])/max(1e-15,np.sum(p)))]
def generate(t):
 split,fi,rep=t;f=(DEV if split=='DEV' else HELD)[fi] if fi<9 else ('rotation','doubling' if split=='DEV' else 'tripling')[fi-9]
 r=np.random.default_rng((8502000 if split=='DEV' else 8503000)+100*fi+rep)
 x=data(f,r);rows=[]
 for n in SCALES:
  for view in VIEWS:
   y=x[-n:] if view!='cadence' else x[-2*n::2]
   if view=='sensor':y=np.arcsinh(y) if split=='HELD' else np.tanh(y)
   b=load().s57_qualified_battery(y,backend='f3',order='ordered_time',dt=2. if view=='cadence' else 1.,clock_provenance='regular_declared_synthetic')
   fields={k:{j:v.get(j) for j in ('value','status','kind','class','known_support','typed_contract')} for k,v in b['fields'].items()}
   assert len(fields)==29
   rows.append(dict(group=f'{split}:{fi}:{rep}',family=f,target=fi//3 if fi<9 else None,pair=fi-9 if fi>=9 else None,n=n,view=view,fields=fields,simple=simple(y)))
 return rows
def dump(path,obj):
 raw=json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False,default=lambda x:x.item() if isinstance(x,np.generic) else x.tolist()).encode()
 if str(path).endswith('.gz'):path.write_bytes(gzip.compress(raw,mtime=0))
 else:path.write_bytes(raw)
def read(path):
 return json.loads(gzip.decompress(path.read_bytes()) if str(path).endswith('.gz') else path.read_bytes())
def get(split):
 p=P/(split+'.json.gz')
 if p.exists():return read(p)
 tasks=[(split,i,j) for i in range(11) for j in range(10)]
 with ProcessPoolExecutor(max_workers=2) as e:rows=sum(e.map(generate,tasks),[])
 dump(p,rows);return rows
def valid(x):return type(x) in (float,int) and np.isfinite(x)
def matrix(rows,names,mask=False):
 X=np.array([[float(valid(row['fields'][k]['value']) or isinstance(row['fields'][k]['value'],str)) if mask else (float(row['fields'][k]['value']) if valid(row['fields'][k]['value']) else np.nan) for k in names] for row in rows])
 return X
def distance(X):
 d=np.ones((X.shape[1],)*2);np.fill_diagonal(d,0)
 for i in range(len(d)):
  for j in range(i):
   a,b=X[:,i],X[:,j];k=np.isfinite(a)&np.isfinite(b)
   if k.sum()>=30 and np.ptp(a[k])>0 and np.ptp(b[k])>0:
    d[i,j]=d[j,i]=1-abs(np.corrcoef(rankdata(a[k]),rankdata(b[k]))[0,1])
 return np.clip(d,0,1)
def cluster(d,k):
 return cut_tree(linkage(squareform(d,checks=False),method='average'),n_clusters=k).ravel().tolist()
def partition(groups,names):
 return [next(i for i,g in enumerate(groups) if n in g) for n in names]
def fit(rows):
 # selection deliberately excludes family/label, only array of measures
 ns=sorted(rows[0]['fields']);X=matrix(rows,ns);cat=ns.index('SpectralRegime')
 ix=[i for i in range(len(ns)) if i!=cat];d=distance(X[:,ix])
 scores={k:float(silhouette_score(d,cluster(d,k),metric='precomputed')) for k in range(3,9)}
 k=max(scores,key=lambda j:(scores[j],-j));lab=cluster(d,k);lab.insert(cat,k)
 h4=load().V25_BATTERY_CLASSES
 h8=[h4['C1'],h4['C2'],['SpectralBeta','SpectralR2','SpectralDimension','SpectralDimensionBruteInfo','SpectralRegime','Hurst','HurstRS_Raw'],list(h4['C3'])+['SampleEn','MultifractalDeltaAlpha','SingularityFmax'],['MaxLyapunov']]
 typed={}
 for i in ns:typed.setdefault(rows[0]['fields'][i]['typed_contract']['shared_source'],[]).append(i)
 parts={'cluster':lab,'H4':partition(list(h4.values()),ns),'H8_projection':partition(h8,ns),'typed':partition(list(typed.values()),ns),'all29':[0]*29,'each':list(range(29))}
 r=np.random.default_rng(8502999)
 for i in range(99):
  pr=np.asarray(lab)[ix].copy();r.shuffle(pr);pr=pr.tolist();pr.insert(cat,k);parts[f'placebo{i:02}']=pr
 ids=sorted({row['group'] for row in rows});idx={g:np.array([i for i,v in enumerate(rows) if v['group']==g]) for g in ids}
 ari=[]
 for _ in range(64):
  sel=np.concatenate([idx[g] for g in r.choice(ids,len(ids),replace=True)])
  ari.append(adjusted_rand_score(np.asarray(lab)[ix],cluster(distance(X[sel][:,ix]),k)))
 masks=matrix(rows,ns,True)
 output=dict(names=ns,parts=parts,k=k,silhouette=scores,dist=d,bootstrap_ari=ari,mask_ari=adjusted_rand_score(np.asarray(lab)[ix],cluster(distance(masks[:,ix]),k)),views={v:adjusted_rand_score(np.asarray(lab)[ix],cluster(distance(X[[j for j,x in enumerate(rows) if x['view']==v]][:,ix]),k)) for v in VIEWS})
 return output
def feature_fit(rows,names):
 out=[]
 for k in names:
  a=[r['fields'][k]['value'] for r in rows];xs=np.array([x for x in a if valid(x)])
  if k=='SpectralRegime':out.append(['cat',sorted(set(x for x in a if isinstance(x,str)))])
  else:
   med=float(np.median(xs)) if len(xs) else 0.;scale=float(np.subtract(*np.percentile(xs,[75,25]))) if len(xs) else 0.
   out.append(['num',med,scale if scale>max(1e-12,abs(med)*1e-12) else None])
 return out
def features(rows,names,trans):
 X=[];M=[];cols=[]
 for i,(k,t) in enumerate(zip(names,trans)):
  a=[r['fields'][k]['value'] for r in rows]
  if t[0]=='cat':
   for c in t[1]:X.append([float(x==c) for x in a]);cols.append(i)
   M.append([float(isinstance(x,str) and x in t[1]) for x in a])
  else:
   X.append([float(np.clip((x-t[1])/t[2],-8,8)) if valid(x) and t[2] else 0. for x in a]);cols.append(i)
   M.append([float(valid(x)) for x in a])
 return np.asarray(X).T,np.asarray(M).T,np.array(cols)
def weight(part,cols):
 p=np.array(part); counts=np.bincount(p,minlength=max(p)+1);w=1/np.sqrt(counts[p]);w*=np.sqrt(29/np.sum(w*w))
 return w[cols]/np.sqrt(np.bincount(cols,minlength=29)[cols])
def pred(train,test,fit,mode,part,target='target'):
 ns=fit['names'];tr=feature_fit(train,ns);X,M,c=features(train,ns,tr);Y,N,_=features(test,ns,tr)
 s=StandardScaler().fit([r['simple'] for r in train]);a=s.transform([r['simple'] for r in train]);b=s.transform([r['simple'] for r in test])
 if mode=='simple':pass
 elif mode=='mask':a,b=M,N
 elif mode=='value':a,b=X,Y
 else:
  w=weight(part,c);wm=weight(part,np.arange(29))
  a=np.c_[a,X*w,M*wm];b=np.c_[b,Y*w,N*wm]
 lab=lambda r:VIEWS.index(r['view']) if target=='instrument' else r[target]
 model=LogisticRegression(C=.3,max_iter=1200,random_state=0).fit(a,[lab(r) for r in train])
 p=model.predict_proba(b);truth=np.asarray([lab(r) for r in test])
 return np.sum((p-np.eye(3)[truth])**2,axis=1)
def evaluate(dev,held,f):
 names=f['names'];k=f['k'];ix=[i for i,n in enumerate(names) if n!='SpectralRegime'];lab=np.asarray(f['parts']['cluster'])[ix]
 H=matrix(held,names);d=distance(H[:,ix]);ari=adjusted_rand_score(lab,cluster(d,k));plas=[adjusted_rand_score(lab,np.asarray(p)[ix]) for n,p in f['parts'].items() if n.startswith('placebo')]
 d0=[r for r in dev if r['target'] is not None];h0=[r for r in held if r['target'] is not None]
 groups=sorted({r['group'] for r in h0});gg=np.array([r['group'] for r in h0])
 result={'held_ari':ari,'placebo_ari95':float(np.quantile(plas,.95)),'held_views':{v:adjusted_rand_score(lab,cluster(distance(H[[i for i,r in enumerate(held) if r['view']==v]][:,ix]),k)) for v in VIEWS},'orientation':{},'primary':{},'instrument':{},'geometry_pair':{}}
 ps={n:p for n,p in f['parts'].items() if not n.startswith('placebo')}
 for a in SCALES:
  tr=[r for r in d0 if r['n']==a]
  for b in SCALES:
   te=[r for r in h0 if r['n']==b];tg=np.array([r['group'] for r in te]);key=f'{a}->{b}';out={}
   for n,p in [('simple',None),('mask',None),('value',None)]+list(ps.items()):
    e=pred(tr,te,f,n,p);out[n]=float(e.mean())
    if a==b==128:result['primary'][n]=[float(e[tg==g].mean()) for g in groups]
   result['orientation'][key]=out
 tr=[r for r in d0 if r['n']==128];te=[r for r in h0 if r['n']==128]
 for n,p in f['parts'].items():
  if n.startswith('placebo'):
   e=pred(tr,te,f,n,p);result['primary'][n]=[float(e[np.array([r['group'] for r in te])==g].mean()) for g in groups]
 for n,p in [('simple',None),('mask',None),('value',None),('cluster',ps['cluster']),('all29',ps['all29'])]:
  result['instrument'][n]=float(pred(tr,te,f,n,p,'instrument').mean())
 for fam in ('rotation','tripling'):
  rs=[r for r in held if r['pair'] is not None and r['family']==fam and r['view']=='raw' and r['n']==256]
  result['geometry_pair'][fam]={k:[r['fields'][k]['value'] for r in rs] for k in ('LevinaBickel','TwoNN','MaxLyapunov')}
 result['groups']=groups;result['held_dist']=d
 # paired group bootstrap stratified by family, not window-wise
 rr=np.random.default_rng(8504000);v=np.asarray(result['primary']['cluster']);arr=np.asarray([np.concatenate([rr.choice(np.arange(j,j+10),10,True) for j in range(0,90,10)]) for _ in range(4000)])
 result['paired']={}
 for n in ('simple','all29','H4','H8_projection','typed','each'):
  delta=np.array(result['primary'][n])-v;z=delta[arr].mean(1)
  result['paired'][n]={'gain':delta.mean(),'ci':np.quantile(z,[.025,.975]),'conservative_ci':np.quantile(z,[.05/12,1-.05/12])}
 return result
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='dev':
  rows=get('DEV');f=fit(rows);dump(P/'fit.json',f)
 elif mode=='held':
  f=read(P/'fit.json');dev=read(P/'DEV.json.gz');held=get('HELD');dump(P/'result.json',evaluate(dev,held,f))
