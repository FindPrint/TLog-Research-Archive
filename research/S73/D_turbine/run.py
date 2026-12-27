import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse, pathlib, hashlib, zipfile, io, json, sys, warnings
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.ensemble import ExtraTreesRegressor
from concurrent.futures import ProcessPoolExecutor
from functools import partial
SRC='e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc'
RAW='9a5b3fa76e24076c914b73378467539a550641e280015f5e2e88510b493f530f'
P=pathlib.Path(__file__).resolve().parent
DEV=[1,9,20,21,23,24]; HELD=[4,22]; CUTS=[960,1920,2880,3840,4800,5760]; WIDTHS=[256,512,768]; HS=[16,64,128]; ARMS=['P256','PV128']
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True,allow_nan=False,separators=(',',':'))+'\n')
def loadmono(path):
 import importlib.util
 assert sha(pathlib.Path(path).read_bytes())==SRC
 spec=importlib.util.spec_from_file_location('tlog73',path); m=importlib.util.module_from_spec(spec);sys.modules['tlog73']=m;spec.loader.exec_module(m);return m
def raw(i,archive):
 outer=pathlib.Path(archive).read_bytes();assert sha(outer)==RAW
 s='train' if i in DEV else 'test';assert i in DEV+HELD
 with zipfile.ZipFile(io.BytesIO(outer)) as o:
  with zipfile.ZipFile(io.BytesIO(o.read(s+'.zip'))) as z:
   b=z.read(f'{s}/ex_{i}.csv')
 df=pd.read_csv(io.BytesIO(b));assert list(df)==['time','input_voltage','el_power']
 a=df[['time','el_power','input_voltage']].to_numpy(float); assert len(a)>=CUTS[-1]+max(HS) and np.isfinite(a).all() and np.all(np.diff(a[:,0])>0)
 return a,sha(b)
