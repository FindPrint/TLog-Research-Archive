"""S113 post-reserve exploratory supplement motivated by user: cross spectral density."""
import study as s
from scipy.signal import csd,welch
import numpy as np
import itertools, math, json, collections
from sklearn.linear_model import Ridge
from sklearn.ensemble import ExtraTreesRegressor
H=s.HERE
B=(0,15.625,31.25,62.5,125.0)
CHECKS=0
def ck(x):
 global CHECKS
 assert bool(x);CHECKS+=1
def csd_fields(x,y):
 opts=dict(fs=250,window='hann',nperseg=64,noverlap=32,detrend='constant',scaling='density')
 f,p=csd(x,y,**opts); _,q=csd(y,x,**opts);_,a=welch(x,**opts);_,b=welch(y,**opts)
 ck(np.allclose(p,np.conj(q),rtol=1e-13,atol=1e-20));out={}
 for i,(lo,hi) in enumerate(zip(B,B[1:])):
  keep=(f>=lo)&((f<hi) if i<3 else (f<=hi))
  cross=p[keep];u=a[keep];v=b[keep];den=float(np.sqrt(u.sum()*v.sum()));val=complex(cross.sum())
  good=(u>0)&(v>0);ratio=val/den if den>0 else None
  coh=float(np.mean(np.abs(cross[good])**2/(u[good]*v[good]))) if np.any(good) else None
  power=float(np.sum(np.abs(cross))*(f[1]-f[0]))
  ck(ratio is None or abs(ratio)<=1+1e-12);ck(coh is None or 0<=coh<=1+1e-12)
  out[f'{i}:real']=float(ratio.real) if ratio is not None else None
  out[f'{i}:imag']=float(ratio.imag) if ratio is not None else None
  out[f'{i}:mod']=float(abs(ratio)) if ratio is not None else None
  out[f'{i}:coh']=coh
  out[f'{i}:logcross']=math.log(power) if power>0 else None
 return out
def c_features(row):
 out={}
 for n in s.N:
  for x,y in itertools.combinations(s.CH,2):
   for k,v in csd_fields(row['x'][x][4500-n:4500],row['x'][y][4500-n:4500]).items():out[f'CSD:{x}:{y}:{n}:{k}']=v
 return out
def main():
 data=s.load();m={tuple(r['key']):r for r in s.read(H/'measurements.json.gz')};r=s.read(H/'results.json')
 rows=[s.feats(k,data,m) for k in s.pairs(data)];cf={k:c_features(data[k]) for k in sorted(m)}
 modes=['CSD','FULL_CSD','SIGN_CSD']
 for row in rows:
  c,t=row['key'];cur=cf[c,t];bef=cf.get((c,t-1),{})
  row['csd']=cur|{k+':delta':s.diff(v,bef.get(k)) for k,v in cur.items()}
 original=s.cols
 def columns(rows,mode):
  if mode=='CSD':return [r['base']|r['csd'] for r in rows]
  if mode=='FULL_CSD':return [r['base']|r['full']|r['csd'] for r in rows]
  if mode=='SIGN_CSD':return [r['base']|r['full']|r['sign']|r['csd'] for r in rows]
  return original(rows,mode)
 s.cols=columns
 d=[x for x in rows if x['key'][0]<=8];h=[x for x in rows if x['key'][0]>8]
 y=np.array([x['y'] for x in d]);z=np.array([x['y'] for x in h]);g=np.array([x['key'][0] for x in h]);gs=np.unique(g)
 w=np.array([1/sum(q['key'][0]==x['key'][0] for q in d) for x in d]);w*=len(d)/sum(w)
 models={'Ridge':lambda:Ridge(alpha=10),'ExtraTrees':lambda:ExtraTreesRegressor(n_estimators=200,min_samples_leaf=3,max_features=.5,random_state=113,n_jobs=1)}
 ix=np.random.default_rng(113).integers(0,len(gs),size=(20000,len(gs)))
 out={'status':'POST_HELD_EXPLORATORY','groups':gs.tolist(),'csd_batteries':len(m)*3*15,'csd_features_per_cut':len(next(iter(cf.values()))),'comparisons':{},'reference4_demonstrated':False}
 for mode in modes:
  X,Y,drop=s.matrix(d,h,mode)
  for name,f in models.items():
   mod=f();mod.fit(X,y,sample_weight=w);p=mod.predict(Y);ck(len(p)==len(z) and np.all(np.isfinite(p)))
   l=np.array([np.mean(np.abs(p-z)[g==j]) for j in gs]);base=np.array(r['models'][name+'_BASE']['group_mae']);full=np.array(r['models'][name+'_FULL']['group_mae'])
   def comp(ref):
    delta=ref-l
    return dict(relative_gain=float(delta.mean()/ref.mean()),ci_97_5_descriptive=np.quantile(delta[ix].mean(axis=1),[.0125,.9875]).tolist(),improved_groups=int(sum(delta>0)))
   out['comparisons'][name+'_'+mode]=dict(mae=float(l.mean()),group_mae=l.tolist(),columns=X.shape[1],vs_base=comp(base),vs_29=comp(full))
 out['assertions']=CHECKS
 s.dump(H/'csd_results.json',out);print(json.dumps(out,indent=2))
if __name__=='__main__':main()
