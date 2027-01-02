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
from measure import SCALES,DIRECT,AVAILABLE,dump
from generate import TIMES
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
def raw_features(r):
    d={};e={}
    for n,b in r['views'].items():
        for k,v in b['direct'].items():d[n,k]=v if b['status']!='REFUSED_PREFLIGHT' else None
        sd=d[n,'sd'];d[n,'variance']=sd*sd if numeric(sd) else None
        for f,v in b['fields'].items():e[n,f]=val(v)
    return d,e
def features(rows):
    last={};delta_cache={};raw=[raw_features(r) for r in rows];thresholds={}
    # Fit null excursion maxima on DEV only, without family label.
    for i,r in enumerate(rows):
        rec=r['record'];d,e=raw[i];previous=last.get(rec)
        dd={k:diff(raw[previous][1][k],v) if previous is not None else None for k,v in e.items()}
        delta_cache[i]=dd;last[rec]=i
        if r['split']=='DEV' and r['label']==0:
            for k,v in dd.items():
                if numeric(v):thresholds[k]=max(thresholds.get(k,0),abs(v))
    out=[];last={}
    for i,r in enumerate(rows):
        rec=r['record'];previous=last.get(rec);d,e=raw[i];f={('direct','meta','dt'):r['dt']};dd=delta_cache[i]
        for (n,k),v in d.items():
            f['direct',n,k]=v
            f['direct_time',n,k]=diff(raw[previous][0][n,k],v) if previous is not None else None
        for (n,k),v in e.items():f['field',n,k]=v;f['signed_time',n,k]=dd[n,k]
        for a,b in (('48','80'),('80','96')):
            for n,k in d:
                if n==a:f['direct_scale',a+'->'+b,k]=diff(d[a,k],d[b,k])
            for n,k in e:
                if n==a:f['signed_scale',a+'->'+b,k]=diff(e[a,k],e[b,k])
        motif_count=0;qual_count=0
        for k,v in dd.items():
            p=delta_cache[previous][k] if previous is not None else None;th=thresholds.get(k)
            available=numeric(v) and numeric(p) and th is not None
            a0=int(np.sign(p)) if available and abs(p)>th else 0;b0=int(np.sign(v)) if available and abs(v)>th else 0
            motif_count+=bool(a0 and b0);qual_count+=available
            f['cascade_first',*k]=a0 if available else None
            f['cascade_second',*k]=b0 if available else None
        f['cascade_count','all','motif_count']=motif_count;f['cascade_count','all','qualified_count']=qual_count
        out.append(f);last[rec]=i
    return out,thresholds
def keys_for(mode,cols):
    base=[k for k in cols if k[0].startswith('direct')]
    est=[k for k in cols if k[0]=='field']
    signed=[k for k in cols if k[0].startswith('signed')]
    if mode=='CSD':return [k for k in base if k[-1] in ('variance','lag1','dt')]
    if mode=='BASE':return base
    if mode=='BASE29':return base+est
    if mode=='BASE29_SIGNED':return base+est+signed
    if mode=='CASCADE':return base+est+signed+[k for k in cols if k[0].startswith('cascade')]
    if mode.startswith('FAM_'):fields=sum((FAMILIES[f] for f in mode[4:].split('+')),[])
    elif mode.startswith('IND_'):fields=[mode[4:]]
    else:raise ValueError(mode)
    return base+[k for k in est if k[-1] in fields]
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
            den=span if math.isfinite(span) and span>floor else None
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
    global ROW,X,Y,G,F,CX,DEV,CAL,HELD,TRANSFER,QUAL,TH
    ROW=json.loads(Path(path).read_text());X,TH=features(ROW)
    Y=np.array([r['label'] for r in ROW]);G=np.array([r['group'] for r in ROW]);F=np.array([r['family'] for r in ROW]);CX=np.array([r['context'] for r in ROW]);QUAL=np.array([r['qualified'] for r in ROW],bool)
    sp=np.array([r['split'] for r in ROW]);DEV=np.where((sp=='DEV')&QUAL)[0];CAL=np.where(sp=='CAL')[0];HELD=np.where(sp=='HELD')[0];TRANSFER=np.where(sp=='TRANSFER')[0]
def model(typ):
    return LogisticRegression(C=.2,max_iter=2000,random_state=131) if typ=='LR' else ExtraTreesClassifier(n_estimators=64,min_samples_leaf=2,max_features=1.,random_state=131,n_jobs=1)
def threshold(p,idx):
    q=p[(Y[idx]==0)&QUAL[idx]];g=G[idx][(Y[idx]==0)&QUAL[idx]]
    candidates=np.r_[-1.,np.unique(q)]
    for t in candidates:
        sel=q>t
        if sel.sum()<=3 and len(set(g[sel]))<=3:return float(t)
    return 1.
