#!/usr/bin/env python3
"""Frozen group-scoped comparison; only train calibration; explicit category/refusal representation."""
import os
for env in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[env]='1'
import argparse,hashlib,itertools,json,math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from collections import defaultdict
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from measure import VIEWS,SCALES,DIRECT,AVAILABLE,dump
ROW=None;X=None;Y=None;G=None;CX=None;T0=None;CAL=None;DEV=None;HELD=None
FAMILIES={'C2':['Higuchi','Katz','Petrosian','Sevcik','BoxCounting','DFA_Dim','PermutationEntropy'],
          'C3':['CorrelationD2','InformationD1','TwoNN','VisibilityGraph','FisherInfo'],
          'C5':['LevinaBickel','PCAIntrinsic95','LocalPCA','GraphDimension','MFA_Dim','LZ76_Witness'],
          'C6':['SpectralBeta','SpectralR2','SpectralDimension','SpectralDimensionBruteInfo','SpectralRegime','Hurst','HurstRS_Raw','SampleEn','MaxLyapunov','MultifractalDeltaAlpha','SingularityFmax']}
NAMES=[f for fam in FAMILIES.values() for f in fam];assert len(set(NAMES))==29
def numeric(a):return not isinstance(a,bool) and isinstance(a,(int,float)) and math.isfinite(a)
def val(q):return q['value'] if q['status'] in AVAILABLE else None
def diff(x,y):
    if numeric(x) and numeric(y):return float(y-x) if math.isfinite(y-x) else None
    if isinstance(x,str) and isinstance(y,str):return x+'->'+y
    return None
def feats(r):
    d={};e={};ds={};es={}
    v=r['views']
    for view in VIEWS:
      for n in SCALES:
        for ax in range(2):
          q=v[view][str(n)][str(ax)]
          for f in DIRECT:d[('view',view,str(n),str(ax),f)]=q['direct'][f]
          for f in NAMES:e[('view',view,str(n),str(ax),f)]=val(q['fields'][f])
    for a,b in (('RAW','REL'),('REL','RES'),('RAW','RES')):
      for n in SCALES:
        for ax in range(2):
          for h,target,fields in ((d,ds,DIRECT),(e,es,NAMES)):
            for f in fields:
                target[('acq',a+'->'+b,str(n),str(ax),f)]=diff(h[('view',a,str(n),str(ax),f)],h[('view',b,str(n),str(ax),f)])
    for view in VIEWS:
      for a,b in ((48,80),(80,128)):
        for ax in range(2):
          for h,target,fields in ((d,ds,DIRECT),(e,es,NAMES)):
            for f in fields:
                target[('scale',view,str(a)+'->'+str(b),str(ax),f)]=diff(h[('view',view,str(a),str(ax),f)],h[('view',view,str(b),str(ax),f)])
    return d|ds|e|es
def keys_for(mode,cols):
    if mode in ('RAW_BASE','REL_BASE','RES_BASE','RAW29','REL29','RES29'):
        view=mode[:3];fields=DIRECT if mode.endswith('_BASE') else tuple(DIRECT)+tuple(NAMES)
        return [k for k in cols if k[0]=='view' and k[1]==view and k[-1] in fields]
    base=[k for k in cols if k[-1] in DIRECT]
    if mode=='ALL_BASE':return base
    if mode=='ALL29':return base+[k for k in cols if k[0]=='view' and k[-1] in NAMES]
    if mode=='ALL29_SIGNED':return list(cols)
    if mode.startswith('FAM_'):fields=sum((FAMILIES[f] for f in mode[4:].split('+')),[])
    elif mode.startswith('IND_'):fields=[mode[4:]]
    else:raise ValueError(mode)
    return base+[k for k in cols if k[0]=='view' and k[-1] in fields]
def design(cols,tr,te):
    # Only train values determine normalization and category vocabulary.
    xa=[];xb=[];counts=defaultdict(int)
    for k in cols:
        a=[X[i][k] for i in tr];b=[X[i][k] for i in te]
        if k[-1]=='SpectralRegime':
            cats=sorted(set(x for x in a if isinstance(x,str)))
            for c in cats:xa.append([x==c for x in a]);xb.append([x==c for x in b]);counts['categories']+=1
            xa.append([isinstance(x,str) and x not in cats for x in a]);xb.append([isinstance(x,str) and x not in cats for x in b]);counts['unknown_masks']+=1
            xa.append([x is None for x in a]);xb.append([x is None for x in b]);counts['missing_masks']+=1
        else:
            va=np.array([float(x) for x in a if numeric(x)],float)
            xa.append([not numeric(x) for x in a]);xb.append([not numeric(x) for x in b]);counts['missing_masks']+=1
            if not len(va):counts['numeric_unavailable']+=1;continue
            scale_ref=max(abs(va));floor=32*np.spacing(scale_ref)
            lo,hi=np.quantile(va,[.25,.75]);iqr=hi-lo;sd=np.std(va);span=np.ptp(va)
            den=next((s for s in (iqr,sd,span) if math.isfinite(s) and s>floor),None)
            if den is None:counts['numeric_constant_or_unresolved']+=1;continue
            center=np.median(va);counts['numeric_kept']+=1
            def conv(x):
                # finite representability required; no epsilon variance invented
                if not numeric(x):return 0.
                z=(float(x)-center)/den
                if not np.isfinite(z):raise ArithmeticError('nonrepresentable scaled held feature')
                return float(z)
            xa.append([conv(x) for x in a]);xb.append([conv(x) for x in b])
    return np.array(xa,float).T,np.array(xb,float).T,dict(counts)
