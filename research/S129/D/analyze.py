"""Passive classifier comparisons at equal scalar acquisition budget."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,collections,itertools,json,math
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from run import WORLDS,FIELDS,FAMILIES,sha,dump
AVAILABLE={'AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY'}
ROW=X=Y=G=DEV=TRAIN=CAL=TESTS=None
def num(x):return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)
def val(q):return q['value'] if q['status'] in AVAILABLE else None
def diff(a,b):
    if num(a) and num(b):return b-a if math.isfinite(b-a) else None
    if isinstance(a,str) and isinstance(b,str):return a+'->'+b
    return None
def features(r):
    d={};f={}
    # Only data views and D metadata. No rate, physical length, pulse or true parameters read.
    for stage,row in enumerate(r['stages']):
        n=str(stage)
        for view in ('TIME','SPACE','MIX_TIME','MIX_SPACE'):
            for k,v in row[view].items():d[(view,n,k)]=v
        for view in ('TIME29','MIX29'):
            for k,v in row[view]['fields'].items():f[(view,n,k)]=val(v)
    out=d|f
    for view in ('TIME','SPACE','MIX_TIME','MIX_SPACE','TIME29','MIX29'):
        fields=sorted(k for k0,n,k in out if k0==view and n=='0')
        for stage in range(3):
            a,b=str(stage),str(stage+1)
            for k in fields:out[(view+'_SIGNED',a+'->'+b,k)]=diff(out[(view,a,k)],out[(view,b,k)])
    out[('META','D','D')]=r['D']
    return out
def init(path):
    global ROW,X,Y,G,DEV,TRAIN,CAL,TESTS
    j=json.loads(Path(path).read_text());ROW=[]
    for g in j['groups']:
        ROW += [{k:g[k] for k in ('group','D','split','rep')}|r for r in g['worlds']]
    X=[features(r) for r in ROW];Y=np.array([WORLDS.index(r['world']) for r in ROW]);G=np.array([r['group'] for r in ROW]);s=np.array([r['split'] for r in ROW]);rep=np.array([r['rep'] for r in ROW])
    DEV=np.flatnonzero(s=='DEV');TRAIN=np.flatnonzero((s=='DEV')&(rep<12));CAL=np.flatnonzero((s=='DEV')&(rep>=12));TESTS={q:np.flatnonzero(s==q) for q in ('HELD','TRANSFER')}
def cols(mode):
    c=sorted(X[0])
    def base(prefix):
        views={'TIME':['TIME','TIME_SIGNED'],'SPACE':['SPACE','SPACE_SIGNED'],'MIX':['MIX_TIME','MIX_SPACE','MIX_TIME_SIGNED','MIX_SPACE_SIGNED']}[prefix]
        return [k for k in c if k[0] in views+['META']]
    if mode in ('BASE_TIME','BASE_SPACE','BASE_MIX'):return base(mode[5:])
    if mode=='BASE_TIME+29':return base('TIME')+[k for k in c if k[0]=='TIME29']
    if mode=='BASE_MIX+29':return base('MIX')+[k for k in c if k[0]=='MIX29']
    if mode=='BASE_MIX+SIGN':return base('MIX')+[k for k in c if k[0] in ('MIX29','MIX29_SIGNED')]
    names=sum((FAMILIES[q] for q in mode[4:].split('+')),[]) if mode.startswith('FAM_') else [mode[4:]]
    return base('MIX')+[k for k in c if k[0]=='MIX29' and k[-1] in names]
def design(columns,train,test):
    a=[];b=[];count=collections.Counter()
    for k in columns:
        x=[X[i][k] for i in train];y=[X[i][k] for i in test]
        if k[-1]=='SpectralRegime':
            cats=sorted(set(v for v in x if isinstance(v,str)))
            for v in cats:a.append([z==v for z in x]);b.append([z==v for z in y]);count['cat']+=1
            a.append([isinstance(z,str) and z not in cats for z in x]);b.append([isinstance(z,str) and z not in cats for z in y])
            a.append([z is None for z in x]);b.append([z is None for z in y])
        else:
            a.append([not num(z) for z in x]);b.append([not num(z) for z in y]);count['mask']+=1
            vals=np.array([z for z in x if num(z)],float)
            if not len(vals):count['unavailable']+=1;continue
            floor=32*np.spacing(np.max(abs(vals)));q=np.quantile(vals,[.25,.75]);den=next((v for v in (q[1]-q[0],np.std(vals),np.ptp(vals)) if math.isfinite(v) and v>floor),None)
            if den is None:count['unresolved']+=1;continue
            center=np.median(vals)
            def cv(z):
                v=(z-center)/den if num(z) else 0.
                if not math.isfinite(v):raise ValueError('overflow')
                return float(v)
            a.append([cv(z) for z in x]);b.append([cv(z) for z in y]);count['numeric']+=1
    return np.asarray(a,float).T,np.asarray(b,float).T,dict(count)
def model(t):
    return LogisticRegression(C=.2,max_iter=2000,random_state=123) if t=='LR' else ExtraTreesClassifier(n_estimators=64,min_samples_leaf=2,max_features=1.,random_state=123,n_jobs=1)
def loss(y,p):return ((np.eye(6)[y]-p)**2).sum(1)
def stat(y,p):
    conf=np.zeros((6,6),int);np.add.at(conf,(y,np.argmax(p,axis=1)),1)
    return {'n':len(y),'brier':float(loss(y,p).mean()),'accuracy':float(np.mean(np.argmax(p,axis=1)==y)),'confusion':conf.tolist()}
def fit(mode):
    c=cols(mode);a,b,ca=design(c,TRAIN,CAL);out={}
    for t in ('LR','ET'):
        model0=model(t).fit(a,Y[TRAIN]);pc=model0.predict_proba(b);r={'CAL':stat(Y[CAL],pc),'CAL_repr':ca}
        for split,te in TESTS.items():
            aa,bb,cnt=design(c,DEV,te);m=model(t).fit(aa,Y[DEV]);p=m.predict_proba(bb);contexts={}
            for key in ('world','D'):
                for v in sorted(set(ROW[i][key] for i in te)):
                    mask=np.array([ROW[i][key]==v for i in te]);contexts[f'{key}|{v}']=stat(Y[te][mask],p[mask])
            r[split]=stat(Y[te],p)|{'probabilities':p.tolist(),'contexts':contexts,'representation':cnt}
        out[t]=r
    return mode,out
def gate(a,b,split):
    te=TESTS[split];dif=loss(Y[te],a)-loss(Y[te],b);g=G[te];per=np.array([dif[g==k].mean() for k in sorted(set(g))]);rng=np.random.default_rng(1294617)
    draw=per[rng.integers(len(per),size=(2000,len(per)))].mean(1);q=np.quantile(draw,[.05/24,1-.05/24])
    return {'gain':float(per.mean()),'bounds':q.tolist(),'n_groups':len(per),'passes':bool(q[0]>0)}
def diagnostics(j):
    out={}
    for split in ('HELD','TRANSFER'):
        for d in sorted(set(g['D'] for g in j['groups'] if g['split']==split)):
            ss=[g for g in j['groups'] if (g['D'],g['split'])==(d,split)]
            for world in WORLDS:
                rows=[w for g in ss for w in g['worlds'] if w['world']==world]
                out[f'{split}|{d}|{world}']={'groups':len(rows),
                    'measured_lambda_ratios':[[w['stages'][i]['pulse']['measured_lambda']/w['stages'][0]['pulse']['measured_lambda'] for i in range(4)] for w in rows],
                    'measured_ell_ratios':[[w['stages'][i]['pulse']['measured_ell']/w['stages'][0]['pulse']['measured_ell'] for i in range(4)] for w in rows],
                    'observed_lag1_delta':[float(w['stages'][2]['TIME']['acf1']-w['stages'][0]['TIME']['acf1']) for w in rows if w['stages'][2]['TIME']['acf1'] is not None]}
    return out
def main():
    p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--output',required=True);p.add_argument('--workers',type=int,default=2);a=p.parse_args();assert 1<=a.workers<=2
    modes=['BASE_TIME','BASE_SPACE','BASE_MIX','BASE_MIX+29','BASE_MIX+SIGN','BASE_TIME+29']+['FAM_'+'+'.join(z) for n in range(1,5) for z in itertools.combinations(FAMILIES,n)]+['IND_'+f for f in FIELDS]
    out={}
    with ProcessPoolExecutor(a.workers,initializer=init,initargs=(a.evidence,)) as ex:
        for i,(k,v) in enumerate(ex.map(fit,modes),1):
            out[k]=v
            if i%10==0:print('variants',i,flush=True)
    init(a.evidence);gates={}
    for a0,b0 in (('BASE_TIME','BASE_MIX'),('BASE_MIX','BASE_MIX+29'),('BASE_MIX+29','BASE_MIX+SIGN')):
        gates[a0+'->'+b0]={}
        for split in TESTS:
            z={t:gate(np.asarray(out[a0][t][split]['probabilities']),np.asarray(out[b0][t][split]['probabilities']),split) for t in ('LR','ET')};z['joint']=all(v['passes'] for v in z.values());gates[a0+'->'+b0][split]=z
    selected={t:min((m for m in modes if m.startswith(('FAM_','IND_'))),key=lambda m:(out[m][t]['CAL']['brier'],m)) for t in ('LR','ET')}
    j=json.loads(Path(a.evidence).read_text())
    dump(a.output,{'source_sha256':sha(a.evidence),'n_variants':len(modes),'n_fits':len(modes)*6,'CAL_selection':selected,'gates':gates,'models':out,'physical_diagnostics':diagnostics(j)})
    print(gates,flush=True)
if __name__=='__main__':main()
