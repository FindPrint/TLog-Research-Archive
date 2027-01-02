"""Actual native/F3 battery, aligned cloud primitives, controlled metric paths."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,importlib.util,json,math,sys,warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from generate import SCALES
CORE_SHA='37e1e3f994c8669755e35a45e5e4403d613b62eff2f39d0cc3f791f1be388e75'
PROTOCOL_SHA='f179f33925a02df068728328a450454d76d06ac11c190827691d0f95e67f98b2'
def clean(v):
 if isinstance(v,np.generic):v=v.item()
 if isinstance(v,float):return v if math.isfinite(v) else None
 if isinstance(v,(int,bool,str)) or v is None:return v
 if isinstance(v,dict):return {str(k):clean(x) for k,x in v.items()}
 if isinstance(v,(list,tuple,np.ndarray)):return [clean(x) for x in v]
 return str(type(v).__name__)
def dump(p,o):Path(p).write_text(json.dumps(clean(o),sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def init(core,raw):
 global C,Z,REG
 spec=importlib.util.spec_from_file_location('s135_core',core);C=importlib.util.module_from_spec(spec);sys.modules[spec.name]=C;spec.loader.exec_module(C)
 Z={k:v for k,v in np.load(raw,allow_pickle=False).items()};REG=C.h8_registry()['fields'];assert len(REG)==29
def standardize(x):
 out=[]
 for i in range(x.shape[1]):
  v=C.f3_zscore_1d(x[:,i])
  if np.isfinite(v).all():out.append(v)
 return np.column_stack(out) if out else np.empty((len(x),0))
def native(x):
 t=C.two_nn_points_detail(x);l=C.levina_bickel_cloud_detail(x,k=10);p=C.s46_pca95_cloud_detail(x)
 return {'TwoNN':t,'LevinaBickel':l,'PCA95':p}
def f3(x,th=0):
 t=C.f3_twonn_dimension(x,theiler=th,max_points=len(x));l=C.s47_f3_levina_bickel_detail(x,k=10,theiler=th,max_points=len(x));p=C.s46_bb_pca_detail(x)
 return {'TwoNN':{'value':clean(t),'status':'AVAILABLE_DESCRIPTIVE' if np.isfinite(t) else 'NON_ESTIMABLE','theiler':th},'LevinaBickel':l,'PCA95':p}
def geom(x,eps=0):
 h=x-x.mean(0);u=np.linalg.svd(h,compute_uv=False);guard=64*np.finfo(float).eps*max(x.shape)*float(u[0]);bound=np.sqrt(x.size)*eps
 return {'singular_values':u.tolist(),'rank_numeric':int(np.sum(u>guard)),'rank_lower':int(np.sum(u>bound+guard)),'numeric_guard':guard,'declared_perturbation_bound':bound}
def direct(x):
 h=x-x.mean();a=x[:-1]-x[:-1].mean();b=x[1:]-x[1:].mean();den=np.linalg.norm(a)*np.linalg.norm(b)
 return {'mean':float(x.mean()),'sd':float(x.std()),'range':float(np.ptp(x)),'lag1':float(a@b/den) if den else None,'increment_sd':float(np.std(np.diff(x)))}
def scalar(x,backend,rr):
 b=C.s57_qualified_battery(x,backend=backend,resolution=rr,order='ordered_time',dt=1.,clock_provenance='synthetic declared slot clock')
 assert set(b['fields'])==set(REG) and b['physical_qualification']=='NOT_ESTABLISHED'
 alignment=C._s134_metrology_fields(b['fields'],backend,{'m':6,'tau':2,'theiler':0})
 fields={f:{'value':v['value'],'status':v['status'],'quantity_type':v['quantity_type'],'unit':v['unit'],'h8_class':REG[f]['h8_class']} for f,v in b['fields'].items()}
 return {'fields':fields,'alignment':alignment,'reference_grid':C._s134_reference_grid(alignment),'status':b['status']}
def process(i):
 D=int(Z['D'][i]);delta=float(Z['delta'][i]);gains=Z['gains'][i];clouds={};series={}
 for n in SCALES:
  nstr=str(n);clouds[nstr]={};series[nstr]={}
  for kind in ('clean','gain','quant','noise'):
   x=Z[kind][i,:n]
   with warnings.catch_warnings():
    warnings.simplefilter('ignore')
    z=standardize(x);r={'native_raw':native(x),'native_std':native(z),'F3_raw':f3(x),'geometry':geom(x,delta if kind=='noise' else .005 if kind=='quant' else 0),'active_standardized':z.shape[1]}
    if kind in ('gain','quant'):
     inv=x/gains;r['native_inverse']=native(inv);r['F3_inverse']=f3(inv);r['inverse_geometry']=geom(inv,.005/min(gains) if kind=='quant' else 0)
    if kind=='noise':
     active=np.ptp(x,axis=0)>2*delta
     r['resolution_active']=np.flatnonzero(active).tolist();r['F3_filtered']=f3(x[:,active]);r['native_filtered']=native(x[:,active])
     r['F3_hidden']=r['F3_raw'];r['hidden_geometry']=geom(x,0)
    if kind=='clean':
     r['F3_Theiler2']=f3(x,2);r['F3_Theiler6']=f3(x,6)
   clouds[nstr][kind]=r
  for j,view in enumerate(('RAW','QUANT','PERM')):
   x=Z['series'][i,j,:n];rr=.05 if view=='QUANT' else None
   with warnings.catch_warnings():
    warnings.simplefilter('ignore')
    series[nstr][view]={'native':scalar(x,'native',rr),'f3':scalar(x,'f3',rr),'direct':direct(x)}
 # Explicit identical Takens geometry outside historical outputs, macro only.
 x=Z['series'][i,0];z=C._zscore(x);probes=[]
 for m,tau in ((6,2),(8,1)):
  h=z[np.arange(len(z)-(m-1)*tau)[:,None]+np.arange(m)[None,:]*tau]
  zz=standardize(h)
  probes.append({'m':m,'tau':tau,'vectors':len(h),'native_raw':native(h),'native_std':native(zz),'F3_Theiler0':f3(h),'F3_Theiler2':f3(h,2),'geometry_sha256':hashlib.sha256(np.ascontiguousarray(h).tobytes()).hexdigest()})
 return {'group':int(Z['group'][i]),'split':str(Z['split'][i]),'D':D,'delta':delta,'clouds':clouds,'series':series,'Takens_probes':probes}
def main():
 p=argparse.ArgumentParser();p.add_argument('core',type=Path);p.add_argument('raw',type=Path);p.add_argument('output',type=Path);p.add_argument('--workers',type=int,default=2);a=p.parse_args()
 assert hashlib.sha256(a.core.read_bytes()).hexdigest()==CORE_SHA
 assert hashlib.sha256(Path(__file__).with_name('PROTOCOL_S135_B_FR.md').read_bytes()).hexdigest()==PROTOCOL_SHA
 with ProcessPoolExecutor(max_workers=a.workers,initializer=init,initargs=(str(a.core),str(a.raw))) as ex:
  rows=[]
  for i,r in enumerate(ex.map(process,range(40)),1):
   rows.append(r)
   if i%5==0:print('groups',i,flush=True)
 dump(a.output,rows)
if __name__=='__main__':main()
