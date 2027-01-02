import pathlib,sys,json,hashlib,re,importlib.util,collections
import numpy as np
from scipy.io import loadmat
HERE=pathlib.Path(__file__).resolve().parent
src=pathlib.Path(sys.argv[1]);mono=pathlib.Path(sys.argv[2]);out=pathlib.Path(sys.argv[3])
expected='6f022d1f9b4152a7476b99f6595702e4814e49656b646dfe536c37bd0e2827ca';assert hashlib.sha256(mono.read_bytes()).hexdigest()==expected
spec=importlib.util.spec_from_file_location('tlog',mono);T=importlib.util.module_from_spec(spec);sys.modules['tlog']=T;spec.loader.exec_module(T)
P=json.loads((HERE/'protocol.json').read_text());inv=json.loads((HERE/'source_inventory.json').read_text());counts=collections.Counter();rec=collections.defaultdict(list); est=collections.defaultdict(list); ncheck=1
def finite(x):
 return isinstance(x,(float,int,np.floating,np.integer)) and not isinstance(x,(bool,np.bool_)) and np.isfinite(x)
def dims(X):
 X=np.asarray(X);c=X-X.mean(axis=0);s=np.linalg.svd(c,compute_uv=False);v=s*s
 if np.sum(v)>0:
  pr=float(v.sum()**2/(v@v));p95=int(np.searchsorted(np.cumsum(v)/v.sum(),.95)+1)
 else:pr=p95=None
 q={}
 for name,fn in [('TwoNN',T.two_nn_points_detail),('LevinaBickel',T.levina_bickel_cloud_detail)]:
  ret=fn(X);vv=ret.get('value');q[name]=float(vv) if finite(vv) else None
 return {'PCA_PR':pr,'PCA95':p95,**q}
for a in inv:
 name=pathlib.Path(a['path']).name;match=re.match(r'(Single|Double|Triple)Data(FreeSwing|WithControl)_(\d+)_Dt_',name);arm={'Single':1,'Double':2,'Triple':3}[match[1]];kind=match[2];run=int(match[3]);base=f'{arm}arm_{kind}';split='REF_ONLY' if arm==1 else ('DEV' if ((kind=='WithControl' and run==1) or (kind=='FreeSwing' and run<=(2 if arm==2 else 1))) else 'HELD')
 blob=(src/name).read_bytes();assert len(blob)==a['size'] and hashlib.sha1(b'blob '+str(len(blob)).encode()+b'\0'+blob).hexdigest()==a['git_sha1'];ncheck+=1
 j=loadmat(src/name,squeeze_me=True,struct_as_record=False)
 if arm==1:
  t=np.asarray(j['Theta1'].time).ravel();x=np.asarray(j['Theta1'].signals.values).reshape(-1,1);v=None;dt=.0001
 else:
  t=np.asarray(j['Time']).ravel();x=np.column_stack([np.asarray(j[f'Theta{i}']).ravel() for i in range(1,arm+1)]);v=np.column_stack([np.asarray(j[f'dTheta{i}']).ravel() for i in range(1,arm+1)]);dt=float(j['dt'])
 if len(t)!=len(x) or not np.isfinite(t).all() or not np.isfinite(x).all() or (v is not None and (len(v)!=len(t) or not np.isfinite(v).all())):
  counts[base+'|'+split+'|schema_refused']+=1;continue
 # Confirm nominal cadence over entire source, no silently repaired gaps.
 tol=max(1e-10,32*np.spacing(max(1.,np.max(np.abs(t)))))
 if not np.all(np.diff(t)>0) or np.max(np.abs(np.diff(t)-dt))>tol:
  counts[base+'|'+split+'|time_refused']+=1;continue
 stride=round(.01/dt);assert abs(stride*dt-.01)<=1e-12;ncheck+=1
 counts['qualified_runs']+=1;counts['raw_samples']+=len(t);counts[base+'|'+split+'|runs']+=1
 if kind=='WithControl' and 'Distance' not in j:counts['missing_cart_from_control_files']+=1
 x=np.unwrap(x,axis=0)[::stride]; v=v[::stride] if v is not None else None
 for n in P['windows']:
  if len(x)<2*n:counts['short']+=1;continue
  for part,start in [('EARLY',0),('LATE',len(x)-n)]:
   z=x[start:start+n]; zp=z[5:];cols=[np.sin(zp),np.cos(zp)]; direct=np.column_stack(cols); geom={'direct_angle':direct}
   if v is not None:geom['direct_phase']=np.column_stack([direct,v[start+5:start+n]])
   for m in (2,4,6):geom[f'takens{m}']=np.lib.stride_tricks.sliding_window_view(z[:,0],m)[6-m:]
   assert all(len(a)==n-5 for a in geom.values());ncheck+=1
   for view,X in geom.items():
    met=dims(X); key=f'{base}|{split}|{n}|{part}|{view}'
    row={}
    for k,d in met.items():
     if d is not None:
      row[k]=d
      if k in ('TwoNN','LevinaBickel'):
       for ref in (2,3,4,6,8):row[f'{k}_T_R{ref}']=(d-ref)*np.log(n-5);row[f'{k}_sign_R{ref}']=float(np.sign(row[f'{k}_T_R{ref}']))
    rec[key].append(row);counts['geometry_views']+=1
   for col in range(arm):
    r=T.f3_compute_29_estimators(z[:,col],m_embed=6,tau_override=1)
    assert set(r)==set(T.f3_ESTIMATOR_CLASSES_29);ncheck+=1
    counts['F3_batteries']+=1;counts['F3_fields']+=len(r)
    for k,val in r.items():
     key=f'{base}|{split}|{n}|{part}|angle{col+1}|{k}'
     if finite(val):est[key].append(float(val));counts['F3_numeric']+=1
     elif isinstance(val,str):est[key].append(val);counts['F3_categorical']+=1
     else:est[key].append(None);counts['F3_unavailable']+=1
def aggregate(rows):
 result={}
 for k in sorted(set.union(*(set(r) for r in rows))):
  a=[r[k] for r in rows if k in r];result[k]={'mean':float(np.mean(a)),'min':float(min(a)),'max':float(max(a)),'n':len(a)}
 return result
summary={k:{'runs':len(v),'metrics':aggregate(v)} for k,v in sorted(rec.items())}
# Each field kept distinct, no averages across estimators/angles/windows.
f3={}
for k,v in sorted(est.items()):
 a=[x for x in v if finite(x)];b=[x for x in v if isinstance(x,str)]
 f3[k]={'n':len(v),'numeric_count':len(a),'unavailable_count':len(v)-len(a)-len(b),'categories':dict(collections.Counter(b))}
 if a:f3[k].update(mean=float(np.mean(a)),min=float(min(a)),max=float(max(a)))
out.write_text(json.dumps({'status':'observational no physical dimension proof','assertions':ncheck,'counts':dict(counts),'geometry':summary,'F3_separate_fields':f3,'monolith_sha256':expected},sort_keys=True,indent=2,allow_nan=False)+'\n')
