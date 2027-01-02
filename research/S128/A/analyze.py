"""DEV/cal only models, group bootstrap and independent signed timing audit."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,json,math,hashlib
from pathlib import Path
from collections import defaultdict,Counter
from itertools import combinations
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from generate import CUTS,LENS,PULSES
NAMES=['Higuchi','Katz','Petrosian','Sevcik','BoxCounting','DFA_Dim','PermutationEntropy','CorrelationD2','InformationD1','TwoNN','VisibilityGraph','FisherInfo','LevinaBickel','PCAIntrinsic95','LocalPCA','GraphDimension','MFA_Dim','LZ76_Witness','SpectralBeta','SpectralR2','SpectralDimension','SpectralDimensionBruteInfo','SpectralRegime','Hurst','HurstRS_Raw','SampleEn','MaxLyapunov','MultifractalDeltaAlpha','SingularityFmax']
AVAILABLE={'AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY'}
def number(x):return type(x) in (int,float) and math.isfinite(x)
def val(z):return z['value'] if z['status'] in AVAILABLE else None
def feat(r,c,mode):
 out={};eq=mode.startswith('PROBE_EQ')
 for n in LENS:
   if c<n or eq and n!=48:continue
   v=r['passive'][f'{c}/{n}']
   for f,x in v['direct'].items():
      if mode!='CSD' or f in ['mean','variance','lag1','slope']:out[f'p/{n}/d/{f}']=x
   if mode in ['F3','PROBE29','PROBE_EQ29']:
      for f,t in v['fields'].items():out[f'p/{n}/e/{f}']=val(t)
 if mode in ['PROBE','PROBE29','PROBE_EQ','PROBE_EQ29']:
    v=r['probe'][str(c)]
    for f,x in v['direct'].items():out[f'r/d/{f}']=x
    for f,x in v['recovery'].items():out[f'r/r/{f}']=x
    if mode.endswith('29'):
       for f,t in v['fields'].items():out[f'r/e/{f}']=val(t)
 return out
def encode(a,b):
 keys=sorted(a[0]);x=[];y=[];count=Counter()
 for k in keys:
    aa=[v[k] for v in a];bb=[v[k] for v in b]
    if k.endswith('/SpectralRegime'):
       cats=sorted(set(v for v in aa if isinstance(v,str)))
       for z in cats:x.append([v==z for v in aa]);y.append([v==z for v in bb])
       x.append([v is None or v not in cats for v in aa]);y.append([v is None or v not in cats for v in bb]);count['category']+=len(cats)
    else:
       x.append([not number(v) for v in aa]);y.append([not number(v) for v in bb])
       obs=np.array([v for v in aa if number(v)],float)
       if not len(obs):count['missing_columns']+=1;continue
       span=np.ptp(obs)
       if not span>32*np.spacing(max(abs(obs))):count['unresolved']+=1;continue
       m=np.median(obs);x.append([(v-m)/span if number(v) else 0 for v in aa]);y.append([(v-m)/span if number(v) else 0 for v in bb]);count['numeric']+=1
 X=np.array(x,float).T;Y=np.array(y,float).T
 assert np.isfinite(X).all() and np.isfinite(Y).all()
 return X,Y,dict(count)
def loss(y,p):return np.sum((np.eye(2)[y]-p)**2,axis=1)
def metrics(y,p,t):
 pred=np.argmax(p,axis=1);ac=np.max(p,axis=1)>=t if t is not None else np.zeros(len(y),bool)
 return dict(n=len(y),brier=float(np.mean(loss(y,p))),accuracy=float(np.mean(pred==y)),accepted=int(ac.sum()),errors_accepted=int(np.sum(ac&(pred!=y))),false_null=int(np.sum(ac&(y==0)&(pred==1))))
def select(y,p):
 options=[]
 for t in [0,.5,.6,.7,.8,.9]:
   q=metrics(y,p,t)
   if q['accepted'] and q['errors_accepted']/q['accepted']<=.2:options.append((-q['accepted'],t))
 return min(options)[1] if options else None
def main(src,out):
 rows=json.loads(src.read_text());sp={k:[r for r in rows if r['kind']=='principal' and r['split']==k] for k in ['DEV','CAL','HELD','TRANSFER']};alias=[r for r in rows if r['kind']=='alias']
 y={k:np.array([r['label'] for r in v]) for k,v in sp.items()};y['ALIAS']=np.array([r['label'] for r in alias])
 others=sp['CAL']+sp['HELD']+sp['TRANSFER']+alias
 res={};prob={}
 for cutoff in CUTS:
    modes=['CSD','BASE','F3']+(['PROBE','PROBE29','PROBE_EQ','PROBE_EQ29'] if cutoff<=128 else [])
    for mode in modes:
      a=[feat(r,cutoff,mode) for r in sp['DEV']];b=[feat(r,cutoff,mode) for r in others];X,Z,counts=encode(a,b)
      key=f'{cutoff}:{mode}';res[key]={};prob[key]={}
      for m,mdl in [('LR',LogisticRegression(C=.2,max_iter=2000,random_state=128)),('ET',ExtraTreesClassifier(n_estimators=64,min_samples_leaf=2,random_state=128,n_jobs=1))]:
        mdl.fit(X,y['DEV']);p=mdl.predict_proba(Z)
        pcs=np.split(p,np.cumsum([len(sp[k]) for k in ['CAL','HELD','TRANSFER']]))
        t=select(y['CAL'],pcs[0]);d={k:metrics(y[k],v,t) for k,v in zip(['CAL','HELD','TRANSFER','ALIAS'],pcs)}
        d['threshold_CAL']=t;d['counts']=counts;d['columns']=X.shape[1];d['max_scaled_train']=float(np.abs(X).max());d['max_scaled_test']=float(np.abs(Z).max());d['n_iter']=int(mdl.n_iter_[0]) if m=='LR' else None
        if cutoff<=128:
          assert np.array_equal(pcs[3][::2],pcs[3][1::2])
        res[key][m]=d;prob[key][m]={k:v.tolist() for k,v in zip(['CAL','HELD','TRANSFER','ALIAS'],pcs)}
 def bootstrap(a,b):
   delta=loss(y['HELD'],a)-loss(y['HELD'],b);g=defaultdict(list)
   for r,d in zip(sp['HELD'],delta):g[(r['family'],r['group'])].append(d)
   rng=np.random.default_rng(1280208);bb=[]
   for f in range(3):
      q=np.array([np.mean(g[k]) for k in sorted(g) if k[0]==f]);bb.append(q[rng.integers(0,len(q),(2000,len(q)))].mean(1))
   ci=np.quantile(np.mean(bb,axis=0),[.05/16,1-.05/16]);return dict(gain=float(np.mean(delta)),ci=ci.tolist(),pass_gate=bool(ci[0]>0))
 gates={}
 for ga,ma,mb in [('G1','CSD','BASE'),('G2','BASE','F3'),('G3','BASE','PROBE'),('G4','PROBE','PROBE29')]:
    v={m:bootstrap(np.asarray(prob['128:'+ma][m]['HELD']),np.asarray(prob['128:'+mb][m]['HELD'])) for m in ['LR','ET']};v['joint']=all(v[m]['pass_gate'] for m in ['LR','ET']);gates[ga]=v
 g5={m:1-res['128:PROBE_EQ'][m]['HELD']['brier']/res['64:PROBE_EQ'][m]['HELD']['brier'] for m in ['LR','ET']};g5['joint']=all(g5[m]>=.05 for m in ['LR','ET']);gates['G5']=g5
 # Signed excursions same-length, consecutive valid cuts. DEV nuls specific family only.
 def changes(r):
    out={}
    for n in LENS:
      cs=[c for c in CUTS if c>=n]
      for a,b in zip(cs,cs[1:]):
       p=r['passive'][f'{a}/{n}']['fields'];q=r['passive'][f'{b}/{n}']['fields']
       for f in NAMES:
        x,z=val(p[f]),val(q[f])
        if number(x) and number(z):out[n,a,b,f]=float(z-x)
    return out
 th=defaultdict(list)
 for r in sp['DEV']:
    if r['label']==0:
       for k,v in changes(r).items():th[(r['family'],*k)].append(abs(v))
 signed=[];summary=defaultdict(Counter);order=defaultdict(Counter)
 for split in ['CAL','HELD','TRANSFER']:
    for r in sp[split]:
      d=changes(r);first={}
      for n in LENS:
       for f in NAMES:
        vv=[(b,a,z) for (nn,a,b,ff),z in d.items() if nn==n and ff==f and (r['family'],n,a,b,f) in th and abs(z)>max(th[r['family'],n,a,b,f])]
        qualify=sum(nn==n and ff==f and (r['family'],nn,a,b,ff) in th for nn,a,b,ff in d)
        key=f'{n}/{f}'
        if vv:
          b,a,z=min(vv);first[key]=dict(cut=b,sign=1 if z>0 else -1,delta=z)
        else:first[key]=None
        st=summary[f'{split}/{r["family"]}/{r["label"]}/{n}/{f}'];st['rows']+=1;st['qualified_any']+=qualify>0
        if vv:
          st['pre_cross']+=b<=128;st['post_cross']+=b>128;st['up']+=z>0;st['down']+=z<0;st['first_'+str(b)]+=1
       for f,h in combinations(NAMES,2):
         a,b=first[f'{n}/{f}'],first[f'{n}/{h}']
         if a is None or b is None:continue
         st=order[f'{split}/{r["family"]}/{r["label"]}/{n}/{f}/{h}'];st['both']+=1;st['f_before']+=a['cut']<b['cut'];st['h_before']+=b['cut']<a['cut'];st['tie']+=a['cut']==b['cut'];st['opposite']+=a['sign']!=b['sign'];st['both_pre']+=a['cut']<=128 and b['cut']<=128
      signed.append(dict(record=r['record'],group=r['group'],split=split,label=r['label'],family=r['family'],first=first))
 result=dict(scope='synthetic prospective before c128; c144/192 description only',groups={k:len(v)//2 for k,v in sp.items()},gates=gates,results=res,probabilities=prob,signed_summary={k:dict(v) for k,v in summary.items()},orders={k:dict(v) for k,v in order.items()},thresholds={'/'.join(map(str,k)):max(v) for k,v in th.items()},signed=signed)
 out.write_text(json.dumps(result,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('src',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.src,a.out)
