import pathlib,sys,json,hashlib,re,collections,importlib.util
import numpy as np
from scipy.io import loadmat
from scipy.spatial.distance import cdist
HERE=pathlib.Path(__file__).resolve().parent;src=pathlib.Path(sys.argv[1]);mono=pathlib.Path(sys.argv[2]);out=pathlib.Path(sys.argv[3])
assert hashlib.sha256(mono.read_bytes()).hexdigest()=='6f022d1f9b4152a7476b99f6595702e4814e49656b646dfe536c37bd0e2827ca'
spec=importlib.util.spec_from_file_location('tlog',mono);T=importlib.util.module_from_spec(spec);sys.modules['tlog']=T;spec.loader.exec_module(T)
rec=collections.defaultdict(list);checks=1;counts=collections.Counter()
for a in json.loads((HERE/'source_inventory.json').read_text()):
 name=pathlib.Path(a['path']).name;m=re.match(r'(Single|Double|Triple)Data(FreeSwing|WithControl)_(\d+)_Dt_',name);arm={'Single':1,'Double':2,'Triple':3}[m[1]];kind=m[2];run=int(m[3]);split='REF_ONLY' if arm==1 else ('DEV' if ((kind=='WithControl' and run==1) or (kind=='FreeSwing' and run<=(2 if arm==2 else 1))) else 'HELD')
 blob=(src/name).read_bytes();assert len(blob)==a['size'] and hashlib.sha1(b'blob '+str(len(blob)).encode()+b'\0'+blob).hexdigest()==a['git_sha1'];checks+=1
 j=loadmat(src/name,squeeze_me=True,struct_as_record=False)
 if arm==1:t=np.asarray(j['Theta1'].time).ravel();x=np.asarray(j['Theta1'].signals.values).reshape(-1,1);dt=.0001
 else:t=np.asarray(j['Time']).ravel();x=np.column_stack([np.asarray(j[f'Theta{i}']).ravel() for i in range(1,arm+1)]);dt=float(j['dt'])
 tol=max(1e-10,32*np.spacing(max(1.,np.max(np.abs(t)))))
 if len(t)!=len(x) or not np.isfinite(t).all() or not np.isfinite(x).all() or np.any(np.diff(t)<=0) or np.max(np.abs(np.diff(t)-dt))>tol:continue
 x=np.unwrap(x,axis=0)[::round(.01/dt)]
 for n in (128,256,512):
  if len(x)<2*n:continue
  for phase,start in [('EARLY',0),('LATE',len(x)-n)]:
   z=x[start+5:start+n];P=np.column_stack([np.sin(z),np.cos(z)]);D=cdist(P,P);sep=np.abs(np.arange(len(z))[:,None]-np.arange(len(z))[None,:]);floor=64*np.finfo(float).eps*np.max(np.ptp(P,axis=0));key=f'{arm}arm_{kind}|{split}|{n}|{phase}'
   for w in (0,2,6,24):
    d=np.where(sep>w,D,np.inf); order=np.argsort(d,axis=1,kind='stable')[:,:2];r1=d[np.arange(len(d)),order[:,0]];r2=d[np.arange(len(d)),order[:,1]];valid=(r1>floor)&np.isfinite(r1)&np.isfinite(r2)&(r2>r1)
    assert np.all(sep[np.arange(len(d)),order[:,0]]>w);checks+=1
    row={'valid_ratio_fraction':float(valid.mean()),'neighbor_gap_median':float(np.median(abs(order[:,0]-np.arange(len(d))))),'neighbor_within_1':float(np.mean(abs(order[:,0]-np.arange(len(d)))<=1)),'neighbor_within_6':float(np.mean(abs(order[:,0]-np.arange(len(d)))<=6))}
    rr=np.sort(np.log(r2[valid]/r1[valid]));mmed=float(np.median(rr)) if len(rr)>0 else None
    val=None
    if len(rr)>=15:
     k=max(10,int(round(.9*len(rr))));xreg=rr[:k];y=-np.log(1-np.arange(1,k+1)/(len(rr)+1));den=float(np.sum(xreg*xreg))
     if np.isfinite(den) and den>1e-12:
      dd=float(np.sum(xreg*y)/den)
      if np.isfinite(dd) and dd>0 and not(dd>4*P.shape[1] and mmed<np.log(2)/(4*P.shape[1])):val=dd
    if mmed is not None:row['median_log_ratio']=mmed
    if val is not None:row['TwoNN']=val;row['overshoot_ambient']=float(val>P.shape[1]);row['overshoot_K_angles']=float(val>arm)
    if w==0:
     native=T.two_nn_points_detail(P)['value']
     if native is None and val is None:counts['native_w0_both_unavailable']+=1
     elif native is not None and val is not None:
      err=abs(native-val);row['native_w0_abs_error']=err;assert err<=1e-8*max(1.,abs(native));checks+=1
     else:counts['native_w0_status_different']+=1
    rec[key+'|w'+str(w)].append(row);counts['diagnostic_views']+=1
summary={}
for k,v in sorted(rec.items()):
 met={}
 for j in sorted(set.union(*(set(row) for row in v))):
  a=[row[j] for row in v if j in row];met[j]={'mean':float(np.mean(a)),'n':len(a)}
 summary[k]={'runs':len(v),'metrics':met}
out.write_text(json.dumps({'status':'exploratory after reserve','counts':dict(counts),'assertions':checks,'summary':summary},sort_keys=True,indent=2,allow_nan=False)+'\n')
