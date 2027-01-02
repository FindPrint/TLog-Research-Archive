"""Leakage-guarded classical + F3 family/individual comparison and signed cascade audit."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,collections,itertools,json,math
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from run import WORLDS,FAMILIES,FIELDS,SCALES,sha,dump
AVAILABLE={'AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY'}
ROW=X=Y=G=TRAIN=CAL=HELD=None
def num(v):return isinstance(v,(float,int)) and not isinstance(v,bool) and math.isfinite(v)
def value(f):return f['value'] if f['status'] in AVAILABLE else None
def diff(x,y):
 if num(x) and num(y):return y-x if math.isfinite(y-x) else None
 if isinstance(x,str) and isinstance(y,str):return x+'->'+y
 return None
def features(w):
 d={}
 for ep,rows in enumerate(w['epochs']):
  for j,r in enumerate(rows):
   for k,v in r['TIME'].items():d['TIME',ep,j,'X',k]=v
   for k,v in r['MIX'].items():d['MIX',ep,j,'JOINT',k]=v
   for flux,vals in r['MIX_TEMP'].items():
    for k,v in vals.items():d['MIX',ep,j,flux,k]=v
   for k,v in r['TRANS'].items():d['TRANS',ep,j,'JOINT',k]=v
   for k,v in r['TIME29']['fields'].items():d['TIME29',ep,j,'X',k]=value(v)
   for flux,vals in r['MIX29'].items():
    for k,v in vals['fields'].items():d['MIX29',ep,j,flux,k]=value(v)
 # Signed changes from before→after at fixed scale, and successive windows at same epoch.
 orig=dict(d)
 for (v,ep,j,f,k),x in orig.items():
  if ep==0:d[v+'_EPOCH',0,j,f,k]=diff(x,orig[v,1,j,f,k])
  if j<2:d[v+'_SCALE',ep,j,f,k]=diff(x,orig[v,ep,j+1,f,k])
 return d
def init(path):
 global ROW,X,Y,G,TRAIN,CAL,HELD
 e=json.loads(Path(path).read_text());ROW=[{'group':g['group'],'split':g['split']}|w for g in e['groups'] for w in g['worlds']]
 X=[features(w) for w in ROW];Y=np.array([WORLDS.index(w['world']) for w in ROW]);G=np.array([w['group'] for w in ROW])
 ss=np.array([w['split'] for w in ROW]);TRAIN=np.flatnonzero(ss=='DEV');CAL=np.flatnonzero(ss=='CAL');HELD=np.flatnonzero(ss=='HELD')
def cols(mode):
 keys=sorted(X[0])
 def base(name):return [k for k in keys if k[0] in (name,name+'_EPOCH',name+'_SCALE')]
 if mode in ('BASE_TIME','BASE_MIX','BASE_TRANS'):return base(mode[5:])
 if mode=='BASE_MIX+29':return base('MIX')+[k for k in keys if k[0]=='MIX29']
 if mode=='BASE_MIX+SIGN':return base('MIX')+[k for k in keys if k[0].startswith('MIX29')]
 if mode=='BASE_TIME+29':return base('TIME')+[k for k in keys if k[0]=='TIME29']
 fs=sum((FAMILIES[f] for f in mode[4:].split('+')),[]) if mode.startswith('FAM_') else [mode[4:]]
 return base('MIX')+[k for k in keys if k[0]=='MIX29' and k[-1] in fs]
def design(columns,train,test):
 a=[];b=[];counts=collections.Counter()
 for k in columns:
  x=[X[i][k] for i in train];y=[X[i][k] for i in test]
  if k[-1]=='SpectralRegime':
   cats=sorted({v for v in x if isinstance(v,str)})
   for c in cats:a.append([v==c for v in x]);b.append([v==c for v in y]);counts['category']+=1
   a.append([isinstance(v,str) and v not in cats for v in x]);b.append([isinstance(v,str) and v not in cats for v in y])
   a.append([v is None for v in x]);b.append([v is None for v in y]);continue
  a.append([not num(v) for v in x]);b.append([not num(v) for v in y]);counts['mask']+=1
  v=np.asarray([z for z in x if num(z)],float)
  if not len(v):counts['unavailable']+=1;continue
  floor=32*np.spacing(np.max(np.abs(v)));q=np.quantile(v,[.25,.75]);den=next((z for z in (q[1]-q[0],np.std(v),np.ptp(v)) if math.isfinite(z) and z>floor),None)
  if den is None:counts['unresolved']+=1;continue
  c=np.median(v)
  def cv(z):return (z-c)/den if num(z) else 0.
  aa=[cv(z) for z in x];bb=[cv(z) for z in y]
  if not all(math.isfinite(z) for z in aa+bb):raise ValueError(k)
  a.append(aa);b.append(bb);counts['numeric']+=1
 return np.array(a,float).T,np.array(b,float).T,dict(counts)
def model(t):return LogisticRegression(C=.2,max_iter=2000,random_state=135) if t=='LR' else ExtraTreesClassifier(n_estimators=64,min_samples_leaf=2,max_features=1.,random_state=135,n_jobs=1)
def loss(y,p):return ((np.eye(5)[y]-p)**2).sum(1)
def stat(y,p):
 c=np.zeros((5,5),int);np.add.at(c,(y,p.argmax(1)),1)
 return {'n':len(y),'brier':float(loss(y,p).mean()),'accuracy':float(np.mean(y==p.argmax(1))),'confusion':c.tolist()}
def fit(mode):
 cc=cols(mode);a,b,c=design(cc,TRAIN,CAL);tr=np.r_[TRAIN,CAL];aa,bb,dd=design(cc,tr,HELD);out={}
 for t in ('LR','ET'):
  mc=model(t).fit(a,Y[TRAIN]);pc=mc.predict_proba(b);m=model(t).fit(aa,Y[tr]);p=m.predict_proba(bb)
  out[t]={'CAL':stat(Y[CAL],pc),'HELD':stat(Y[HELD],p)|{'probabilities':p.tolist()},'CAL_repr':c,'HELD_repr':dd}
 return mode,out
def cascade(e):
 # Null calibrator: per-slot DEV BASE difference scale; CAL maximum over all slots per group.
 slots=[(f,k,j) for f in ('X','Y','Z') for k in FIELDS for j in range(3)]
 def changes(w):
  d={}
  for f,k,j in slots:
   x=value(w['epochs'][0][j]['MIX29'][f]['fields'][k]);y=value(w['epochs'][1][j]['MIX29'][f]['fields'][k]);d[f,k,j]=diff(x,y)
  return d
 by={g['group']:{w['world']:changes(w) for w in g['worlds']} for g in e['groups']}
 scale={}
 for s in slots:
  v=np.array([by[g['group']]['BASE'][s] for g in e['groups'] if g['split']=='DEV' and num(by[g['group']]['BASE'][s])],float)
  if not len(v):continue
  q=np.quantile(v,[.25,.75]);den=q[1]-q[0];floor=32*np.spacing(np.max(np.abs(v)))
  if math.isfinite(den) and den>floor:scale[s]=float(den)
 def score(d):return max((abs(d[s])/v for s,v in scale.items() if num(d[s])),default=0.)
 cal=[score(by[g['group']]['BASE']) for g in e['groups'] if g['split']=='CAL'];rank=math.ceil(9*.875);threshold=sorted(cal)[rank-1]
 result={'eligible_slots':len(scale),'all_slots':len(slots),'scale':{'|'.join(map(str,k)):v for k,v in scale.items()},'cal_scores':cal,'cal_rank':rank,'threshold':threshold,'held':[]}
 for g in e['groups']:
  if g['split']!='HELD':continue
  for w in g['worlds']:
   d=by[g['group']][w['world']];alerts={s:int(np.sign(d[s])) for s,v in scale.items() if num(d[s]) and abs(d[s])/v>threshold}
   raw={s:int(np.sign(z)) for s,z in d.items() if num(z) and z!=0}
   # Oppositions at equal flux/scale, distinct entries; exact identities flagged separately.
   pairs=[];rawpairs=[]
   for f in ('X','Y','Z'):
    for j in range(3):
     for A,B in itertools.combinations(FIELDS,2):
      a=(f,A,j);b=(f,B,j)
      for src,dst in [(alerts,pairs),(raw,rawpairs)]:
       if a in src and b in src and src[a]*src[b]<0:
        dep=set((A,B)) in ({'Hurst','DFA_Dim'},{'SpectralDimensionBruteInfo','SpectralBeta'},{'SpectralDimension','SpectralBeta'})
        dst.append([f,j,A,B,src[a],src[b],dep])
   first={}
   for f,k,j in slots:
    if (f,k,j) in alerts and (f,k) not in first:first[f,k]=j
   seq=[]
   for f,k,j in sorted(alerts):
    if first[f,k]==j:seq.append([f,k,j,alerts[f,k,j]])
   result['held'].append({'group':g['group'],'world':w['world'],'max_score':score(d),'alerts':[list(s)+[v] for s,v in sorted(alerts.items())],'first':seq,'oppositions':pairs,'raw_oppositions':rawpairs,'category_transitions':[list(s)+[v] for s,v in d.items() if isinstance(v,str)]})
 return result
def main():
 p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--output',required=True);p.add_argument('--workers',type=int,default=2);a=p.parse_args();assert 1<=a.workers<=2
 modes=['BASE_TIME','BASE_TRANS','BASE_MIX','BASE_MIX+29','BASE_MIX+SIGN','BASE_TIME+29']+['FAM_'+'+'.join(z) for n in range(1,5) for z in itertools.combinations(FAMILIES,n)]+['IND_'+f for f in FIELDS]
 results={}
 with ProcessPoolExecutor(a.workers,initializer=init,initargs=(a.evidence,)) as ex:
  for i,(k,v) in enumerate(ex.map(fit,modes),1):
   results[k]=v
   if i%10==0:print('variants',i,flush=True)
 init(a.evidence);rng=np.random.default_rng(13502272);g=G[HELD];idx=rng.integers(len(set(g)),size=(5000,len(set(g))));gates=[]
 for A,B in [('BASE_TIME','BASE_MIX'),('BASE_MIX','BASE_MIX+29'),('BASE_MIX+29','BASE_MIX+SIGN')]:
  for t in ('LR','ET'):
   pa=np.array(results[A][t]['HELD']['probabilities']);pb=np.array(results[B][t]['HELD']['probabilities']);d=loss(Y[HELD],pa)-loss(Y[HELD],pb);per=np.array([d[g==k].mean() for k in sorted(set(g))]);lo,hi=np.quantile(per[idx].mean(1),[.05/12,1-.05/12])
   gates.append({'A':A,'B':B,'model':t,'difference':float(per.mean()),'CI':[float(lo),float(hi)],'gate':bool(lo>0)})
 selected={t:min((z for z in modes if z.startswith('FAM_')),key=lambda z:(results[z][t]['CAL']['brier'],z)) for t in ('LR','ET')}
 # Ensure exact alias pairs cannot be separated by passive feature pipelines; check all probabilities.
 alias={}
 for v in modes:
  for t in ('LR','ET'):
   p=np.array(results[v][t]['HELD']['probabilities'])
   alias[v+'|'+t]={'REV_FRAME_max_diff':float(np.max(np.abs(p[2::5]-p[4::5]))),'TIME_BASE_REV_DIM_FRAME_max':float(max(np.max(np.abs(p[0::5]-p[j::5])) for j in (2,3,4))) if v in ('BASE_TIME','BASE_TIME+29') else None,'TRANS_BASE_SLOW_REV_FRAME_max':float(max(np.max(np.abs(p[0::5]-p[j::5])) for j in (1,2,4))) if v=='BASE_TRANS' else None}
 e=json.loads(Path(a.evidence).read_text());dump(a.output,{'source_sha':sha(a.evidence),'variants':results,'gates':gates,'CAL_selected_family':selected,'alias_predictions':alias,'cascade':cascade(e)})
if __name__=='__main__':main()