def init(path):
    global ROW,X,Y,G,CX,T0,CAL,DEV,HELD
    ROW=json.loads(Path(path).read_text());X=[feats(x) for x in ROW];Y=np.array([r['label'] for r in ROW]);G=np.array([r['group'] for r in ROW]);CX=np.array([r['context'] for r in ROW])
    T0=np.where((G<32)&(G%4!=3))[0];CAL=np.where((G<32)&(G%4==3))[0];DEV=np.where(G<32)[0];HELD=np.where(G>=32)[0]
def onehot(y):return np.eye(3)[y]
def loss(y,p):return np.sum((onehot(y)-p)**2,axis=1)
def stat(y,p):
    mat=np.zeros((3,3),int);pred=np.argmax(p,axis=1)
    for a,b in zip(y,pred):mat[a,b]+=1
    return {'brier':float(np.mean(loss(y,p))), 'accuracy':float(np.mean(pred==y)),'n_worlds':int(len(y)), 'confusion':mat.tolist()}
def model(typ):
    return LogisticRegression(C=.2,max_iter=2000,random_state=123) if typ=='LR' else ExtraTreesClassifier(n_estimators=64,min_samples_leaf=2,max_features=1.,random_state=123,n_jobs=1)
def run(mode):
    cols=keys_for(mode,sorted(X[0]))
    a,b,ca=design(cols,T0,CAL);c,d,he=design(cols,DEV,HELD)
    out={}
    for typ in ('LR','ET'):
        m=model(typ);m.fit(a,Y[T0]);pp=m.predict_proba(b);cal=stat(Y[CAL],pp)
        m=model(typ);m.fit(c,Y[DEV]);p=m.predict_proba(d);s=stat(Y[HELD],p)
        if mode.startswith('RAW'):
            for j in range(0,len(p),3):assert np.array_equal(p[j],p[j+1]) and np.array_equal(p[j],p[j+2])
        out[typ]={'CAL':cal,'HELD':s,'contexts':{cx:stat(Y[HELD][CX[HELD]==cx],p[CX[HELD]==cx]) for cx in sorted(set(CX[HELD]))},
                  'cal_representation':ca,'held_representation':he,'held_probabilities':p.tolist()}
    return mode,{'n_columns_unprocessed':len(cols),'models':out}
def boot(y,p,q,g,alpha=.05/6):
    err=loss(y,p)-loss(y,q);per=np.array([err[g==i].mean() for i in sorted(set(g))])
    r=np.random.default_rng(1240207+11);draw=per[r.integers(len(per),size=(2000,len(per)))].mean(axis=1)
    ci=np.quantile(draw,[alpha/2,1-alpha/2])
    return {'gain':float(per.mean()),'ci_simultaneous_per_contrast':ci.tolist(),'passes':bool(ci[0]>0),'groups':len(per)}
def main():
    p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output',type=Path);p.add_argument('--workers',type=int,default=3);a=p.parse_args()
    modes=['RAW_BASE','REL_BASE','RES_BASE','ALL_BASE','RAW29','REL29','RES29','ALL29','ALL29_SIGNED']
    modes+=['FAM_'+'+'.join(q) for n in range(1,5) for q in itertools.combinations(FAMILIES,n)]+['IND_'+f for f in NAMES]
    out={}
    with ProcessPoolExecutor(max_workers=a.workers,initializer=init,initargs=(str(a.input),)) as e:
        for i,(name,res) in enumerate(e.map(run,modes),1):
            out[name]=res
            if i%10==0:print('variants',i,flush=True)
    init(str(a.input));gates={};mask=np.isin(CX[HELD],('nominal','rotation_declared')) & (np.array([ROW[i]['ratio'] for i in HELD])>0)
    for a0,b0 in [('RAW_BASE','ALL_BASE'),('ALL_BASE','ALL29'),('ALL29','ALL29_SIGNED')]:
        ss={}
        for t in ('LR','ET'):
            pp=np.array(out[a0]['models'][t]['held_probabilities']);qq=np.array(out[b0]['models'][t]['held_probabilities']);ss[t]=boot(Y[HELD][mask],pp[mask],qq[mask],G[HELD][mask])
        gates[a0+'->'+b0]=ss|{'joint':all(v['passes'] for v in ss.values())}
    selected={}
    for t in ('LR','ET'):
        selected[t]=min((m for m in out if m.startswith(('IND_','FAM_'))),key=lambda m:(out[m]['models'][t]['CAL']['brier'],m))
    d={'scope':'synthetic conditional three-layer attribution, identical raw triplets; C9/C10 candidate roles, no physical causal certification','input_sha256':hashlib.sha256(a.input.read_bytes()).hexdigest(),
       'n_variants':len(modes),'model_fits':len(modes)*4,'train_groups':24,'cal_groups':8,'dev_groups':32,'held_groups':32,'raw_exact_alias':True,'raw_balanced_accuracy_bound':1/3,
       'gates_nominal_and_declared_rotation':gates,'selected_only_CAL':selected,'families':FAMILIES,'results':out}
    dump(a.output,d)
    print('models',d['model_fits'],'joint gates',sum(v['joint'] for v in gates.values()),flush=True)
if __name__=='__main__':main()