def monitor(p,idx,th):
    qualified=QUAL[idx];alarm=qualified&(p>th)
    y=Y[idx];g=G[idx];t=np.array([ROW[j]['time'] for j in idx]);fa=alarm&(y==0);pred=alarm&(y==1);groups=sorted(set(g))
    d=[]
    for k in groups:
        m0=(g==k)&(y==0);m1=(g==k)&(y==1);ts=t[m1&alarm]
        d.append({'group':int(k),'family':int(F[idx][g==k][0]),'false_alarms':int(fa[m0].sum()),'null_alarm_group':bool(fa[m0].any()),'detected':bool(len(ts)),'lead':int(224-ts.min()) if len(ts) else 0,'qualified_null':int(qualified[m0].sum()),'qualified_event':int(qualified[m1].sum())})
    loss=(np.square(p-y)*2)[qualified]
    leads=[r['lead'] for r in d if r['detected']]
    return {'groups':len(groups),'decisions':len(idx),'qualified':int(qualified.sum()),'coverage':float(qualified.mean()),'false_alarms':int(fa.sum()),'null_decisions':int((y==0).sum()),'false_rate':float(fa.sum()/sum(y==0)),'null_alarm_groups':sum(r['null_alarm_group'] for r in d),'detected_groups':sum(r['detected'] for r in d),'missed_groups':len(groups)-sum(r['detected'] for r in d),'lead_median_detected':float(np.median(leads)) if leads else None,'lead_mean_with_miss_zero':float(np.mean([r['lead'] for r in d])),'Brier_qualified':float(loss.mean()) if len(loss) else None,'groups_detail':d,'alarms':alarm.tolist()}
def run(mode):
    cols=keys_for(mode,sorted(X[0]));sel=np.r_[CAL,HELD,TRANSFER];a,b,ca=design(cols,DEV,sel);out={}
    for typ in ('LR','ET'):
        m=model(typ);m.fit(a,Y[DEV]);pc,ph,pt=np.split(m.predict_proba(b)[:,1],np.cumsum([len(CAL),len(HELD)]));th=threshold(pc,CAL)
        out[typ]={'threshold_CAL':th,'CAL':monitor(pc,CAL,th),'HELD':monitor(ph,HELD,th),'TRANSFER':monitor(pt,TRANSFER,th),'probabilities_CAL':pc.tolist(),'probabilities_HELD':ph.tolist(),'probabilities_TRANSFER':pt.tolist(),'repr':ca}
    return mode,out
def bootstrap(a,b,key,alpha=.05/16):
    ar={d['group']:d for d in a};br={d['group']:d for d in b};x=[];dr=[]
    for fam in range(6):
        ids=[g for g in sorted(ar) if ar[g]['family']==fam]
        v=np.array([(int(br[g][key])-int(ar[g][key]))/(3 if key=='false_alarms' else 1) for g in ids],float)
        x.append(v)
    rng=np.random.default_rng(1310208);draw=np.mean([q[rng.integers(len(q),size=(2000,len(q)))].mean(axis=1) for q in x],axis=0)
    ci=np.quantile(draw,[alpha/2,1-alpha/2]);return {'gain':float(np.mean(np.concatenate(x))),'bounds':ci.tolist()}
def main():
 p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output',type=Path);p.add_argument('--workers',type=int,default=2);a=p.parse_args()
 modes=['CSD','BASE','BASE29','BASE29_SIGNED','CASCADE']+['FAM_'+'+'.join(z) for n in range(1,5) for z in itertools.combinations(FAMILIES,n)]+['IND_'+f for f in NAMES]
 out={}
 with ProcessPoolExecutor(max_workers=a.workers,initializer=init,initargs=(str(a.input),)) as ex:
  for i,(k,v) in enumerate(ex.map(run,modes),1):
   out[k]=v
   if i%10==0:print('models',i,flush=True)
 init(str(a.input));gates={}
 for x,y in [('CSD','BASE'),('BASE','BASE29'),('BASE29','BASE29_SIGNED'),('BASE29_SIGNED','CASCADE')]:
  r={}
  for t in ('LR','ET'):
   a0=out[x][t]['HELD']['groups_detail'];b0=out[y][t]['HELD']['groups_detail']
   u=bootstrap(a0,b0,'detected');v=bootstrap(a0,b0,'false_alarms')
   r[t]={'detection_gain':u,'false_rate_difference':v,'passes':u['bounds'][0]>0 and v['bounds'][1]<=.02}
  gates[x+'->'+y]=r|{'joint':all(v['passes'] for v in r.values())}
 chosen={t:min((m for m in modes if m.startswith(('IND_','FAM_'))),key=lambda m:(out[m][t]['CAL']['Brier_qualified'],m)) for t in ('LR','ET')}
 dump(a.output,{'modes':len(modes),'fits':len(modes)*2,'gates':gates,'chosen_CAL':chosen,'models':out,'cascade_thresholds_DEV':{'|'.join(k):v for k,v in TH.items()},'scope':'synthetic future transition monitoring; fixed CAL thresholds, no physical or causal certification'})
 print('gates',sum(v['joint'] for v in gates.values()),flush=True)
if __name__=='__main__':main()
