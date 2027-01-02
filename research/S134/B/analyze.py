"""Frozen group-based 29-field, six-role and joint geometry comparison."""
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
MARG={'mean','sd','q10','q50','q90','range','variance','positive_occupancy','skewness','excess_kurtosis'}
def numeric(v):return type(v) in (float,int) and math.isfinite(v)
def diff(a,b):
 if numeric(a) and numeric(b):return b-a
 if type(a)==str and type(b)==str:return a+'->'+b
 return None
def features(r):
 out={('meta','all','all','quant'):r['quant'],('meta','all','all','eps_declared'):r['eps']}
 for role,views in r['views'].items():
  for n,b in views.items():
   for k,v in b['direct'].items():out['direct',role,n,k]=v if b['status']!='REFUSED_PREFLIGHT' else None
   sd=out['direct',role,n,'sd'];out['direct',role,n,'variance']=sd*sd if numeric(sd) else None
   for k,v in b['fields'].items():out['field',role,n,k]=v['value'] if v['status'] in AVAILABLE else None
  for n1,n2 in zip(SCALES,SCALES[1:]):
   a,b=str(n1),str(n2)
   for typ,ro,n,k in list(out):
    if ro==role and n==a:out['direct_scale' if typ=='direct' else 'signed',role,a+'->'+b,k]=diff(out[typ,role,a,k],out[typ,role,b,k])
 for n in map(str,SCALES):
  for k in NAMES:
   out['cross','x0->x1',n,k]=diff(out['field','x0',n,k],out['field','x1',n,k])
   out['cross','x1->x0',n,k]=diff(out['field','x1',n,k],out['field','x0',n,k])
 for n,c in r['cloud'].items():
  u=c['unordered']
  for k in ('rank_numeric','rank_lower_declared'):out['joint','cloud',n,k]=u[k]
  for j,v in enumerate(u['sv_ratio']):out['joint','cloud',n,'sv_ratio_'+str(j)]=v
  for k in ('TwoNN','LevinaBickel'):out['joint','cloud',n,k]=u[k].get('value') if numeric(u[k].get('value')) else None
  for k,v in c['covariance'].items():out['joint','cov',n,k]=v
  for k,v in c['temporal_crosslag'].items():out['joint','temporal',n,k]=v
 return out
def init(path):
 global ROW,X,Y,G,DEV,CAL,HELD,TRANSFER,Q
 ROW=json.loads(Path(path).read_text());X=[features(r) for r in ROW];G=np.array([r['group'] for r in ROW]);sp=np.array([r['split'] for r in ROW])
 Y={'D':np.array([r['high'] for r in ROW]),'ORDER':np.array([r['order'] for r in ROW])}
 # Shared qualification across methods: at least one available window per
 # role; exact 10-column cloud also required by underlying complete input.
 Q=np.array([all(any(b['status']!='REFUSED_PREFLIGHT' for b in v.values()) for v in r['views'].values()) for r in ROW])
 DEV=np.where((sp=='DEV')&Q)[0];CAL=np.where(sp=='CAL')[0];HELD=np.where(sp=='HELD')[0];TRANSFER=np.where(sp=='TRANSFER')[0]
