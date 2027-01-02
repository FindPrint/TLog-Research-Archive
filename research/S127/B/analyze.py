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
    v=r['views'];direct={};fields={};signed={};rec={};ds={}
    for role in VIEWS:
        for n in SCALES:
            o=v[role][str(n)]
            for f,x in o['direct'].items():direct[('direct',role,str(n),f)]=x
            sd=o['direct']['sd'];direct[('direct',role,str(n),'variance')]=sd*sd if numeric(sd) else None
            for f in NAMES:fields[('field',role,str(n),f)]=val(o['fields'][f])
    for n,o in r['recovery'].items():
        for f,x in o.items():rec[('recovery','RESPONSE',n,f)]=int(x) if isinstance(x,bool) else x
    for role in VIEWS:
        for a,b in ((48,80),(80,128)):
            for f in v[role][str(a)]['direct']|{'variance':None}:
                ds[('direct_signed',role,str(a)+'->'+str(b),f)]=diff(direct[('direct',role,str(a),f)],direct[('direct',role,str(b),f)])
            for f in NAMES:signed[('signed',role,str(a)+'->'+str(b),f)]=diff(fields[('field',role,str(a),f)],fields[('field',role,str(b),f)])
    for n in SCALES:
        for f in NAMES:signed[('signed','RESPONSE-PASSIVE',str(n),f)]=diff(fields[('field','PASSIVE',str(n),f)],fields[('field','RESPONSE',str(n),f)])
    return direct|ds|fields|signed|rec
def keys_for(mode,cols):
    base=[k for k in cols if k[0].startswith('direct') and k[1]=='PASSIVE']
    probe=[k for k in cols if k[0].startswith('direct') and k[1]=='RESPONSE' or k[0]=='recovery']
    est=[k for k in cols if k[0]=='field' and k[1]=='PASSIVE']
    if '@' in mode:
        m,n=mode.split('@')
        return [k for k in keys_for(m,cols) if k[2]==n] # no later observations in early diagnostic
    if mode=='CSD':return [k for k in base if k[-1] in ('variance','lag1')]
    if mode=='BASE':return base
    if mode=='BASE29':return base+est
    if mode=='BASE29_SIGNED':return base+est+[k for k in cols if k[0]=='signed' and k[1]=='PASSIVE']
    if mode=='BASE_PROBE':return base+probe
    if mode=='BASE_PROBE29':return base+probe+[k for k in cols if k[0]=='field']
    if mode.startswith('FAM_'):names=sum((FAMILIES[f] for f in mode[4:].split('+')),[])
    elif mode.startswith('IND_'):names=[mode[4:]]
    else:raise ValueError(mode)
    return base+[k for k in est if k[-1] in names]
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
    global ROW,X,Y,G,CX,T0,CAL,DEV,HELD,TRANSFER,MIX,ALIAS,F
    ROW=json.loads(Path(path).read_text());X=[feats(x) for x in ROW];Y=np.array([r['label'] for r in ROW]);G=np.array([r['group'] for r in ROW]);CX=np.array([r['context'] for r in ROW]);F=np.array([r['family'] for r in ROW])
    K=np.array([r['kind'] for r in ROW]);S=np.array([r['split'] for r in ROW])
    DEV=np.where((K=='principal')&(S=='DEV'))[0];T0=DEV;CAL=np.where((K=='principal')&(S=='CAL'))[0];HELD=np.where((K=='principal')&(S=='HELD'))[0];TRANSFER=np.where((K=='principal')&(S=='TRANSFER'))[0];MIX=np.where(K=='mixture')[0];ALIAS=np.where(K=='alias')[0]
def onehot(y):return np.eye(2)[y]
def loss(y,p):return np.sum((onehot(y)-p)**2,axis=1)
def stat(y,p):
    mat=np.zeros((2,2),int);pred=np.argmax(p,axis=1)
    for a,b in zip(y,pred):mat[a,b]+=1
    return {'brier':float(np.mean(loss(y,p))), 'accuracy':float(np.mean(pred==y)),'n_worlds':int(len(y)), 'confusion':mat.tolist()}
def model(typ):
    return LogisticRegression(C=.2,max_iter=2000,random_state=127) if typ=='LR' else ExtraTreesClassifier(n_estimators=64,min_samples_leaf=2,max_features=1.,random_state=127,n_jobs=1)
def selective(y,p,th):
    accepted=np.max(p,axis=1)>=th if th is not None else np.zeros(len(y),bool)
    err=(np.argmax(p,axis=1)!=y)
    return {'n':len(y),'accepted':int(accepted.sum()),'errors_accepted':int((err&accepted).sum()),'risk':float(err[accepted].mean()) if accepted.any() else None,'coverage':float(accepted.mean()),'accepted_null_false_positive':int(np.sum(accepted&(y==0)&(np.argmax(p,axis=1)!=0)))}
