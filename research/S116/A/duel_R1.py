"""S116-A: paired log-observation aliases and independent calibrated fluxes."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import argparse,collections,gzip,hashlib,itertools,json,math,sys,warnings
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
H=Path(__file__).resolve().parent
CORE=Path(os.environ.get('TLOG_V350',H/'../../s110/D/R1/TLog_V3_5_0_Universel_Candidate.py')).resolve()
assert hashlib.sha256(CORE.read_bytes()).hexdigest()=='8c5293e6cbb758c1d6ed498fdcf310a94547f7009aaaf76e4727dd33066673be'
sys.path.insert(0,str(CORE.parent));import TLog_V3_5_0_Universel_Candidate as core
FIELDS=tuple(core.V25_BATTERY_NAMES);REG=core.h8_registry()['fields'];assert len(FIELDS)==29 and set(FIELDS)==set(REG)
N=(128,256,512);CH=('A','B','C','W');ARMS=('PHYS','FILTER','TRANSPORT','SHAM')
def dump(path,x):
 raw=(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
 path.write_bytes(gzip.compress(raw,mtime=0) if path.suffix=='.gz' else raw)
def numeric(v):return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)
def fit(x,y):
 X=np.column_stack((np.ones(len(x)),x));return np.linalg.lstsq(X,y,rcond=None)[0]
def desc(t,v):
 lag=np.corrcoef(v[:-1],v[1:])[0,1]
 co=np.linalg.lstsq(np.column_stack((np.ones(len(t)),t,np.log(t))),v,rcond=None)[0]
 return {'range':float(np.ptp(v)),'mean':float(np.mean(v)),'var':float(np.var(v)),'lag1':float(lag),'slope_t':float(fit(t,v)[1]),'slope_logt':float(fit(np.log(t),v)[1]),'joint_t':float(co[1]),'joint_logt':float(co[2]),'intercept':float(co[0])}
def battery(v):
 with warnings.catch_warnings():
  warnings.simplefilter('ignore')
  r=core.s57_qualified_battery(v,backend='f3',order='ordered_time',dt=.125,clock_provenance='synthetic declared clock')
 out={}
 for n,f in r['fields'].items():
  z=f['value'];out[n]={'v':z,'status':f['status'],'class':REG[n]['h8_class']}
 assert set(out)==set(FIELDS)
 return out
def work(task):
 sp,i=task;rng=np.random.default_rng((1160100 if sp==0 else 1161100)+i)
 D=1+i%10;a=((1.,1.5,2.) if sp==0 else (.75,1.25,1.75,2.))[(i//10+i)% (3 if sp==0 else 4)]
 l=float(rng.uniform(.015,.055));k=float(rng.uniform(.5,2));t=1+np.arange(512)*.125;q=D/a
 err=.025 if sp==0 else .04
 e0=rng.normal(0,err,(4,512));e1=rng.normal(0,err,(4,512));off=rng.normal(0,.2,(4,1))
 def obs(apparent,actual,kap,e):
  return np.array([-q*np.log(t)-apparent*(t-1),-apparent*(t-1),-actual*(t-1),(math.log(kap)+np.log(t))/a])+e+off
 x0=obs(l,l,k,e0);phys=obs(l/4,l/4,k,e1);filt=obs(l/4,l,k,e1);tr=obs(l,l,4*k,e1);sh=obs(l,l,k,e1);xs=dict(zip(ARMS,(phys,filt,tr,sh)))
 assert np.array_equal(phys[:2],filt[:2]) and np.array_equal(tr[:3],sh[:3])
 assert np.array_equal(phys[3],filt[3]) and not np.array_equal(phys[2],filt[2]) and not np.array_equal(tr[3],sh[3])
 out={'split':sp,'i':i,'D':D,'alpha':a,'lambda0':l,'kappa':k,'scales':{},'unique':0,'checks':4}
 for n in N:
  cache={}
  def calc(v):
   v=v[:n];key=hashlib.sha256(v.astype('<f8').tobytes()).hexdigest()
   if key not in cache:cache[key]=dict(desc=desc(t[:n],v),fields=battery(v))
   return cache[key]
  base={c:calc(x0[j]) for j,c in enumerate(CH)}
  end={arm:{c:calc(x[j]) for j,c in enumerate(CH)} for arm,x in xs.items()}
  out['unique']+=len(cache)
  assert end['PHYS']['A']==end['FILTER']['A'] and end['PHYS']['B']==end['FILTER']['B']
  assert all(end['TRANSPORT'][c]==end['SHAM'][c] for c in CH[:3]);out['checks']+=5
  dims={}
  for arm,x in xs.items():
   ts=t[:n];ln=np.log(ts);z=x[:,:n]
   qhat=-fit(ln,z[0]-z[1])[1];inv_a=fit(ln,z[3])[1];lhat=-fit(ts,z[2])[1]
   # independent comparison ignoring damping vs matched same-sensor cancellation
   Dhat=None if inv_a<=0 else float(qhat/inv_a)
   Dnaive=None if inv_a<=0 else float(-fit(ln,z[0])[1]/inv_a)
   # if physical rate from independent meter is used to correct local sensor, FILTER remains confounded
   D_ind=None if inv_a<=0 else float(-fit(ln,z[0]+lhat*(ts-1))[1]/inv_a)
   # differential local log bias identical to alternate q; gain-free width intercept difference uses known held offsets.
   differential=z[0]+.2*ln
   Ddiff=None if inv_a<=0 else float(-fit(ln,differential-z[1])[1]/inv_a)
   dims[arm]=dict(Dhat=Dhat,naive=Dnaive,independent_lambda=D_ind,differential_bias=Ddiff,lambda_est=float(lhat),a_est=None if inv_a<=0 else float(1/inv_a))
  out['scales'][str(n)]=dict(base=base,end=end,dimension=dims)
 return out
def resolved_delta(a,b):
 delta=float(b-a)
 floor=32*math.ulp(max(abs(float(a)),abs(float(b)),1e-300))
 return 0. if abs(delta)<=floor else delta
def features(r,n,arm,channels,kind,fam=None):
 s=r['scales'][str(n)];d={}
 for c in channels:
  pre=s['base'][c];post=s['end'][arm][c]
  if kind!='29':
   kk=('range','var','lag1') if kind in ('CLASSICAL','CLASSICAL29') else tuple(pre['desc'])
   for k in kk:
    a,b=pre['desc'][k],post['desc'][k]
    d[c+':DESC:'+k]=resolved_delta(a,b)
  if kind in ('29','BASE29','CLASSICAL29'):
   for f in FIELDS:
    a,b=pre['fields'][f],post['fields'][f];cl=a['class']
    if fam is not None and cl not in fam:continue
    va,vb=a['v'],b['v'];key=c+':'+f
    if numeric(va) and numeric(vb):
     d[key]=resolved_delta(va,vb)
    elif isinstance(va,str) and isinstance(vb,str):
     d[key+':transition:'+va+'>'+vb]=1.
    d[key+':available0']=float(numeric(va) or isinstance(va,str))
    d[key+':available1']=float(numeric(vb) or isinstance(vb,str))
 return d
def transform(dev,held):
 keys=sorted(set().union(*(x.keys() for x in dev)))
 X=np.array([[x.get(k, np.nan) for k in keys] for x in dev]);Y=np.array([[x.get(k,np.nan) for k in keys] for x in held])
 def trans(A,med,scale):
  return np.where(np.isfinite(A),np.clip((A-med)/scale,-8,8),0.)
 med=np.nanmedian(X,axis=0);lo,hi=np.nanpercentile(X,[25,75],axis=0);scale=hi-lo
 maxabs=np.nanmax(np.abs(X),axis=0);ok=np.isfinite(scale)&(scale>32*np.spacing(np.maximum(maxabs,1e-300)))
 # one-hot masks/categories may have IQR zero but genuine binary variation; preserve.
 for j,k in enumerate(keys):
  if (':available' in k or ':transition:' in k):
   if ':transition:' in k:
    X[:,j]=np.nan_to_num(X[:,j],nan=0.);Y[:,j]=np.nan_to_num(Y[:,j],nan=0.)
   if np.nanmax(X[:,j])>np.nanmin(X[:,j]):ok[j]=True;scale[j]=1.;med[j]=0.
 if not np.any(ok):return np.zeros((len(dev),1)),np.zeros((len(held),1)),0
 return trans(X[:,ok],med[ok],scale[ok]),trans(Y[:,ok],med[ok],scale[ok]),int(ok.sum())
def score(dev,held,n,arms,channels,kind,fam):
 a=[features(r,n,x,channels,kind,fam) for r in dev for x in arms]
 b=[features(r,n,x,channels,kind,fam) for r in held for x in arms]
 X,Y,d=transform(a,b);yy=np.tile([1,0],len(dev));yt=np.tile([1,0],len(held));out={}
 for name,model in [('LR',LogisticRegression(C=1,max_iter=1000,random_state=116)),('ET',ExtraTreesClassifier(n_estimators=100,min_samples_leaf=3,random_state=116,n_jobs=1))]:
  pred=model.fit(X,yy).predict_proba(Y)[:,1];err=((pred-yt)**2).reshape(-1,2).mean(axis=1)
  out[name]=dict(brier=float(err.mean()),errors=err.tolist(),features=d)
 return out
def main():
 pp=argparse.ArgumentParser();pp.add_argument('--jobs',type=int,default=5);pp.add_argument('--suffix',default='');pp.add_argument('--reuse',action='store_true');o=pp.parse_args()
 fname=H/('measurements'+o.suffix+'.json.gz')
 if o.reuse:rows=json.loads(gzip.decompress((H/'measurements.json.gz').read_bytes()))
 else:
  with ProcessPoolExecutor(max_workers=o.jobs) as ex:
   rows=[]
   for i,r in enumerate(ex.map(work,[(s,i) for s in (0,1) for i in range(32)])):
    rows.append(r)
    if (i+1)%8==0: print('worlds',i+1,'/64',flush=True)
  dump(fname,rows)
 dev=[r for r in rows if r['split']==0];held=[r for r in rows if r['split']==1]
 fam=sorted({REG[k]['h8_class'] for k in FIELDS});assert len(fam)==4
 result={'groups_dev':len(dev),'groups_held':len(held),'requests':len(rows)*len(N)*20,'unique':sum(r['unique'] for r in rows),'checks':sum(r['checks'] for r in rows),'dimensions':{},'fields':[],'models':{},'gates':[],'reference4_universal':False,'real_validation':False,'model_changed':False}
 for n in N:
  d={}
  for arm in ARMS:
   d[arm]={}
   for field in ('Dhat','naive','independent_lambda','differential_bias'):
    ae=[abs(r['scales'][str(n)]['dimension'][arm][field]-r['D']) for r in held if r['scales'][str(n)]['dimension'][arm][field] is not None]
    d[arm][field]=dict(count=len(ae),mae=float(np.mean(ae)),median=float(np.median(ae)),max=float(max(ae)))
  result['dimensions'][str(n)]=d
  for c in CH:
   for f in FIELDS:
    # signed local contrasts without averaging anchors; categorical counts kept separate
    a=[[] for _ in ARMS]
    for r in held:
     base=r['scales'][str(n)]['base'][c]['fields'][f]['v']
     for j,arm in enumerate(ARMS):
      v=r['scales'][str(n)]['end'][arm][c]['fields'][f]['v']
      if numeric(base) and numeric(v):a[j].append(float(v-base))
    result['fields'].append(dict(n=n,channel=c,field=f,cl=REG[f]['h8_class'],counts={k:dict(n=len(v),up=sum(z>0 for z in v),down=sum(z<0 for z in v),zero=sum(z==0 for z in v)) for k,v in zip(ARMS,a)}))
  for task,arms in [('PHYS_FILTER',('PHYS','FILTER')),('TRANSPORT_SHAM',('TRANSPORT','SHAM'))]:
   for channels in [('A','B'),CH]:
    opts=[('CLASSICAL','CLASSICAL',None),('BASE','BASE',None),('BASE29','BASE29',None),('CLASSICAL29','CLASSICAL29',None),('29','29',None)]
    if channels==CH and n==512:opts += [(f'ONLY_{f}','BASE29',[f]) for f in fam]+[(f'WITHOUT_{f}','BASE29',[g for g in fam if g!=f]) for f in fam]
    key=f'{n}:{task}:'+''.join(channels);o2={}
    for name,k,ff in opts:o2[name]=score(dev,held,n,arms,channels,k,ff)
    if channels==('A','B'):
     for x in o2.values():
      for z in x.values():assert z['brier']>=.25-1e-12;result['checks']+=1
    else:
     # paired bootstrap of per-group improvements (descriptive)
     for model in ('LR','ET'):
      v=np.array(o2['BASE'][model]['errors'])-np.array(o2['BASE29'][model]['errors'])
      rng=np.random.default_rng(116991+n);z=v[rng.integers(0,len(v),(2000,len(v)))].mean(axis=1);ci=np.quantile(z,[.025,.975]);base=o2['BASE'][model]['brier'];gain=float(v.mean()/base) if base else None
      result['gates'].append(dict(n=n,task=task,model=model,gain=gain,ci=ci.tolist(),pass_gate=bool(gain is not None and gain>=.05 and ci[0]>0)))
    for x in o2.values():
     for v in x.values():v.pop('errors')
    result['models'][key]=o2
  print('scored',n,flush=True)
 result['primary_pass']=sum(x['pass_gate'] for x in result['gates'] if x['n']==512)
 dump(H/('results'+o.suffix+'.json'),result)
 print({k:v for k,v in result.items() if k not in ('fields','models','dimensions','gates')},flush=True)
if __name__=='__main__':main()
