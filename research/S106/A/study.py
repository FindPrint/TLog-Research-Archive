import argparse, hashlib, importlib.util, json, os, pathlib, sys, math
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parent
PROTOCOL=json.loads((ROOT/'protocol.json').read_text())
CORE=pathlib.Path(os.environ.get('TLOG_V346',str(ROOT/'../../s104/root/deliver/TLog_V3_4_6_Universel_Candidate.py'))).resolve()
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def load_core():
 assert sha(CORE)==PROTOCOL['engine_sha256']
 spec=importlib.util.spec_from_file_location('tlog_frozen',CORE); mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod);return mod
def dump(p,v):pathlib.Path(p).write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
METHODS=PROTOCOL['estimators']; DIST=[METHODS[i] for i in [0,1,4,5]]
FAMILIES={'linear':0,'graph':1,'torus':2,'density':3,'anisotropic':4,'full':5,'noisy':6}
SEED=PROTOCOL['seed']
def world(split,f,d,j):
 rng=np.random.default_rng(np.random.SeedSequence([SEED,0 if split=='TRAIN' else 1,FAMILIES[f],d,j]))
 n=768;m=d if f=='full' else 2*d+4
 U=rng.uniform(-1,1,(n,d))
 if f=='density': U=2*rng.beta(.35,3.,(n,d))-1
 if f=='anisotropic': U*=np.geomspace(1.,.001,d)
 if f=='torus': U=np.concatenate([np.cos(np.pi*U),np.sin(np.pi*U)],axis=1)
 if f=='graph': U=np.concatenate([U,.7*np.sin(np.pi*U),.5*(U[:,0:1]**2),.5*(U[:,0:1]*U[:,-1:])],axis=1)
 if f!='full':
  Q=np.linalg.qr(rng.normal(size=(m,U.shape[1])),mode='reduced')[0]
  X=U@Q.T
 else:X=U.copy()
 if f=='noisy':X+=.03*rng.normal(size=X.shape)
 return X
def calc(mod,x):
 a=mod.levina_bickel_cloud_detail(x);b=mod.two_nn_points_detail(x);c=mod.s46_pca95_cloud_detail(x);f=mod.s80_f3_cloud_detail(x,order='unordered',max_points=420,seed=0,k=10,theiler=0)
 vals=[a['value'],b['value'],c['value'],c.get('rank_numerical'),f['LevinaBickel']['value'],f['TwoNN']['value']]
 sts=[a['status'],b['status'],c['status'],c['status'],f['LevinaBickel']['status'],f['TwoNN']['status']]
 return {'value':dict(zip(METHODS,vals)),'status':dict(zip(METHODS,sts)),'f3_multiset':f.get('selected_multiset_sha256'),'f3_n':f['n_retained'],'native_LB_eligible':a['eligible_neighborhoods'],'native_TwoNN_valid':b['valid_ratios']}
def base(mod,split):
 out=[]
 for f,num in PROTOCOL[split.lower()].items():
  for d in PROTOCOL['dimensions']:
   for j in range(num):
    X=world(split,f,d,j)
    for n in PROTOCOL['sample_counts']:
     out.append({'family':f,'D':d,'j':j,'n':n,'m':X.shape[1],'D_observed':X.shape[1] if f=='noisy' else d,**calc(mod,X[:n])})
  print(split,f,len(out),flush=True)
 return out
def fit(rows):
 result={}
 for n in PROTOCOL['sample_counts']:
  for name in DIST:
   pairs=[(r['value'][name],r['D']) for r in rows if r['n']==n and r['value'][name] is not None]
   x,y=np.array(pairs).T
   a,b=np.linalg.lstsq(np.column_stack([np.ones(len(x)),x]),y,rcond=None)[0]
   result[f'{name}:{n}']={'a':float(a),'b':float(b),'pairs':len(pairs)}
 return result
def predict(cal,r,name):
 x=r['value'][name]
 if x is None:return None
 c=cal[f"{name}:{r['n']}"];return c['a']+c['b']*x
