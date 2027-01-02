"""Group-held passive/active comparison and every C1–C6 combination."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,itertools,json,math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from generate import SCALES
from measure import AVAILABLE,dump
FAMILIES={'C2':['Higuchi','Katz','Petrosian','Sevcik','BoxCounting','DFA_Dim','PermutationEntropy'],
          'C3':['CorrelationD2','InformationD1','TwoNN','VisibilityGraph','FisherInfo'],
          'C5':['LevinaBickel','PCAIntrinsic95','LocalPCA','GraphDimension','MFA_Dim','LZ76_Witness'],
          'C6':['SpectralBeta','SpectralR2','SpectralDimension','SpectralDimensionBruteInfo','SpectralRegime','Hurst','HurstRS_Raw','SampleEn','MaxLyapunov','MultifractalDeltaAlpha','SingularityFmax']}
NAMES=[f for x in FAMILIES.values() for f in x]
PACKS={'RAW':('RAW',),'RED':('RAW','RED'),'PULSE':('RAW','PULSE')}
def numeric(v):return type(v) in (float,int) and math.isfinite(v)
def diff(a,b):
 if numeric(a) and numeric(b):return b-a
 if type(a)==str and type(b)==str:return a+'->'+b
 return None
def features(r):
 out={('meta','all','all',k):r[k] for k in ('q','L','dt','resolution')}
 for role,views in r['views'].items():
  for n,b in views.items():
   for k,v in b['direct'].items():out['direct',role,n,k]=v if b['status']!='REFUSED_PREFLIGHT' else None
   sd=out['direct',role,n,'sd'];out['direct',role,n,'variance']=sd*sd if numeric(sd) else None
   for k,v in b['fields'].items():out['field',role,n,k]=v['value'] if v['status'] in AVAILABLE else None
  for n1,n2 in zip(SCALES,SCALES[1:]):
   a,b=str(n1),str(n2)
   for typ,ro,n,k in list(out):
    if ro==role and n==a:
     out['direct_scale' if typ=='direct' else 'signed',role,a+'->'+b,k]=diff(out[typ,role,a,k],out[typ,role,b,k])
 for ro in ('RED','PULSE'):
  for n in map(str,SCALES):
   for k in NAMES:
    out['cross','RAW+'+ro,n,k]=diff(out['field','RAW',n,k],out['field',ro,n,k])
 return out
def init(path):
 global ROW,X,Y,S,G,DEV,CAL,HELD,TRANSFER,Q
 ROW=json.loads(Path(path).read_text());X=[features(r) for r in ROW];Y=np.array([r['label'] for r in ROW]);S=np.array([r['split'] for r in ROW]);G=np.array([r['group'] for r in ROW])
 DEV=np.where(S=='DEV')[0];CAL=np.where(S=='CAL')[0];HELD=np.where(S=='HELD')[0];TRANSFER=np.where(S=='TRANSFER')[0]
 Q={name:np.array([all(any(b['status']!='REFUSED_PREFLIGHT' for b in r['views'][role].values()) for role in roles) for r in ROW]) for name,roles in PACKS.items()}
def keys(pack,mode):
 roles=PACKS[pack]
 direct=[k for k in sorted(X[0]) if k[0].startswith('direct') and k[1] in roles]
 est=[k for k in sorted(X[0]) if k[0]=='field' and k[1] in roles]
 signed=[k for k in sorted(X[0]) if (k[0]=='signed' and k[1] in roles) or (k[0]=='cross' and all(ro in roles for ro in k[1].split('+')))]
 meta=[k for k in sorted(X[0]) if k[0]=='meta']
 if mode=='CSD':return meta+[k for k in direct if k[-1] in ('variance','lag1')]
 if mode=='PHYS':return meta+[k for k in direct if k[-1].startswith(('qband_','return_','positive_return','lag','diffvar'))]
 if mode=='BASE':return meta+direct
 if mode=='BASE29':return meta+direct+est
 if mode=='SIGN':return meta+direct+est+signed
 if mode.startswith('IND_'):return meta+direct+[k for k in est+signed if k[-1]==mode[4:]]
 selected=set(mode[4:].split('+'))
 c1=lambda f:f in ('mean','sd','q10','q50','q90','range','variance','positive_occupancy','zero_crossing_rate')
 c4=lambda f:f.startswith(('lag','return_','qband_','positive_return','diffvar')) or f in ('increment_sd','drift_linear','drift_cubic')
 return meta+[k for k in direct if ('C1' in selected and c1(k[-1])) or ('C4' in selected and c4(k[-1]))]+[k for k in est+signed if any(c in selected and k[-1] in fs for c,fs in FAMILIES.items())]
def design(cols,tr,te):
 a0=[];b0=[]
 for k in cols:
  a=[X[i][k] for i in tr];b=[X[i][k] for i in te]
  if k[-1]=='SpectralRegime':
   cats=sorted(set(v for v in a if type(v)==str))
   for c in cats:a0.append([v==c for v in a]);b0.append([v==c for v in b])
   a0.append([type(v)==str and v not in cats for v in a]);b0.append([type(v)==str and v not in cats for v in b])
   a0.append([v is None for v in a]);b0.append([v is None for v in b])
  else:
   aa=np.array([v for v in a if numeric(v)],float)
   a0.append([not numeric(v) for v in a]);b0.append([not numeric(v) for v in b])
   if not len(aa):continue
   span=float(np.ptp(aa));floor=32*np.spacing(max(abs(aa)))
   if not math.isfinite(span) or span<=floor:continue
   center=float(np.median(aa))
   a0.append([(v-center)/span if numeric(v) else 0. for v in a]);b0.append([(v-center)/span if numeric(v) else 0. for v in b])
 return np.array(a0,float).T,np.array(b0,float).T
def stats(probs,idx,pack):
 q=Q[pack][idx];y=Y[idx][q];p=probs[q];loss=np.mean((p-np.eye(3)[y])**2,axis=1)
 cm=np.zeros((3,3),int);np.add.at(cm,(y,np.argmax(p,axis=1)),1)
 return {'Brier':float(loss.mean()) if len(loss) else None,'coverage':float(q.mean()),'qualified':int(q.sum()),'confusion':cm.tolist(),'accuracy':float(np.mean(y==np.argmax(p,axis=1))) if len(loss) else None}
def run(arg):
 pack,mode=arg;dev=DEV[Q[pack][DEV]];idx=np.r_[CAL,HELD,TRANSFER];x,z=design(keys(pack,mode),dev,idx);out={}
 for typ,m in [('LR',LogisticRegression(C=.2,max_iter=2000,random_state=133)),('ET',ExtraTreesClassifier(n_estimators=64,min_samples_leaf=2,random_state=133,n_jobs=1))]:
  m.fit(x,Y[dev]);p=m.predict_proba(z);assert m.classes_.tolist()==[0,1,2]
  out[typ]={s:stats(pp,i,pack)|{'probabilities':pp.tolist()} for s,pp,i in zip(('CAL','HELD','TRANSFER'),np.split(p,np.cumsum([len(CAL),len(HELD)])),(CAL,HELD,TRANSFER))}
 return pack+'_'+mode,out
def gate(out,x,y,t):
 p0,p1=x.split('_')[0],y.split('_')[0];q=Q[p0][HELD]&Q[p1][HELD]
 y0=Y[HELD];loss=lambda p:np.mean((np.array(p)-np.eye(3)[y0])**2,axis=1)
 ds=loss(out[x][t]['HELD']['probabilities'])-loss(out[y][t]['HELD']['probabilities'])
 g=G[HELD];v=np.array([ds[(g==i)&q].mean() for i in sorted(set(g[q]))])
 rng=np.random.default_rng(1330208);draw=v[rng.integers(len(v),size=(4000,len(v)))].mean(axis=1);ci=np.quantile(draw,[.05/16,1-.05/16])
 return {'gain':float(v.mean()),'bounds':ci.tolist(),'paired_groups':len(v),'common_qualified':int(q.sum()),'passes':bool(ci[0]>0)}
def main():
 p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output',type=Path);p.add_argument('--workers',type=int,default=2);a=p.parse_args()
 args=[(pack,m) for pack in PACKS for m in ('CSD','PHYS','BASE','BASE29','SIGN')]
 args += [('PULSE','IND_'+f) for f in NAMES]
 cs=['C1','C2','C3','C4','C5','C6'];args += [('PULSE','FAM_'+'+'.join(r)) for n in range(1,7) for r in itertools.combinations(cs,n)]
 out={}
 with ProcessPoolExecutor(max_workers=a.workers,initializer=init,initargs=(str(a.input),)) as e:
  for i,(k,v) in enumerate(e.map(run,args),1):
   out[k]=v
   if i%15==0:print(i,flush=True)
 init(str(a.input));gates={}
 for x,y in [('RED_BASE','PULSE_BASE'),('PULSE_BASE','PULSE_BASE29'),('PULSE_BASE29','PULSE_SIGN'),('PULSE_CSD','PULSE_PHYS')]:
  g={t:gate(out,x,y,t) for t in ('LR','ET')};g['joint']=all(v['passes'] for v in g.values());gates[x+'->'+y]=g
 chosen={t:min((k for k in out if k.startswith(('PULSE_IND_','PULSE_FAM_'))),key=lambda k:(out[k][t]['CAL']['Brier'],k)) for t in ('LR','ET')}
 dump(a.output,{'models':out,'fits':2*len(args),'gates':gates,'chosen_CAL':chosen,'scope':'synthetic finite-box latent ideal marginality labels; no physical regime certified'})
if __name__=='__main__':main()