def threshold(y,p):
    c=[(t,selective(y,p,t)) for t in (0.,.5,.6,.7,.8,.9)]
    ok=[(t,r) for t,r in c if r['accepted'] and r['risk']<=.2]
    return min(ok,key=lambda tr:(-tr[1]['accepted'],tr[0]))[0] if ok else None
def run(mode):
    cols=keys_for(mode,sorted(X[0]))
    allte=np.r_[CAL,HELD,TRANSFER,MIX,ALIAS];a,b,ca=design(cols,DEV,allte)
    out={}
    for typ in ('LR','ET'):
        m=model(typ);m.fit(a,Y[DEV]);p=m.predict_proba(b)
        pc,ph,pt,pm,pa=np.split(p,np.cumsum([len(CAL),len(HELD),len(TRANSFER),len(MIX)]))
        assert np.array_equal(pa[0::2],pa[1::2]);th=threshold(Y[CAL],pc)
        contexts={}
        for sp,idx,v in [('HELD',HELD,ph),('TRANSFER',TRANSFER,pt)]:
            contexts[sp]={cx:stat(Y[idx][CX[idx]==cx],v[CX[idx]==cx])|{'selective':selective(Y[idx][CX[idx]==cx],v[CX[idx]==cx],th)} for cx in sorted(set(CX[idx]))}
        out[typ]={'CAL':stat(Y[CAL],pc),'HELD':stat(Y[HELD],ph),'TRANSFER':stat(Y[TRANSFER],pt),'contexts':contexts,
            'threshold_CAL':th,'selective_CAL':selective(Y[CAL],pc,th),'selective_HELD':selective(Y[HELD],ph,th),'selective_TRANSFER':selective(Y[TRANSFER],pt,th),
            'representation':ca,'cal_probabilities':pc.tolist(),'held_probabilities':ph.tolist(),'transfer_probabilities':pt.tolist(),'mixture_probabilities':pm.tolist(),'alias_probabilities':pa.tolist()}
    return mode,{'n_columns_unprocessed':len(cols),'models':out}
def boot(y,p,q,g,f,alpha=.05/10):
    d=loss(y,p)-loss(y,q);r=np.random.default_rng(1270207+11)
    df=[np.array([d[g==j].mean() for j in sorted(set(g[f==k]))]) for k in range(6)]
    draw=np.mean([d0[r.integers(len(d0),size=(2000,len(d0)))].mean(axis=1) for d0 in df],axis=0)
    ci=np.quantile(draw,[alpha/2,1-alpha/2]);return {'gain':float(d.mean()),'ci_simultaneous_per_contrast':ci.tolist(),'passes':bool(ci[0]>0),'groups':len(set(g))}
def main():
    p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output',type=Path);p.add_argument('--workers',type=int,default=3);a=p.parse_args()
    modes=['CSD','BASE','BASE29','BASE29_SIGNED','BASE_PROBE','BASE_PROBE29']+[m+'@'+str(n) for m in ('BASE','BASE29','BASE_PROBE') for n in (48,80,128)]+['FAM_'+'+'.join(q) for n in range(1,5) for q in itertools.combinations(FAMILIES,n)]+['IND_'+f for f in NAMES]
    out={}
    with ProcessPoolExecutor(max_workers=a.workers,initializer=init,initargs=(str(a.input),)) as e:
        for i,(name,res) in enumerate(e.map(run,modes),1):
            out[name]=res
            if i%10==0:print('variants',i,flush=True)
    init(str(a.input));gates={}
    for a0,b0 in [('CSD','BASE'),('BASE','BASE29'),('BASE29','BASE29_SIGNED'),('BASE','BASE_PROBE'),('BASE_PROBE','BASE_PROBE29')]:
        ss={}
        for t in ('LR','ET'):
            pp=np.array(out[a0]['models'][t]['held_probabilities']);qq=np.array(out[b0]['models'][t]['held_probabilities']);ss[t]=boot(Y[HELD],pp,qq,G[HELD],F[HELD])
        gates[a0+'->'+b0]=ss|{'joint':all(v['passes'] for v in ss.values())}
    selected={}
    for t in ('LR','ET'):
        selected[t]=min((m for m in out if m.startswith(('IND_','FAM_'))),key=lambda m:(out[m]['models'][t]['CAL']['brier'],m))
    d={'scope':'synthetic scheduled transitions, paired interventions, no physical certification','input_sha256':hashlib.sha256(a.input.read_bytes()).hexdigest(),
       'n_variants':len(modes),'model_fits':len(modes)*2,'dev_groups':len(set(G[DEV])),'cal_groups':len(set(G[CAL])),'held_groups':len(set(G[HELD])),'transfer_groups':len(set(G[TRANSFER])),'alias_exact_probability':True,
       'gates_HELD':gates,'selected_only_CAL':selected,'families':FAMILIES,'results':out}
    dump(a.output,d);print('models',d['model_fits'],'joint gates',sum(v['joint'] for v in gates.values()),flush=True)
if __name__=='__main__':main()
