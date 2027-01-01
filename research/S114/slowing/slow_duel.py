"""Post-reserve descriptive critical-slowing-down proxy comparator (not cross-spectral density)."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import math,json,sys,collections
from pathlib import Path
import numpy as np
from scipy.signal import welch
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H/'../root'));import duel as d
sys.path.insert(0,str(H/'../oxford'));import replicate as ox
s=d.s
def dump(n,a):s.dump(H/n,a)
def metrics(v,dt):
 v=np.asarray(v,float);m=float(np.mean(v));center=v-m
 out={}
 for branch,z in [('raw',center),('resid',center-np.dot(center,np.arange(len(v))-(len(v)-1)/2)/np.dot(np.arange(len(v))-(len(v)-1)/2,np.arange(len(v))-(len(v)-1)/2)*(np.arange(len(v))-(len(v)-1)/2))]:
  p=branch+':';scale=max(float(np.max(np.abs(v))),1e-300);sd=float(np.std(z))
  valid=sd>32*math.ulp(scale)
  out[p+'variance']=sd*sd if valid else None;out[p+'log_variance']=2*math.log(sd) if valid else None
  for lag in (1,2,4,8,16,32):out[p+f'ac{lag}']=s.corr(z[lag:],z[:-lag]) if valid else None
  if not valid:
   out.update({p+k:None for k in ('acf_positive_sum','ar1','return_rate','low_fraction')});continue
  z0=z[:-1];z1=z[1:];a=z0-z0.mean();b=z1-z1.mean();den=float(np.dot(a,a))
  phi=float(np.dot(a,b)/den) if den>0 else None
  out[p+'ar1']=phi
  out[p+'return_rate']=-math.log(phi)/dt if phi is not None and 0<phi<1 and 1-phi>32*math.ulp(1.) else None
  total=0.
  for j in range(1,33):
   rho=s.corr(z[j:],z[:-j])
   if rho is None or rho<=0:break
   total+=rho
  out[p+'acf_positive_sum']=1+2*total
  f,px=welch(z,fs=1/dt,window='hann',nperseg=64,noverlap=32,detrend='constant',scaling='density')
  mass=float(px[f>0].sum());out[p+'low_fraction']=float(px[(f>0)&(f<=f[-1]/8)].sum()/mass) if mass>0 else None
 return out
def nasa():
 a=s.load();m={tuple(x['key']):x for x in s.read(d.S113/'measurements.json.gz')};rows=[]
 slow={}
 for c,t in sorted(m):
  x=a[c,t]['x'];o={}
  for ch in s.CH:
   for n in s.N:
    for k,v in metrics(x[ch][4500-n:4500],.004).items():o[f'{ch}:{n}:{k}']=v
  slow[c,t]=o
 for k in s.pairs(a):
  c,t=k;r=s.feats(k,a,m);r['recipe']=tuple(a[k][k1] for k1 in ('DOC','feed','material'))
  cur=slow[k];past=slow.get((c,t-1),{})
  r['slow']=cur|{key+':delta':s.diff(val,past.get(key)) for key,val in cur.items()}
  rows.append(r)
 groups=[(q,[r for r in rows if r['recipe']!=q],[r for r in rows if r['recipe']==q]) for q in sorted({r['recipe'] for r in rows})]
 return groups,192,(4,8,16,32)
def oxford():
 a,q,t=ox.load();m={tuple(x['key']):x for x in ox.read('measurements.json.gz')};rows=[];slow={}
 for c,t in sorted(m):
  x=a[c,t]['x'];o={}
  for ch in ox.CH:
   for n in ox.N:
    for k,v in metrics(x[ch][-n:],1.).items():o[f'{ch}:{n}:{k}']=v
  slow[c,t]=o
 for k in ox.pairs(a):
  c,t=k;r=ox.features(k,a,m);cur=slow[k];past=slow.get((c,t-100),{})
  r['slow']=cur|{key+':delta':s.diff(val,past.get(key)) for key,val in cur.items()}
  rows.append(r)
 return [('held_cells_5_8',[r for r in rows if r['key'][0]<=4],[r for r in rows if r['key'][0]>4])],64,(4,8,16)
def run(source):
 groups,cap,K=source();folds=[];checks=0
 def ck(v):
  nonlocal checks
  assert bool(v);checks+=1
 for recipe,tr,te in groups:
  ck(not set(r['key'][0] for r in tr)&set(r['key'][0] for r in te))
  C,D,_,_=d.encode(tr,te,'ctx');X,Y,names,drop=d.encode(tr,te,'slow');w=d.weights(tr);res=d.context_oof(tr);y=np.array([r['y'] for r in tr]);keys=[r['key'] for r in te]
  assert len(names)>=cap
  f={'group':recipe,'keys':keys,'y':[r['y'] for r in te],'pool':len(names),'drop':drop,'pred':{},'selected':{}}
  for seed in d.SEEDS:
   menu=d.rankmenu(names,seed,cap,'CSD-SLOW');ck(len(menu)==len(set(menu))==cap);ix=d.choose(X,names,menu,res,w,max(K))
   for k in K:
    col=ix[:k];label=f'{seed}/K{k}';f['selected'][label]=[names[i] for i in col];ck(len(col)==len(set(col))==k)
    xx=np.column_stack((C,X[:,col]));yy=np.column_stack((D,Y[:,col]))
    for name in d.MODEL:
     p=d.model(name).fit(xx,y,sample_weight=w).predict(yy);ck(np.isfinite(p).all());f['pred'][label+'/'+name]=p.tolist()
  mut=[dict(r,y=r['y']+1000) for r in te];ck(np.array_equal(d.encode(tr,mut,'slow')[1],Y));folds.append(f)
 labels=sorted(folds[0]['pred']);scores={}
 for n in labels:
  a=collections.defaultdict(list)
  for f in folds:
   for (c,t),y,p in zip(f['keys'],f['y'],f['pred'][n]):a[c].append(abs(y-p))
  v=[float(np.mean(a[c])) for c in sorted(a)];scores[n]={'mae_group':float(np.mean(v)),'by_group':v}
 summary={}
 for k in K:
  for name in d.MODEL:
   a=np.array([scores[f'{seed}/K{k}/{name}']['by_group'] for seed in d.SEEDS])
   summary[f'K{k}/{name}']={'mae_group':float(a.mean()),'seed_mae':a.mean(axis=1).tolist(),'by_group':a.mean(axis=0).tolist()}
 return {'cap':cap,'folds':len(folds),'pairs':sum(len(f['keys']) for f in folds),'pool_columns':[f['pool'] for f in folds],'checks':checks,'scores':scores,'summary':summary},folds
def main():
 a,pa=run(nasa);b,pb=run(oxford)
 result={'status':'POST_RESERVE_EXPLORATORY_PROXY_ONLY','CSD_SPECTRAL_distinct':True,'physical_slowing_demonstrated':False,'NASA':a,'Oxford':b}
 dump('results.json',result);dump('folds.json.gz',{'NASA':pa,'Oxford':pb})
 print(json.dumps({k:result[k]['summary'] for k in ('NASA','Oxford')},indent=2))
if __name__=='__main__':main()