def stress(mod):
 result=[]
 for f in PROTOCOL['held']:
  if f=='noisy':continue
  for d in PROTOCOL['dimensions']:
   X=world('HELD',f,d,0)
   rng=np.random.default_rng(np.random.SeedSequence([SEED,2,FAMILIES[f],d]))
   P=X[:256]; baseline=calc(mod,P)
   m=P.shape[1];Q=np.linalg.qr(rng.normal(size=(m,m)))[0]
   for name,Z in [('perm',P[rng.permutation(256)]),('scale',3.7*P),('padding',np.column_stack([P,np.zeros((256,d+1))])),('duplicate',np.repeat(P,2,axis=0)),('rotation',P@Q),('projection',P[:,:max(1,d//2)])]:
    result.append({'family':f,'D':d,'n':len(Z),'m':Z.shape[1],'operation':name,'baseline':baseline,'view':calc(mod,Z)})
   P=X;result.append({'family':f,'D':d,'n':len(P),'m':P.shape[1],'operation':'perm_cap','baseline':calc(mod,P),'view':calc(mod,P[rng.permutation(len(P))])})
  print('stress',f,len(result),flush=True)
 return result
def score(rows,cal):
 out={}
 def side(x):return -1 if x<3.5 else 1 if x>4.5 else 0
 for f in PROTOCOL['held']:
  for n in PROTOCOL['sample_counts']:
   rr=[r for r in rows if r['family']==f and r['n']==n]
   for name in METHODS:
    pairs=[(r['D'],r['D_observed'],r['value'][name],predict(cal,r,name) if name in DIST else None) for r in rr if r['value'][name] is not None]
    a=np.array([(d,o,x) for d,o,x,_ in pairs],float)
    key=f'{f}:{n}:{name}'
    details={'available':len(pairs),'total':len(rr),'status_counts':{}}
    for r in rr: details['status_counts'][r['status'][name]]=details['status_counts'].get(r['status'][name],0)+1
    if pairs:
     details.update(latent_D_discrepancy_MAE=float(np.mean(abs(a[:,0]-a[:,2]))),observed_support_discrepancy_MAE=float(np.mean(abs(a[:,1]-a[:,2]))),ref4_latent_agreement=sum(side(x)==side(d) for d,o,x,_ in pairs)/len(pairs))
     if name in DIST:
      details['calibrated_latent_D_discrepancy_MAE']=float(np.mean([abs(c-d) for d,o,x,c in pairs]))
      details['calibrated_ref4_agreement']=sum(side(c)==side(d) for d,o,x,c in pairs)/len(pairs)
    out[key]=details
 return out
def stress_score(rows):
 out={}
 for operation in sorted(set(r['operation'] for r in rows)):
  rr=[r for r in rows if r['operation']==operation]
  out[operation]={}
  for name in METHODS:
   pairs=[(r['baseline']['value'][name],r['view']['value'][name]) for r in rr]
   ds=[abs(a-b) for a,b in pairs if a is not None and b is not None]
   st=sum(r['baseline']['status'][name]==r['view']['status'][name] for r in rr)
   out[operation][name]={'count':len(rr),'status_equal':st,'paired_available':len(ds),'max_abs_change':max(ds) if ds else None,'median_abs_change':float(np.median(ds)) if ds else None,'agreement':sum((a is None and b is None) or (a is not None and b is not None and abs(a-b)<=1e-9+1e-9*max(abs(a),abs(b))) for a,b in pairs)}
  out[operation]['f3_hash_equal']=sum(r['baseline']['f3_multiset']==r['view']['f3_multiset'] for r in rr)
 return out
def gates(s,st):
 families=[f for f in PROTOCOL['held'] if f!='noisy']
 cells=[s[f'{f}:768:{m}'] for f in families for m in DIST]
 measures=[(r['baseline']['value'][m],r['view']['value'][m]) for r in st if r['operation']=='scale' for m in DIST[:2]]
 ss=stress_score(st)
 return {'permutation': all(ss[o][m]['status_equal']==ss[o][m]['count']==ss[o][m]['agreement'] for o in ('perm','perm_cap') for m in METHODS) and all(ss[o]['f3_hash_equal']==ss[o][METHODS[0]]['count'] for o in ('perm','perm_cap')), 'native_global_scale':all((a is None)==(b is None) and (a is None or abs(a-b)<=1e-9+1e-7*max(abs(a),abs(b))) for a,b in measures),'coverage':all(c['available']>=.9*c['total'] for c in cells),'raw_accuracy':all(c.get('latent_D_discrepancy_MAE',math.inf)<=1. for c in cells),'calibration_transfer':all(c.get('calibrated_latent_D_discrepancy_MAE',math.inf)<=min(1.,c.get('latent_D_discrepancy_MAE',math.inf)) for c in cells)}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('phase',choices=['train','held']);ap.add_argument('--out',default='.')
 args=ap.parse_args();out=pathlib.Path(args.out);out.mkdir(parents=True,exist_ok=True)
 mod=load_core()
 if args.phase=='train':
  tr=base(mod,'TRAIN');dump(out/'train.json',tr);dump(out/'calibration.json',fit(tr))
 else:
  cal=json.loads((out/'calibration.json').read_text());assert sha(out/'train.json')==json.loads((out/'TRAIN_seal.json').read_text())['train_sha256'];assert sha(out/'calibration.json')==json.loads((out/'TRAIN_seal.json').read_text())['calibration_sha256']
  r=base(mod,'HELD');st=stress(mod);s=score(r,cal);ss=stress_score(st)
  dump(out/'held_rows.json',r);dump(out/'stress_rows.json',st);dump(out/'results.json',{'metrics':s,'stress':ss,'gates':gates(s,st),'counts':{'train':180,'held':len(r),'stress_pairs':len(st)}})
if __name__=='__main__':main()
