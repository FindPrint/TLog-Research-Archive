import pathlib,sys,json,hashlib,zipfile,re,io,collections,importlib.util
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.neighbors import KNeighborsRegressor
H=pathlib.Path(__file__).resolve().parent;source=pathlib.Path(sys.argv[1]);mono=pathlib.Path(sys.argv[2]);out=pathlib.Path(sys.argv[3])
a=json.loads((H/'source.json').read_text()); b=source.read_bytes();assert len(b)==a['bytes'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==a['git_blob_sha1']
monohash='37e1e3f994c8669755e35a45e5e4403d613b62eff2f39d0cc3f791f1be388e75';assert hashlib.sha256(mono.read_bytes()).hexdigest()==monohash
spec=importlib.util.spec_from_file_location('tlog',mono);T=importlib.util.module_from_spec(spec);sys.modules['tlog']=T;spec.loader.exec_module(T)
families={'C2':'Higuchi Katz Petrosian Sevcik BoxCounting DFA_Dim PermutationEntropy'.split(),'C3':'CorrelationD2 InformationD1 TwoNN VisibilityGraph FisherInfo'.split(),'C5':'LevinaBickel PCAIntrinsic95 LocalPCA GraphDimension MFA_Dim LZ76_Witness'.split(),'C6':'SpectralBeta SpectralR2 SpectralDimension SpectralDimensionBruteInfo SpectralRegime Hurst HurstRS_Raw SampleEn MaxLyapunov MultifractalDeltaAlpha SingularityFmax'.split()}
assert {k for l in families.values() for k in l}==set(T.f3_ESTIMATOR_CLASSES_29)
counts=collections.Counter();records=[];ids=set();ncheck=3
pilot='850nm_10mm_30mA_run1.csv'
def isnum(x):return isinstance(x,(float,int,np.floating,np.integer)) and not isinstance(x,(bool,np.bool_)) and np.isfinite(x)
def feature_map(x,diam,wavelength):
 # x has exactly the input prefix, no target column or future rows.
 assert x.shape==(129,3)
 direct={f'last{s}':float(x[-1,s]) for s in range(3)}
 area={10:160.21,15:358.13}[diam]; direct['area']=area;direct['wave']=float(wavelength);direct['elec_mW']=float(x[-1,0]*x[-1,1]);direct['elec_per_area']=direct['elec_mW']/area
 classic=dict(direct);classic['elec_integral']=float(np.sum(x[:,0]*x[:,1]));csd={}; family={k:{} for k in families}
 for s in range(3):
  for k in (1,5,20,47,79,127):classic[f'lag{s}_{k}']=float(x[-1-k,s])
  for n in (48,80,128):
   z=x[-n:,s];tt=np.arange(n,dtype=float); classic[f'mean{s}_{n}']=float(z.mean());classic[f'trend{s}_{n}']=float(np.dot(tt-tt.mean(),z-z.mean())/np.dot(tt-tt.mean(),tt-tt.mean()))
   csd[f'sd{s}_{n}']=float(z.std());csd[f'incr{s}_{n}']=float(np.sqrt(np.mean(np.diff(z)**2)))
   z0=z[:-1]-z[:-1].mean();z1=z[1:]-z[1:].mean();den=np.linalg.norm(z0)*np.linalg.norm(z1);csd[f'ac1{s}_{n}']=float(np.dot(z0,z1)/den) if den>0 else None
   r=T.f3_compute_29_estimators(z,m_embed=6,tau_override=1);assert set(r)==set(T.f3_ESTIMATOR_CLASSES_29)
   counts['batteries']+=1;counts['slots']+=len(r)
   for fam,fs in families.items():
    for field in fs:
     val=r[field]; key=f'{s}|{n}|{field}'
     if isnum(val):family[fam][key]=float(val);counts['num']+=1
     elif isinstance(val,str):family[fam][key]=val;counts['cat']+=1
     else:family[fam][key]=None;counts['unavailable']+=1
 base={**classic,**csd};out={'DIRECT':direct,'CLASSIC':classic,'PHYS_BASE':base}
 for f in families:out['BASE+'+f]={**base,**family[f]}
 out['BASE+29']={**base,**{k:v for fam in family.values() for k,v in fam.items()}}
 out['BASE+C2+C6']={**base,**family['C2'],**family['C6']}
 return out
with zipfile.ZipFile(source) as z:
 assert z.testzip() is None
 for path in sorted(z.namelist()):
  if not path.endswith('.csv'):continue
  name=pathlib.Path(path).name;m=re.fullmatch(r'(850|940)nm_(10|15)mm_(\d+)mA_run([1-5])\.csv',name);assert m
  wave,diam,current,r=map(int,m.groups());cid=(wave,diam,current);assert (*cid,r) not in ids;ids.add((*cid,r));counts['records_seen']+=1
  if name==pilot:counts['pilot_excluded']+=1;continue
  split='DEV' if r<=3 else ('CAL' if r==4 else 'HELD')
  with z.open(path) as f: df=pd.read_csv(f,usecols=['Time_s','Iled_mA','Uled_V','T_amb','T_target_raw'])
  t=df['Time_s'].to_numpy(float); # do not inspect target for feature qualification
  x=df[['Iled_mA','Uled_V','T_amb']].to_numpy(float)
  if len(t)<159:counts[split+'_short_refused']+=1;continue
  if not np.isfinite(t).all() or t[0]!=0 or not np.allclose(np.diff(t),1.,rtol=0,atol=1e-8):
   counts[split+'_time_refused']+=1;continue
  if not np.isfinite(x[:129]).all():counts[split+'_prefix_nonfinite']+=1;continue
  y=df['T_target_raw'].to_numpy(float)[[128,138,158]].copy()
  if not np.isfinite(y).all():counts[split+'_target_nonfinite']+=1;continue
  x=x[:129,:].copy();assert x.shape==(129,3);counts[split+'_qualified']+=1;counts['source_rows_qualified']+=len(t);ncheck+=3
  fs=feature_map(x,diam,wave)
  records.append({'condition':cid,'rep':r,'split':split,'state':str(diam),'features':fs,'y':y,'surface':float(x[-1,2])})
  if len(records)%12==0:print('records analysed',len(records),flush=True)
assert len(ids)==140 and len({r[:-1] for r in ids})==28 and len({r[2] for r in ids})==7;ncheck+=1
splits={s:[i for i,r in enumerate(records) if r['split']==s] for s in ('DEV','CAL','HELD')}
assert all(len(splits[s])>0 for s in splits);assert len(set.union(*(set(v) for v in splits.values())))==len(records);ncheck+=2
def design(rep):
 # Only training record keys/type/levels used to fit transform.
 train=[records[i]['features'][rep] for i in splits['DEV']];allr=[r['features'][rep] for r in records];keys=sorted(set.union(*(set(r) for r in train)))
 arrays=[];diag=collections.Counter()
 for k in keys:
  t=[r.get(k) for r in train];allv=[r.get(k) for r in allr]
  if any(isinstance(v,str) for v in t):
   cats=sorted({v for v in t if isinstance(v,str)})
   for cat in cats:
    tr=np.array([v==cat for v in t],float)
    if tr.min()!=tr.max():arrays.append(np.array([v==cat for v in allv],float));diag['categorical_columns']+=1
   # unknown categories all-zero as frozen
   continue
  good=np.array([float(v) for v in t if isnum(v)])
  m=np.array([not isnum(v) for v in t],float)
  if m.min()!=m.max():arrays.append(np.array([not isnum(v) for v in allv],float));diag['mask_columns']+=1
  if not len(good):diag['all_unavailable']+=1;continue
  sd=float(np.std(good));scale=max(1.,float(np.max(np.abs(good))))
  if sd<=32*np.finfo(float).eps*scale:diag['constant_or_unresolved']+=1;continue
  med=float(np.median(good));tr=np.array([float(v) if isnum(v) else med for v in t]);mu=float(tr.mean());sd=float(tr.std())
  if sd<=32*np.finfo(float).eps*scale:diag['constant_or_unresolved']+=1;continue
  v=np.array([float(vv) if isnum(vv) else med for vv in allv]);z=(v-mu)/sd
  assert np.isfinite(z).all();arrays.append(z);diag['numeric_columns']+=1
 assert arrays;return np.column_stack(arrays),dict(diag)
Y=np.stack([r['y'] for r in records]);D=splits['DEV'];C=splits['CAL'];U=splits['HELD']
metrics={};qualification={}
def scores(y,yp):
 e=yp-y;return {'MAE':float(np.abs(e).mean()),'RMSE':float(np.sqrt(np.mean(e*e))),'records':len(y)}
def eval_preds(pred,ycal,yhold):
 residual=np.abs(pred[0]-ycal);q=float(np.sort(residual)[min(len(residual),int(np.ceil((len(residual)+1)*.9)))-1]);e=np.abs(pred[1]-yhold)
 d=scores(yhold,pred[1]);d.update(calibration_records=len(residual),radius=q,coverage=float((e<=q).mean()),interval_width=2*q)
 d['by_state']={}
 for state in ('10','15'):
  idx=np.array([records[i]['state']==state for i in U])
  if idx.any():d['by_state'][state]=scores(yhold[idx],pred[1][idx])
 return d
for h,seconds in enumerate((0,10,30)):
 pr=np.array([r['surface'] for r in records]);metrics[f'{seconds}|RAW_AMBIENT|none']=eval_preds((pr[C],pr[U]),Y[C,h],Y[U,h])
for rep in ('DIRECT','CLASSIC','PHYS_BASE','BASE+C2','BASE+C3','BASE+C5','BASE+C6','BASE+29','BASE+C2+C6'):
 X,diag=design(rep);qualification[rep]=diag
 for h,seconds in enumerate((0,10,30)):
  for name,model in [('Ridge',Ridge(alpha=10)),('ExtraTrees',ExtraTreesRegressor(n_estimators=200,min_samples_leaf=3,max_features=.8,random_state=136,n_jobs=1)),('KNN',KNeighborsRegressor(n_neighbors=5,weights='distance',n_jobs=1))]:
   model.fit(X[D],Y[D,h]);pred=(model.predict(X[C]),model.predict(X[U]));assert np.isfinite(pred[0]).all() and np.isfinite(pred[1]).all();ncheck+=2
   metrics[f'{seconds}|{rep}|{name}']=eval_preds(pred,Y[C,h],Y[U,h])
out.write_text(json.dumps({'status':'different thermal apparatus; independent electrical readings vs IR target, no transfer or physical D/R proof','assertions':ncheck,'counts':dict(counts),'qualification_features':qualification,'metrics':metrics,'protocol_sha256':hashlib.sha256((H/'protocol.json').read_bytes()).hexdigest(),'monolith_sha256':monohash},sort_keys=True,indent=2,allow_nan=False)+'\n')
