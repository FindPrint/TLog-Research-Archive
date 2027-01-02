"""Frozen passive comparison. No D or a fed to learned feature models."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,collections,itertools,json,math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy.linalg import solve_triangular
from scipy.special import logsumexp
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from generate import SCALES,DIMS,TRAIN_A,chol,label
from measure import AVAILABLE,dump
FAMILIES={'C2':['Higuchi','Katz','Petrosian','Sevcik','BoxCounting','DFA_Dim','PermutationEntropy'],
          'C3':['CorrelationD2','InformationD1','TwoNN','VisibilityGraph','FisherInfo'],
          'C5':['LevinaBickel','PCAIntrinsic95','LocalPCA','GraphDimension','MFA_Dim','LZ76_Witness'],
          'C6':['SpectralBeta','SpectralR2','SpectralDimension','SpectralDimensionBruteInfo','SpectralRegime','Hurst','HurstRS_Raw','SampleEn','MaxLyapunov','MultifractalDeltaAlpha','SingularityFmax']}
NAMES=[f for fam in FAMILIES.values() for f in fam]
def numeric(x):return type(x) in (int,float) and math.isfinite(x)
def delta(a,b):
 if numeric(a) and numeric(b):return b-a
 if type(a)==str and type(b)==str:return a+'->'+b
 return None
def features(row):
 x={('direct','meta','dt'):row['dt']}
 for n,b in row['views'].items():
  for k,v in b['direct'].items():x['direct',n,k]=v if b['status']!='REFUSED_PREFLIGHT' else None
  sd=x['direct',n,'sd'];x['direct',n,'variance']=sd*sd if numeric(sd) else None
  for f,z in b['fields'].items():x['field',n,f]=z['value'] if z['status'] in AVAILABLE else None
 for a,b in zip(SCALES,SCALES[1:]):
  a,b=str(a),str(b)
  for k in list(x):
   if k[1]==a:
    x['direct_scale' if k[0]=='direct' else 'signed',a+'->'+b,k[2]]=delta(x[k],x[k[0],b,k[2]])
 return x
def init(path):
 global ROW,X,Y,S,Q,DEV,CAL,HELD,TRANSFER,ALIAS,NULL
 ROW=json.loads(Path(path).read_text());X=[features(r) for r in ROW]
 Y=np.array([r['label'] for r in ROW]);S=np.array([r['split'] for r in ROW]);Q=np.array([r['qualified'] for r in ROW])
 DEV=np.where((S=='DEV')&Q)[0];CAL=np.where(S=='CAL')[0];HELD=np.where(S=='HELD')[0];TRANSFER=np.where(S=='TRANSFER')[0];ALIAS=np.where(S=='ALIAS')[0];NULL=np.where(S=='NULL')[0]
def keys_for(mode):
 cols=sorted(X[0]);base=[k for k in cols if k[0].startswith('direct')];est=[k for k in cols if k[0]=='field'];sign=[k for k in cols if k[0]=='signed']
 if mode=='CSD':return [k for k in base if k[2] in ('variance','lag1','dt')]
 if mode=='BASE':return base
 if mode=='BASE29':return base+est
 if mode=='BASE29_SIGNED':return base+est+sign
 if mode.startswith('FAM_'):names=sum([FAMILIES[f] for f in mode[4:].split('+')],[])
 else:names=[mode[4:]]
 return base+[k for k in est if k[2] in names]
def design(cols,tr,te):
 va=[];vb=[]
 for k in cols:
  a=[X[i][k] for i in tr];b=[X[i][k] for i in te]
  if k[2]=='SpectralRegime':
   cats=sorted(set(v for v in a if type(v)==str))
   for c in cats:va.append([v==c for v in a]);vb.append([v==c for v in b])
   va.append([type(v)==str and v not in cats for v in a]);vb.append([type(v)==str and v not in cats for v in b])
   va.append([v is None for v in a]);vb.append([v is None for v in b])
  else:
   aa=np.array([v for v in a if numeric(v)],float)
   va.append([not numeric(v) for v in a]);vb.append([not numeric(v) for v in b])
   if not len(aa):continue
   span=float(np.ptp(aa));floor=32*np.spacing(max(abs(aa)))
   if not math.isfinite(span) or span<=floor:continue
   center=float(np.median(aa))
   va.append([(v-center)/span if numeric(v) else 0. for v in a]);vb.append([(v-center)/span if numeric(v) else 0. for v in b])
 return np.array(va,float).T,np.array(vb,float).T
def stats(p,ids):
 qual=Q[ids];p=p[qual];ids=ids[qual];y=Y[ids];loss=np.mean((p-np.eye(3)[y])**2,axis=1)
 pred=np.argmax(p,axis=1);cm=np.zeros((3,3),int)
 for a,b in zip(y,pred):cm[a,b]+=1
 return {'n':len(ids),'coverage':float(qual.mean()),'Brier':float(loss.mean()) if len(loss) else None,'accuracy':float(np.mean(y==pred)) if len(loss) else None,'confusion':cm.tolist(),'class_Brier':[float(loss[y==k].mean()) if (y==k).any() else None for k in range(3)]}
def run(mode):
 sel=np.r_[CAL,HELD,TRANSFER,ALIAS,NULL];x,z=design(keys_for(mode),DEV,sel);out={}
 for typ,m in [('LR',LogisticRegression(C=.2,max_iter=2000,random_state=132)),('ET',ExtraTreesClassifier(n_estimators=96,min_samples_leaf=2,random_state=132,n_jobs=1))]:
  m.fit(x,Y[DEV]);p=m.predict_proba(z);assert m.classes_.tolist()==[0,1,2]
  chunks=np.split(p,np.cumsum([len(CAL),len(HELD),len(TRANSFER),len(ALIAS)]))
  out[typ]={s:stats(pp,ids)|{'probabilities':pp.tolist()} for s,pp,ids in zip(('CAL','HELD','TRANSFER','ALIAS','NULL'),chunks,(CAL,HELD,TRANSFER,ALIAS,NULL))}
 return mode,out
def physics(raw):
 # Shape/candidate grid known from protocol; no held truth supplied.
 rr={c:sorted(set(D/a for D in DIMS for a in TRAIN_A if label(D,a)==c)) for c in range(3)}
 out={}
 for sp,ids in [('CAL',CAL),('HELD',HELD),('TRANSFER',TRANSFER),('ALIAS',ALIAS),('NULL',NULL)]:
  probs=[]
  for i in ids:
   x=raw['observed'][i];dt=float(raw['dt'][i]);ls=[]
   for c in range(3):
    l=[]
    for r in rr[c]:
     L=chol(r,dt);z=solve_triangular(L,x,lower=True)
     l.append(-.5*float(z@z)-float(np.log(np.diag(L)).sum()))
    ls.append(logsumexp(l)-math.log(len(l)))
   probs.append(np.exp(ls-logsumexp(ls)))
  pp=np.array(probs)
  out[sp]=stats(pp,ids)|{'probabilities':pp.tolist()}
 return out
def gate(a,b):
 y=Y[HELD];q=Q[HELD];loss=lambda p:np.mean((np.array(p)-np.eye(3)[y])**2,axis=1)
 d=(loss(a['probabilities'])-loss(b['probabilities']))[q]
 rng=np.random.default_rng(1320208);draw=d[rng.integers(len(d),size=(4000,len(d)))].mean(axis=1)
 ci=np.quantile(draw,[.05/12,1-.05/12])
 return {'gain':float(d.mean()),'bounds':ci.tolist(),'passes':bool(ci[0]>0)}
def main():
 p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('raw',type=Path);p.add_argument('output',type=Path);p.add_argument('--workers',type=int,default=2);a=p.parse_args()
 modes=['CSD','BASE','BASE29','BASE29_SIGNED']+['FAM_'+'+'.join(r) for n in range(1,5) for r in itertools.combinations(FAMILIES,n)]+['IND_'+f for f in NAMES]
 out={}
 with ProcessPoolExecutor(max_workers=a.workers,initializer=init,initargs=(str(a.input),)) as ex:
  for i,(key,val) in enumerate(ex.map(run,modes),1):
   out[key]=val
   if i%12==0:print(i,flush=True)
 init(str(a.input));phys=physics(np.load(a.raw,allow_pickle=False))
 gates={}
 for m,n in [('CSD','BASE'),('BASE','BASE29'),('BASE29','BASE29_SIGNED')]:
  g={t:gate(out[m][t]['HELD'],out[n][t]['HELD']) for t in ('LR','ET')};g['joint']=all(v['passes'] for v in g.values());gates[m+'->'+n]=g
 chosen={t:min((m for m in modes if m.startswith(('FAM_','IND_'))),key=lambda m:(out[m][t]['CAL']['Brier'],m)) for t in ('LR','ET')}
 dump(a.output,{'models':out,'fits':2*len(modes),'gates':gates,'chosen_CAL':chosen,'physics':phys,'scope':'synthetic passive prediction of ideal continuum first-moment class; no real physical regime'})
if __name__=='__main__':main()
