"""S126-C frozen classifiers and exact/MC acquisition outcomes."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,collections,itertools,json,math
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from run import FIELDS,FAMILIES,STATES,SCALES,ACTIONS,sha,dump
AVAILABLE={'AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY'}
ROW=X=G=Y=TRAIN=CAL=DEV=HELD=None
def numeric(v):return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)
def val(q):return q['value'] if q['status'] in AVAILABLE else None
def delta(a,b):
    if numeric(a) and numeric(b):return float(b-a) if math.isfinite(b-a) else None
    if isinstance(a,str) and isinstance(b,str):return a+'->'+b
    return None
def feats(row):
    direct={};field={};signed={};direct_signed={}
    for n,v in row['views'].items():
        for f,t in v['direct'].items():direct[('direct',n,f)]=t
        for role in ('control','response'):
            for f,t in v[role]['fields'].items():field[('field_'+role,n,f)]=val(t)
        for f in FIELDS:signed[('signed_role',n,f)]=delta(field[('field_control',n,f)],field[('field_response',n,f)])
    for a,b in (('24','40'),('40','64')):
        for f in row['views'][a]['direct']:direct_signed[('direct_signed',a+'->'+b,f)]=delta(direct[('direct',a,f)],direct[('direct',b,f)])
        for role in ('control','response'):
            for f in FIELDS:signed[('signed_'+role,a+'->'+b,f)]=delta(field[('field_'+role,a,f)],field[('field_'+role,b,f)])
    return direct|direct_signed|field|signed
def init(path):
    global ROW,X,G,Y,TRAIN,CAL,DEV,HELD
    j=json.loads(Path(path).read_text());ROW=[]
    for g in j['groups']:
        if g['split']=='STRESS':continue
        for r in g['rows']:
            if not r['action'].endswith('VAR'):continue
            ROW.append({k:g[k] for k in ('group','rep','split','context')}|r)
    X=[feats(r) for r in ROW];G=np.array([r['group'] for r in ROW]);Y=np.array([r['label'] for r in ROW]);sp=np.array([r['split'] for r in ROW]);rep=np.array([r['rep'] for r in ROW])
    TRAIN=np.flatnonzero((sp=='DEV')&(rep<18));CAL=np.flatnonzero((sp=='DEV')&(rep>=18));DEV=np.flatnonzero(sp=='DEV');HELD=np.flatnonzero(sp=='HELD')
def cols(mode):
    c=sorted(X[0]);base=[k for k in c if k[0].startswith('direct')]
    if mode=='DIRECT':return base
    if mode=='OBS29':return [k for k in c if k[0]=='field_control']
    if mode=='RESP29':return [k for k in c if k[0].startswith('field')]
    if mode=='DIRECT+29':return base+[k for k in c if k[0].startswith('field')]
    if mode=='DIRECT+SIGN':return c
    names=sum((FAMILIES[x] for x in mode[4:].split('+')),[]) if mode.startswith('FAM_') else [mode[4:]]
    return base+[k for k in c if k[0].startswith('field') and k[-1] in names]
def design(columns,tr,te):
    a=[];b=[];count=collections.Counter()
    for k in columns:
        x=[X[i][k] for i in tr];y=[X[i][k] for i in te]
        if k[-1]=='SpectralRegime':
            cats=sorted(set(t for t in x if isinstance(t,str)))
            for v in cats:a.append([z==v for z in x]);b.append([z==v for z in y]);count['category']+=1
            a.append([isinstance(z,str) and z not in cats for z in x]);b.append([isinstance(z,str) and z not in cats for z in y])
            a.append([z is None for z in x]);b.append([z is None for z in y])
        else:
            a.append([not numeric(z) for z in x]);b.append([not numeric(z) for z in y]);count['missing']+=1
            vals=np.asarray([z for z in x if numeric(z)],float)
            if not len(vals):count['unavailable']+=1;continue
            floor=32*np.spacing(np.max(abs(vals)));q=np.quantile(vals,[.25,.75]);scales=(q[1]-q[0],np.std(vals),np.ptp(vals))
            den=next((z for z in scales if math.isfinite(z) and z>floor),None)
            if den is None:count['unresolved']+=1;continue
            center=np.median(vals)
            def cv(z):
                v=(z-center)/den if numeric(z) else 0.
                if not math.isfinite(v):raise ValueError('scaled overflow')
                return float(v)
            a.append([cv(z) for z in x]);b.append([cv(z) for z in y]);count['numeric']+=1
    return np.array(a,float).T,np.array(b,float).T,dict(count)
def create(t):
    return LogisticRegression(C=.2,max_iter=2000,random_state=123) if t=='LR' else ExtraTreesClassifier(n_estimators=64,min_samples_leaf=2,max_features=1.,random_state=123,n_jobs=1)
def loss(y,p):return ((np.eye(3)[y]-p)**2).sum(1)
def stat(y,p):return {'n':len(y),'brier':float(np.mean(loss(y,p))),'accuracy':float(np.mean(np.argmax(p,axis=1)==y))}
def fit(mode):
    c=cols(mode);a,b,ca=design(c,TRAIN,CAL);x,z,he=design(c,DEV,HELD);out={}
    for t in ('LR','ET'):
        m=create(t).fit(a,Y[TRAIN]);pc=m.predict_proba(b);m=create(t).fit(x,Y[DEV]);p=m.predict_proba(z)
        contexts={}
        for k in ('context','action'):
            for v in sorted(set(ROW[i][k] for i in HELD)):
                mask=np.array([ROW[i][k]==v for i in HELD]);contexts[k+'|'+v]=stat(Y[HELD][mask],p[mask])
        out[t]={'CAL':stat(Y[CAL],pc),'HELD':stat(Y[HELD],p),'probabilities':p.tolist(),'contexts':contexts,'CAL_repr':ca,'HELD_repr':he}
    return mode,out
def gate(a,b):
    d=loss(Y[HELD],a)-loss(Y[HELD],b);per=np.array([d[G[HELD]==g].mean() for g in sorted(set(G[HELD]))]);rng=np.random.default_rng(12663008)
    sample=per[rng.integers(len(per),size=(2000,len(per)))].mean(1);q=np.quantile(sample,[.05/8,1-.05/8])
    return {'groups':len(per),'gain':float(per.mean()),'bounds':q.tolist(),'passes':bool(q[0]>0)}
def policy_summary(groups):
    out={}
    for split in ('DEV','HELD','STRESS'):
        for context in sorted({g['context'] for g in groups if g['split']==split}):
            ss=[g for g in groups if g['split']==split and g['context']==context]
            for policy in sorted({p['policy'] for g in ss for p in g['policies']}):
                r=[p for g in ss for p in g['policies'] if p['policy']==policy];q=[p for p in r if p['status']!='REFUSED_C8']
                null=[p for p in q if p['state']==0];out[f'{split}|{context}|{policy}']={'worlds':len(r),'qualified':len(q),'retained':sum(bool(p['retained']) for p in q),
                        'correct_unique':sum(p['correct_unique'] for p in q),'false_unique':sum(p['false_unique'] for p in q),'empty':sum(not p['remaining'] for p in q),
                        'mean_residual_cardinality':float(np.mean([len(p['remaining']) for p in q])) if q else None,'measure_pairs':128 if q else 0,
                        'null_worlds':len(null),'null_false_exclusion':sum(not p['retained'] for p in null),'actions':dict(collections.Counter(a for p in q for a in p['actions']))}
    return out
def main():
    p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--output',required=True);p.add_argument('--workers',type=int,default=4);a=p.parse_args()
    modes=['DIRECT','OBS29','RESP29','DIRECT+29','DIRECT+SIGN']+['FAM_'+'+'.join(z) for n in range(1,5) for z in itertools.combinations(FAMILIES,n)]+['IND_'+f for f in FIELDS]
    out={}
    with ProcessPoolExecutor(a.workers,initializer=init,initargs=(a.evidence,)) as ex:
        for i,(k,v) in enumerate(ex.map(fit,modes),1):
            out[k]=v
            if i%10==0:print('variants',i,flush=True)
    init(a.evidence);gates={}
    for a0,b0 in (('DIRECT','DIRECT+29'),('DIRECT+29','DIRECT+SIGN')):
        dest={t:gate(np.asarray(out[a0][t]['probabilities']),np.asarray(out[b0][t]['probabilities'])) for t in ('LR','ET')};dest['joint']=all(v['passes'] for v in dest.values());gates[a0+'->'+b0]=dest
    chosen={t:min((m for m in modes if m.startswith(('FAM_','IND_'))),key=lambda m:(out[m][t]['CAL']['brier'],m)) for t in ('LR','ET')}
    j=json.loads(Path(a.evidence).read_text());res={'input_sha256':sha(a.evidence),'n_models':len(modes),'n_fits':len(modes)*4,'train_groups':18,'cal_groups':6,'held_groups':24,'chosen_CAL':chosen,'gates':gates,'models':out,'policies':policy_summary(j['groups'])}
    dump(a.output,res);print('gates',gates,flush=True)
if __name__=='__main__':main()