def keys(mode):
 cols=sorted(X[0]);meta=[k for k in cols if k[0]=='meta'];direct=[k for k in cols if k[0].startswith('direct')];est=[k for k in cols if k[0]=='field'];sign=[k for k in cols if k[0] in ('signed','cross')];joint=[k for k in cols if k[0]=='joint']
 if mode=='MARG':return meta+[k for k in direct if k[-1] in MARG]
 if mode=='SERIES':return meta+direct
 if mode=='SERIES29':return meta+direct+est
 if mode=='SIGN':return meta+direct+est+sign
 if mode=='JOINT':return meta+direct+joint
 if mode=='JOINT29':return meta+direct+joint+est+sign
 if mode.startswith('IND_'):return meta+direct+[k for k in est+sign if k[-1]==mode[4:]]
 selected=set(mode[4:].split('+'))
 c4=lambda f:f.startswith(('lag','diffvar')) or f in ('increment_sd','drift_linear','drift_cubic')
 return meta+[k for k in direct if ('C1' in selected and k[-1] in MARG) or ('C4' in selected and c4(k[-1]))]+[k for k in est+sign if any(c in selected and k[-1] in fs for c,fs in FAMILIES.items())]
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
def stats(p,idx,task):
 q=Q[idx];yy=Y[task][idx][q];p=p[q];loss=(p-yy)**2;pred=p>.5
 return {'Brier':float(loss.mean()) if len(loss) else None,'accuracy':float(np.mean(pred==yy)) if len(loss) else None,'qualified':int(q.sum()),'coverage':float(q.mean())}
def run(mode):
 idx=np.r_[CAL,HELD,TRANSFER];a,b=design(keys(mode),DEV,idx);out={}
 for task in ('D','ORDER'):
  out[task]={}
  for typ,m in [('LR',LogisticRegression(C=.2,max_iter=2000,random_state=134)),('ET',ExtraTreesClassifier(n_estimators=64,min_samples_leaf=2,random_state=134,n_jobs=1))]:
   m.fit(a,Y[task][DEV]);p=m.predict_proba(b)[:,1]
   out[task][typ]={s:stats(pp,i,task)|{'probabilities':pp.tolist()} for s,pp,i in zip(('CAL','HELD','TRANSFER'),np.split(p,np.cumsum([len(CAL),len(HELD)])),(CAL,HELD,TRANSFER))}
 return mode,out
def gate(out,x,y,task,t):
 q=Q[HELD];yy=Y[task][HELD];g=G[HELD]
 a,b=[(np.array(out[k][task][t]['HELD']['probabilities'])-yy)**2 for k in (x,y)];d=a-b
 v=np.array([d[(g==gg)&q].mean() for gg in sorted(set(g[q]))]);rng=np.random.default_rng(1340208);draw=v[rng.integers(len(v),size=(4000,len(v)))].mean(1);ci=np.quantile(draw,[.05/24,1-.05/24])
 return {'gain':float(v.mean()),'bounds':ci.tolist(),'common_groups':len(v),'passes':bool(ci[0]>0)}
def main():
 p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output',type=Path);p.add_argument('--workers',type=int,default=2);a=p.parse_args()
 cs=['C1','C2','C3','C4','C5','C6'];modes=['MARG','SERIES','SERIES29','SIGN','JOINT','JOINT29']+['IND_'+f for f in NAMES]+['FAM_'+'+'.join(r) for n in range(1,7) for r in itertools.combinations(cs,n)]
 out={}
 with ProcessPoolExecutor(max_workers=a.workers,initializer=init,initargs=(str(a.input),)) as ex:
  for i,(k,v) in enumerate(ex.map(run,modes),1):
   out[k]=v
   if i%14==0:print(i,flush=True)
 init(str(a.input));gates={}
 for task,contrasts in [('D',[('MARG','SERIES'),('SERIES','SERIES29'),('SERIES29','SIGN'),('SIGN','JOINT')]),('ORDER',[('MARG','SERIES'),('SERIES','SERIES29')])]:
  for x,y in contrasts:
   g={t:gate(out,x,y,task,t) for t in ('LR','ET')};g['joint']=all(v['passes'] for v in g.values());gates[task+'_'+x+'->'+y]=g
 chosen={task:{t:min((k for k in out if k.startswith(('IND_','FAM_'))),key=lambda k:(out[k][task][t]['CAL']['Brier'],k)) for t in ('LR','ET')} for task in ('D','ORDER')}
 dump(a.output,{'models':out,'fits':len(modes)*4,'gates':gates,'chosen_CAL':chosen,'scope':'synthetic structural rank and imposed ordering; not physical dimension or causal inference'})
if __name__=='__main__':main()
