"""S107-C static spatial geometry. No pseudo-time or per-image publication."""
import os,sys,pathlib,hashlib,json,importlib.util,argparse
import numpy as np
from scipy.spatial.distance import pdist
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.svm import SVC
from sklearn.metrics import confusion_matrix
ROOT=pathlib.Path(__file__).resolve().parent
P=json.loads((ROOT/'protocol.json').read_text()); SEED=P['seed']
GROUPS=['LB_native','TwoNN_native','PCA95','LB_F3','TwoNN_F3']
CORE=pathlib.Path(os.environ.get('TLOG_V346',str(ROOT/'../../s104/root/deliver/TLog_V3_4_6_Universel_Candidate.py'))).resolve()
GRID=np.indices((8,8)).reshape(2,-1).T.astype(float)
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def dump(p,v):pathlib.Path(p).write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def mod():
 assert sha(CORE)==P['core_sha256']
 s=importlib.util.spec_from_file_location('tlogcmp',CORE);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m);return m
def load(f,n):
 a=np.loadtxt(f,delimiter=',',dtype=float)
 assert a.shape==(n,65) and np.isfinite(a).all() and np.equal(a,np.round(a)).all() and (a[:,:64]>=0).all() and (a[:,:64]<=16).all() and (a[:,64]>=0).all() and (a[:,64]<=9).all()
 assert np.all(np.any(a[:,:64]>0,axis=1))
 return a[:,:64],a[:,64].astype(int)
def shape(x):
 pts=GRID[x>0];w=x[x>0];a=[len(pts),float(sum(w)),*np.ptp(pts,axis=0)]
 for wt in [np.ones(len(pts)),w]:
  wt=wt/wt.sum();mu=wt@pts;z=pts-mu;cov=(z*wt[:,None]).T@z
  rad=np.sqrt(np.sum(z*z,axis=1))
  # Weighted mean/RMS radius distinct from unweighted quantiles.
  a.extend([*mu,cov[0,0],cov[0,1],cov[1,1],*np.linalg.eigvalsh(cov),wt@rad,np.sqrt(wt@(rad*rad))])
 q=pdist(pts);a.extend(np.quantile(q,[.1,.25,.5,.75,.9]) if len(q) else [0]*5)
 return np.asarray(a,float)
def geo(m,pts):
 a=m.levina_bickel_cloud_detail(pts);b=m.two_nn_points_detail(pts);c=m.s46_pca95_cloud_detail(pts);d=m.s80_f3_cloud_detail(pts,order='unordered',max_points=420,seed=0,k=10,theiler=0)
 v=[a['value'],b['value'],c['value'],c.get('rank_numerical'),d['LevinaBickel']['value'],d['TwoNN']['value']]
 st=[a['status'],b['status'],c['status'],c['status'],d['LevinaBickel']['status'],d['TwoNN']['status']]
 return np.array([np.nan if x is None else x for x in v],float),st
def extract(m,X):
 sh=[];g=[];statuses=[{} for _ in range(6)]
 for i,x in enumerate(X):
  sh.append(shape(x));v,st=geo(m,GRID[x>0]);g.append(v)
  for j,s in enumerate(st):statuses[j][s]=statuses[j].get(s,0)+1
  if i%500==0:print('extract',i,'/',len(X),flush=True)
 a=np.array(g);return {'RAW':X/16.,'SHAPE':np.array(sh),'LB_native':a[:,0:1],'TwoNN_native':a[:,1:2],'PCA95':a[:,2:4],'LB_F3':a[:,4:5],'TwoNN_F3':a[:,5:6]},statuses
def columns(arm):
 if arm=='RAW':return ['RAW']
 if arm=='SHAPE':return ['SHAPE']
 if arm=='SHAPE_ALL':return ['SHAPE']+GROUPS
 if arm=='RAW_SHAPE':return ['RAW','SHAPE']
 if arm=='RAW_SHAPE_ALL':return ['RAW','SHAPE']+GROUPS
 if arm.startswith('RAW_SHAPE_ALL_MINUS_'):return ['RAW','SHAPE']+[g for g in GROUPS if g!=arm.removeprefix('RAW_SHAPE_ALL_MINUS_')]
 return ['RAW','SHAPE',arm.removeprefix('RAW_SHAPE_')]
def matrix(features,arm):
 parts=columns(arm);a=np.column_stack([features[k] for k in parts]);return a
def fitprep(x):
 med=np.array([np.median(col[np.isfinite(col)]) if np.isfinite(col).any() else 0. for col in x.T]);mask=~np.isfinite(x)
 xx=np.where(mask,med,x);xx=np.column_stack([xx,mask.astype(float)])
 sc=StandardScaler().fit(xx);return med,sc
def prep(x,med,sc):
 mask=~np.isfinite(x);return sc.transform(np.column_stack([np.where(mask,med,x),mask.astype(float)]))
