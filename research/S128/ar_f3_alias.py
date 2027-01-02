"""Actual 29-field finite-sample alias experiment, synthetic only."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,importlib.util,math,json,sys,collections,warnings
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
R=Path(__file__).resolve().parent;CORE_SHA='d78ab009da529acaa4314c6780284ee75a9424d6ebd9e9b67fb5fefc3f39a83d';SCALES=[128,256,512];SEED=12809127

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def ar(rng,p,n=512):
 out=np.empty(n);out[0]=rng.normal();e=rng.normal(size=n-1)*np.sqrt(1-p*p)
 for t in range(1,n):out[t]=p*out[t-1]+e[t-1]
 return out

def clean(x):
 if isinstance(x,np.generic):x=x.item()
 return x if (isinstance(x,(str,bool,int)) or x is None or (isinstance(x,float) and math.isfinite(x))) else None

def direct(x):
 h=x-x.mean();out={'mean':float(x.mean()),'var':float(h@h/len(x)),'incrvar':float(np.var(np.diff(x)))}
 for l in (1,2,4):out[f'gamma{l}']=float(h[l:]@h[:-l]/(len(h)-l));out[f'lag{l}']=out[f'gamma{l}']/out['var'] if out['var']>0 else None
 return out

def joint(y,z):
 h=y-y.mean();k=z-z.mean();v={}
 for l in (0,1,2,4):
  v[f'cross{l}']=float(h@k/len(h)) if l==0 else float((h[l:]@k[:-l]+k[l:]@h[:-l])/(2*(len(h)-l)))
 v['ratio']=v['cross1']/v['cross0'] if v['cross0']>32*np.spacing(max(abs(v['cross0']),abs(v['cross1']))) else None
 return v

def numeric(x):return isinstance(x,(float,int)) and not isinstance(x,bool) and math.isfinite(x)
def design(rows,keys):
 dev=[i for i,r in enumerate(rows) if r['split']=='DEV'];cols=[]
 for k in keys:
  vals=[r['feat'].get(k) for r in rows];train=[vals[i] for i in dev];num=np.array([v for v in train if numeric(v)],float)
  if len(num):
   a=float(num.min());b=float(num.max());scale=b-a;center=float(np.median(num))
   if math.isfinite(scale) and scale>32*np.spacing(max(abs(a),abs(b))):cols.append([float((v-center)/scale) if numeric(v) and math.isfinite((v-center)/scale) else 0. for v in vals])
  cols.append([float(v is None) for v in vals]);cats=sorted({v for v in train if isinstance(v,str)})
  for c in cats:cols.append([float(v==c) for v in vals])
  if cats:cols.append([float(isinstance(v,str) and v not in cats) for v in vals])
 return np.array(cols,float).T

def run(core,out):
 assert sha(core)==CORE_SHA;out.mkdir(parents=True,exist_ok=True)
 spec=importlib.util.spec_from_file_location('s128_f3',core);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);reg=m.h8_registry()['fields'];assert len(reg)==29
 rng=np.random.default_rng(SEED);data=[];rows={n:[] for n in SCALES};ct=collections.Counter();calls=0;checks=0
 for g in range(48):
  split='DEV' if g<16 else 'HELD' if g<32 else 'TRANSFER';u=ar(rng,.75);v=ar(rng,.25);wh=ar(rng,.75);wl=ar(rng,.25);y=u+v;za=u+wl if g<32 else y.copy();zb=v+wh if g<32 else y.copy();data.append({'group':g,'split':split,'y':y.tolist(),'z_high':za.tolist(),'z_low':zb.tolist()});cache={}
  for n in SCALES:
   for label,z in [(1,za),(0,zb)]:
    x=y[:n];w=z[:n];fields={};directs={}
    for role,a in [('Y',x),('Z',w)]:
     key=a.tobytes()
     if key not in cache:
      with warnings.catch_warnings():
       warnings.simplefilter('ignore');b=m.s57_qualified_battery(a,backend='f3',order='ordered_time',dt=1.,clock_provenance='synthetic sample time')
      assert set(b['fields'])==set(reg) and b['physical_qualification']=='NOT_ESTABLISHED';checks+=2;calls+=1
      cache[key]={'fields':{f:{'value':clean(t['value']),'status':t['status'],'unit':t['unit'],'class':reg[f]['h8_class']} for f,t in b['fields'].items()},'direct':direct(a)}
     obj=cache[key];fields[role]=obj['fields'];directs[role]=obj['direct']
     for f,t in obj['fields'].items():ct[t['status']]+=1
    feat={}
    for role,obj in directs.items():
     for k,vv in obj.items():feat[f'D|{role}|{k}']=vv
    for k,vv in joint(x,w).items():feat[f'J|{k}']=vv
    for role,obj in fields.items():
     for k,t in obj.items():feat[f'F|{role}|{k}']=t['value'] if t['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY') else None;feat[f'S|{role}|{k}']=t['status']
    rows[n].append({'group':g,'split':split,'label':label,'fields':fields,'feat':feat})
   a,b=rows[n][-2:];assert a['fields']['Y']==b['fields']['Y'];checks+=29
   if split=='TRANSFER':assert a['fields']==b['fields'] and a['feat']==b['feat'];checks+=59
  if (g+1)%8==0:print(g+1,calls,flush=True)
 dump(out/'input.json',data);dump(out/'measurements.json',{str(k):v for k,v in rows.items()})
 scores={};ledger=[];fits=0
 for n,rr in rows.items():
  ks=sorted(rr[0]['feat']);modes={
    'BASE_Y':[k for k in ks if k.startswith('D|Y|')],
    'JOINT':[k for k in ks if k.startswith(('D|','J|'))],
    'JOINT29':ks,
    '29ONLY_Y':[k for k in ks if k.startswith(('F|Y|','S|Y|'))],
    '29ONLY_YZ':[k for k in ks if k.startswith(('F|','S|'))]}
  y=np.array([r['label'] for r in rr]);tr=np.array([r['split']=='DEV' for r in rr]);
  for name,keys in modes.items():
   X=design(rr,keys)
   for mdl,clf in [('LR',LogisticRegression(C=.2,max_iter=1000,random_state=128)),('ET',ExtraTreesClassifier(n_estimators=128,min_samples_leaf=2,n_jobs=1,random_state=128))]:
    clf.fit(X[tr],y[tr]);fits+=1;pp=clf.predict_proba(X)[:,1];
    for i,(r,p) in enumerate(zip(rr,pp)):ledger.append(dict(n=n,mode=name,model=mdl,group=r['group'],split=r['split'],label=r['label'],prob=float(p)))
    for split in ('DEV','HELD','TRANSFER'):
     take=np.array([r['split']==split for r in rr]);prob=pp[take];labels=y[take];d={'n':int(take.sum()),'brier':float(np.mean((prob-labels)**2)),'accuracy':float(np.mean((prob>=.5)==labels)),'exact_pair_predictions':int(sum(prob[i]==prob[i+1] for i in range(0,len(prob),2))),'columns':int(X.shape[1])};scores[f'{n}|{name}|{mdl}|{split}']=d
     if name in ('BASE_Y','29ONLY_Y') or split=='TRANSFER':assert d['exact_pair_predictions']==len(prob)//2;checks+=len(prob)//2
 for r in ledger:assert 0<=r['prob']<=1;checks+=1
 def b(n,mode,mdl,split='HELD'):return scores[f'{n}|{mode}|{mdl}|{split}']['brier']
 gates={'G1_y_exact_alias':True,'G2_joint_gain':all(b(512,'BASE_Y',mdl)-b(512,'JOINT',mdl)>.05 for mdl in ('LR','ET')),'G3_joint29_rel_gain':all(b(512,'JOINT29',mdl)<=.9*b(512,'JOINT',mdl) for mdl in ('LR','ET')),'G4_transfer_alias':True}
 dump(out/'ledger.json',ledger);dump(out/'summary.json',{'gates':gates,'scores':scores,'groups':48,'worlds':96,'scales':SCALES,'requested_batteries':576,'actual_f3_calls':calls,'slots':sum(ct.values()),'field_status':dict(ct),'model_fits':fits,'assertions':checks,'core_sha256':CORE_SHA,'scope':'synthetic declared Gaussian AR aliases, no physical inference'});print(json.dumps(gates),calls,checks)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('core',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.core,a.out)
