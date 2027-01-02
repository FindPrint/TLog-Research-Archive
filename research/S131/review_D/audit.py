"""Cross-audit S131-D from lawful locally held source; only aggregate output."""
import hashlib,json,math
from pathlib import Path
from collections import defaultdict
import numpy as np,h5py
from sklearn.linear_model import Ridge
from sklearn.ensemble import ExtraTreesRegressor
root=Path(__file__).resolve().parent.parent.parent;D=root/'D';pub=D/'public';priv=D/'private'
detail=json.loads((priv/'detail.json').read_text());out=json.loads((pub/'results.json').read_text())
rows=detail['rows'];assertions=0
def ck(v):
 global assertions
 assert v
 assertions+=1
def near(x,y):ck(math.isclose(x,y,rel_tol=1e-9,abs_tol=1e-10))
def power(x):
 n=len(x);w=(1-np.cos(2*np.pi*np.arange(n)/n))/2
 v=np.fft.rfft(w*(x-np.mean(x)));p=2*abs(v)**2/(w.sum()**2)
 f=np.fft.rfftfreq(n,.1)
 return np.log(p[(f>=.2)&(f<=.4)].sum())
for d in json.loads((pub/'source_digests.json').read_text()):
 p=priv/'data'/f"{d['index']:02}.nwb"
 ck(p.stat().st_size==d['size']);ck(hashlib.sha256(p.read_bytes()).hexdigest()==d['sha256'])
for r in rows:
 with h5py.File(priv/'data'/f"{r['index']:02}.nwb") as f:
  q={}
  for phase in ('Baseline','Stim','0 Min','30 Min'):
   x=f[f'processing/Timeseries{phase}/BFI/data'];v=x[-2000:].astype(float)*float(x.attrs['conversion'])+float(x.attrs.get('offset',0.))
   q[phase]=power(v)
  near(q['30 Min']-q['Baseline'],r['target'])
  near(q['0 Min']-q['Baseline'],r['persist']);near(q['Stim']-q['Baseline'],r['stim'])
tr=[r for r in rows if r['split']=='TRAIN'];he=[r for r in rows if r['split']=='HELD']
ck(len(tr)==30 and len(he)==18);ck(len(set(r['subject'] for r in tr))==10);ck(len(set(r['subject'] for r in he))==7);ck(not set(r['subject'] for r in tr)&set(r['subject'] for r in he))
def mae(p):
 d=defaultdict(list)
 for r,y in zip(he,p):d[r['subject']].append(abs(y-r['target']))
 return np.mean([np.mean(v) for v in d.values()])
for k,p in detail['predictions'].items():near(mae(p),out['comparison']['group_mae'][k])
# Refit BASE and 29 union independently, using train-only typing and scales.
def feature(r,union):
 a=dict(r['direct'])
 if union:
  for k,v in r['per_estimator'].items():
   for n,x in v.items():a[f'F/{k}/{n}']=x
 return a
weights=np.array([1/sum(q['subject']==r['subject'] for q in tr) for r in tr])
refits=0
for union,name in [(False,'BASE'),(True,'UNION')]:
 f=[feature(r,union) for r in tr+he];XX=[];YY=[]
 for k in sorted(f[0]):
  a=[v[k] for v in f[:len(tr)]];b=[v[k] for v in f[len(tr):]]
  cats=sorted(set(x for x in a if isinstance(x,str)))
  if cats:
   for cat in cats:XX.append([x==cat for x in a]);YY.append([x==cat for x in b])
   XX.append([x not in cats for x in a]);YY.append([x not in cats for x in b])
   continue
  ar=np.array([float(x) if isinstance(x,(float,int)) else np.nan for x in a])
  br=np.array([float(x) if isinstance(x,(float,int)) else np.nan for x in b])
  mask=np.isfinite(ar);mb=np.isfinite(br);XX.append(~mask);YY.append(~mb)
  if not mask.any():continue
  ctr=np.median(ar[mask]);v=np.where(mask,ar,ctr);w=np.where(mb,br,ctr)
  sd=np.std(v)
  if sd<=32*np.spacing(np.max(abs(v))):continue
  XX.append((v-ctr)/sd);YY.append((w-ctr)/sd)
 X=np.array(XX).T;Y=np.array(YY).T
 ck(X.shape[1]==out['comparison']['columns'][name])
 for nm,model in [('Ridge',Ridge(alpha=10)),('ET',ExtraTreesRegressor(n_estimators=128,min_samples_leaf=2,random_state=131,n_jobs=1))]:
  model.fit(X,np.array([r['target'] for r in tr]),sample_weight=weights);p=model.predict(Y)
  near(mae(p),out['comparison']['group_mae'][name+'/'+nm]);refits+=1
print(json.dumps({'assertions':assertions,'source_assets':50,'qualified_sessions':len(rows),'train_donors':10,'held_donors':7,'independent_refits':refits,'scope':'source SHA, Fourier target, group MAE, train-only independent BASE/UNION refits; aggregate only; no clinical claim.'},indent=2))