def fit_models(F,y):
 out={};seal={}
 for arm in P['comparators']:
  x=matrix(F,arm);med,sc=fitprep(x);xx=prep(x,med,sc)
  for name,cl in [('LR',LogisticRegression(C=1,max_iter=1000,random_state=SEED)),('ET',ExtraTreesClassifier(n_estimators=128,min_samples_leaf=1,max_features='sqrt',n_jobs=1,random_state=SEED)),*([('SVC',SVC(C=10,gamma='scale'))] if arm in ['RAW','RAW_SHAPE_ALL'] else [])]:
   cl.fit(xx,y);key=arm+'|'+name;out[key]=(med,sc,cl);h=hashlib.sha256(np.asarray(med,dtype='<f8').tobytes()+np.asarray(sc.mean_,dtype='<f8').tobytes()+np.asarray(sc.scale_,dtype='<f8').tobytes())
   # hash entire deterministic training predictions; no per-image output saved.
   pp=cl.predict(xx) if name=='SVC' else cl.predict_proba(xx);h.update(np.ascontiguousarray(pp).tobytes())
   seal[key]=h.hexdigest()
  print('fit',arm,flush=True)
 return out,seal
def metrics(y,p):
 yh=p.argmax(axis=1);one=np.eye(10)[y];e=np.sum((p-one)**2,axis=1)
 return {'accuracy':float(np.mean(yh==y)),'brier':float(e.mean()),'log_loss':float(-np.log(np.clip(p[np.arange(len(y)),y],1e-15,1)).mean()),'confusion':confusion_matrix(y,yh,labels=np.arange(10)).tolist()},e
def invariance(m):
 # No held digit transforms, known synthetic non-square cloud with continuous coordinates.
 rng=np.random.default_rng(SEED+9);pts=rng.uniform(size=(80,2))*[3,7];v0,s0=geo(m,pts); checks={}
 for name,q in [('permutation',pts[rng.permutation(len(pts))]),('translation',pts+[13,-8]),('homothety',pts*3.7),('rotation',pts@np.array([[.6,.8],[-.8,.6]]))]:
  v,s=geo(m,q);checks[name]={'value_equal':[bool(a==b or np.isclose(a,b,atol=1e-10,rtol=1e-10) or (np.isnan(a) and np.isnan(b))) for a,b in zip(v0,v)],'status_equal':[a==b for a,b in zip(s0,s)]}
 return checks
def coverage(F):
 return {g:{'available':int(np.isfinite(F[g]).all(axis=1).sum()),'total':len(F[g]),'per_column':np.isfinite(F[g]).sum(axis=0).astype(int).tolist()} for g in GROUPS}
def run(train,test,out,train_only=False):
 m=mod();X,y=load(train,3823);F,st=extract(m,X);models,seal=fit_models(F,y);s={'train_sha256':sha(train),'core_sha256':sha(CORE),'protocol_sha256':sha(ROOT/'protocol.json'),'model_prediction_preprocess_seals':seal,'train_coverage':coverage(F),'train_status':st}
 if train_only:dump(out,s);return
 assert json.loads((ROOT/'train_seal.json').read_text())==s
 X,y=load(test,1797);F,st=extract(m,X);pred={};errors={};metricsout={}
 for key,(med,sc,cl) in models.items():
  arm,name=key.split('|');xx=prep(matrix(F,arm),med,sc)
  if name=='SVC':
   yh=cl.predict(xx);metricsout[key]={'accuracy':float(np.mean(yh==y)),'confusion':confusion_matrix(y,yh,labels=np.arange(10)).tolist()}
  else:
   p=cl.predict_proba(xx);assert np.array_equal(cl.classes_,np.arange(10));metricsout[key],errors[key]=metrics(y,p)
 pairs={}
 for name in ['LR','ET']:
  for arm in P['comparators']:
   if arm=='RAW':continue
   base='RAW_SHAPE' if arm.startswith('RAW_SHAPE_') and not arm.startswith('RAW_SHAPE_ALL_MINUS') else 'RAW_SHAPE_ALL' if arm.startswith('RAW_SHAPE_ALL_MINUS') else 'RAW'
   ee=errors[base+'|'+name]-errors[arm+'|'+name]
   pairs[arm+'|'+name]={'base':base,'relative_brier_gain':float(ee.mean()/errors[base+'|'+name].mean()),'wins':int((ee>1e-12).sum()),'ties':int((abs(ee)<=1e-12).sum()),'losses':int((ee< -1e-12).sum())}
 def both(a,b,delta):return all((metricsout[b+'|'+name]['brier']-metricsout[a+'|'+name]['brier'])/metricsout[b+'|'+name]['brier']>=.02 and metricsout[a+'|'+name]['accuracy']>=metricsout[b+'|'+name]['accuracy']+delta for name in ['LR','ET'])
 cov=coverage(F);iv=invariance(m);gate={'shape_gain':both('RAW_SHAPE','RAW',0),'geometry_gain':both('RAW_SHAPE_ALL','RAW_SHAPE',.005),'strong_accuracy':metricsout['RAW_SHAPE_ALL|SVC']['accuracy']>=metricsout['RAW|SVC']['accuracy']+.005,'support':all(x['available']>=.9*x['total'] for x in cov.values()),'invariance':all(all(iv[o]['value_equal'][:4]) and all(iv[o]['status_equal'][:4]) for o in ['permutation','translation','homothety'])}
 dump(out,{'source':{'train_sha256':sha(train),'test_sha256':sha(test)},'n_train':3823,'n_test':1797,'test_class_counts':np.bincount(y,minlength=10).tolist(),'test_coverage':cov,'test_status':st,'test_metrics':metricsout,'paired_descriptive':pairs,'synthetic_invariance':iv,'gates':gate,'train_seal_sha256':sha(ROOT/'train_seal.json')})
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--train',required=True);a.add_argument('--test');a.add_argument('--out',required=True);a.add_argument('--train-only',action='store_true');q=a.parse_args();run(q.train,q.test,q.out,q.train_only)