def simp(x):
 sd=x.std(); z=x-x.mean(); den=(z*z).sum()
 return [x[0],x[-1],x.mean(),sd,np.median(x),*np.quantile(x,[.1,.9]),x[:len(x)//4].mean(),x[-len(x)//4:].mean(),np.sqrt(np.mean(np.diff(x)**2)),np.dot(np.linspace(-1,1,len(x)),z)/np.dot(np.linspace(-1,1,len(x)),np.linspace(-1,1,len(x))),np.dot(z[1:],z[:-1])/den if den else 0.]
def extract(i,archive,mono):
 m=loadmono(mono);a,h=raw(i,archive);rows=[]
 for c in CUTS:
  for w in WIDTHS:
   for arm in ARMS:
    n=256 if arm=='P256' else 128
    idx=np.rint(np.linspace(c-w,c-1,n)).astype(int);assert len(set(idx))==n and idx[-1]<c and idx[0]==c-w
    chans=['P'] if arm=='P256' else ['P','V']; assert n*len(chans)==256
    x={ch:a[idx,1 if ch=='P' else 2] for ch in chans}
    q={ch:m.s57_qualified_battery(v,backend='f3',order='ordered_time',clock_provenance='UCI994 actual irregular timestamps, no constant dt imposed') for ch,v in x.items()}
    assert all(len(v['fields'])==29 for v in q.values())
    rows.append(dict(i=i,c=c,w=w,arm=arm,indices=idx.tolist(),start=float(a[idx[0],0]),end=float(a[idx[-1],0]),cadence_min=float(np.diff(a[idx,0]).min()),cadence_max=float(np.diff(a[idx,0]).max()),horizon_seconds={str(h):float(a[c+h-1,0]-a[c-1,0]) for h in HS},targets={str(h):float(a[c:c+h,1].mean()) for h in HS},persistence=float(x['P'][-16:].mean()),simple={ch:list(map(float,simp(v))) for ch,v in x.items()},qualified=q))
 return dict(i=i,raw_SHA=h,length=len(a),native_cadence_min=float(np.diff(a[:,0]).min()),native_cadence_max=float(np.diff(a[:,0]).max()),rows=rows)
def features(r,kind):
 out={}
 for ch,vals in r['simple'].items():
  out.update({f'{ch}/S{k}':v for k,v in enumerate(vals)})
 if kind!='S':
  for ch,qual in r['qualified'].items():
   for name,f in qual['fields'].items():
    if kind=='C4' and f['class']!='C4' or kind=='C123' and f['class']=='C4':continue
    v=f['value'];key=f'{ch}/{name}'
    if f['kind']=='categorical':out[key]=v if f['status']=='AVAILABLE_CATEGORY' else None
    else:out[key]=v if f['status'] in ['AVAILABLE_POINT','AVAILABLE_ZERO'] else None
 return out
def fit_prep(fs):
 out={}
 for k in sorted(fs[0]):
  vals=[f[k] for f in fs if f[k] is not None]
  if k.endswith('/SpectralRegime'):
   out[k]={'cat':sorted(set(vals))};continue
  vals=np.array(vals,float)
  if len(vals):
   med=float(np.median(vals));q=np.quantile(vals,[.25,.75]);s=float(q[1]-q[0]);floor=max(1e-12,1e-12*float(np.abs(vals).max()))
  else:med=s=0.;floor=1e-12
  out[k]={'med':med,'scale':s if s>floor else 0.}
 return out
def matrix(fs,pre):
 xs=[]
 for f in fs:
  v=[]
  for k,p in pre.items():
   x=f[k]
   if 'cat' in p:v.extend([float(x==c) for c in p['cat']]+[float(x is None),float(x is not None and x not in p['cat'])])
   else:v.extend([0. if x is None or not p['scale'] else float(np.clip((x-p['med'])/p['scale'],-8,8)),float(x is None)])
  xs.append(v)
 return np.array(xs)
def fit(rows):
 fits={}
 for w in WIDTHS:
  for arm in ARMS:
   rr=[r for r in rows if r['w']==w and r['arm']==arm]
   for h in HS:
    y=np.array([r['targets'][str(h)] for r in rr])
    for kind in ['S','ALL','C4','C123']:
     f=[features(r,kind) for r in rr];p=fit_prep(f); X=matrix(f,p)
     for model in ['Ridge','ET']:
      est=Ridge(alpha=10,solver='svd') if model=='Ridge' else ExtraTreesRegressor(n_estimators=128,min_samples_leaf=4,max_features=.8,random_state=7304001,n_jobs=1)
      est.fit(X,y)
      formula={'coef':est.coef_.tolist(),'intercept':float(est.intercept_)} if model=='Ridge' else {'trees':[dict(left=t.tree_.children_left.tolist(),right=t.tree_.children_right.tolist(),f=t.tree_.feature.tolist(),threshold=t.tree_.threshold.tolist(),value=t.tree_.value.ravel().tolist()) for t in est.estimators_]}
      fitobj=dict(pre=p,formula=formula)
      pred=predict(f,fitobj,model);assert np.max(np.abs(pred-est.predict(X)))<1e-9
      fits[f'{w}/{arm}/{h}/{kind}/{model}']=fitobj
 return fits
def predict(fs,fit,model):
 X=matrix(fs,fit['pre']);p=fit['formula']
 if model=='Ridge':return X@np.array(p['coef'])+p['intercept']
 X=X.astype(np.float32)
 def pred(x,t):
  j=0
  while t['left'][j]!=-1:j=t['left'][j] if x[t['f'][j]]<=t['threshold'][j] else t['right'][j]
  return t['value'][j]
 return np.mean([[pred(x,t) for x in X] for t in p['trees']],axis=0)
def evaluate(rows,fits):
 preds=[];scores={}
 for k,f in fits.items():
  w,a,h,b,model=k.split('/');w=int(w);h=int(h)
  rr=[r for r in rows if r['w']==w and r['arm']==a];p=predict([features(r,b) for r in rr],f,model)
  for r,v in zip(rr,p):preds.append(dict(key=k,i=r['i'],c=r['c'],target=r['targets'][str(h)],pred=float(v)))
  if b=='S' and model=='Ridge':
   for r in rr:preds.append(dict(key=f'{w}/{a}/{h}/S/Persistence',i=r['i'],c=r['c'],target=r['targets'][str(h)],pred=r['persistence']))
 for k in sorted(set(r['key'] for r in preds)):
  groups={}
  for i in HELD:
   e=np.array([r['pred']-r['target'] for r in preds if r['key']==k and r['i']==i]);assert len(e)==len(CUTS)
   groups[str(i)]={'mae':float(np.abs(e).mean()),'rmse':float(np.sqrt((e*e).mean()))}
  groups['mean_mae']=float(np.mean([g['mae'] for g in groups.values()]));scores[k]=groups
 return preds,scores
def main():
 ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['DEV','HELD']);ap.add_argument('--mono',required=True);ap.add_argument('--archive',default=str(P/'input/turbine.zip'));ap.add_argument('--out',required=True);ap.add_argument('--fit');ap.add_argument('--workers',type=int,default=1);a=ap.parse_args();d=pathlib.Path(a.out);d.mkdir(parents=True,exist_ok=True)
 ids=DEV if a.stage=='DEV' else HELD
 if a.stage=='HELD':assert a.fit and pathlib.Path(a.fit).is_file()
 fun=partial(extract,archive=a.archive,mono=a.mono)
 with ProcessPoolExecutor(max_workers=a.workers) as ex:r=list(ex.map(fun,ids))
 rows=[z for g in r for z in g['rows']];dump(d/'EXTRACTION.json',r)
 if a.stage=='DEV':dump(d/'FIT.json',fit(rows))
 else:
  f=json.loads(pathlib.Path(a.fit).read_text());p,s=evaluate(rows,f);dump(d/'PREDICTIONS.json',p);dump(d/'SCORES.json',s)
if __name__=='__main__':main()
