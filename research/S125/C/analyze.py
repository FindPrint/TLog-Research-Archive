"""Frozen binary attribution from passive observations only."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,itertools,math,collections,json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.metrics import roc_auc_score
from run import FAMILIES,FIELDS,KEYS,TRANS,AVAILABLE,sha,dump
ROW=X=Y=G=DEV=TRAIN=CAL=TESTS=None
def num(a):return isinstance(a,(int,float)) and not isinstance(a,bool) and math.isfinite(a)
def diff(x,y):
    if num(x) and num(y):return y-x if math.isfinite(y-x) else None
    if isinstance(x,str) and isinstance(y,str):return x+'->'+y
    return None
def feat(r):
    d={};f={};ds={};fs={}
    for k,b in r['views'].items():
        for n,v in b['direct'].items():d[('direct',k,n)]=v
        for n,t in b['fields'].items():f[('field',k,n)]=t['value'] if t['status'] in AVAILABLE else None
    for a,b in TRANS:
        aa='|'.join(map(str,a));bb='|'.join(map(str,b));k=aa+'->'+bb
        for n in next(iter(r['views'].values()))['direct']:ds[('direct_signed',k,n)]=diff(d[('direct',aa,n)],d[('direct',bb,n)])
        for n in FIELDS:fs[('field_signed',k,n)]=diff(f[('field',aa,n)],f[('field',bb,n)])
    return {('meta','dt','dt'):r['dt']}|d|ds|f|fs
def init(path):
    global ROW,X,Y,G,DEV,TRAIN,CAL,TESTS
    ROW=json.loads(Path(path).read_text())['rows'];X=[feat(r) for r in ROW];Y=np.array([r['y'] for r in ROW]);G=np.array([r['group'] for r in ROW]);s=np.array([r['split'] for r in ROW]);rep=np.array([r['rep'] for r in ROW])
    DEV=np.flatnonzero(s=='DEV');TRAIN=np.flatnonzero((s=='DEV')&(rep<12));CAL=np.flatnonzero((s=='DEV')&(rep>=12));TESTS={k:np.flatnonzero(s==k) for k in ('HELD','TRANSFER')}
def columns(mode):
    c=sorted(X[0]);base=[k for k in c if k[0] in ('direct','direct_signed','meta')]
    if mode=='BASE':return base
    if mode=='29':return base+[k for k in c if k[0]=='field']
    if mode=='SIGN':return base+[k for k in c if k[0].startswith('field')]
    names=sum((FAMILIES[k] for k in mode[4:].split('+')),[]) if mode.startswith('FAM_') else [mode[4:]]
    return base+[k for k in c if k[0]=='field' and k[-1] in names]
def design(cols,tr,te):
    a=[];b=[];c=collections.Counter()
    for k in cols:
        x=[X[i][k] for i in tr];y=[X[i][k] for i in te]
        if k[-1]=='SpectralRegime':
            cats=sorted(set(t for t in x if isinstance(t,str)))
            for v in cats:a.append([z==v for z in x]);b.append([z==v for z in y]);c['cat']+=1
            a.append([isinstance(z,str) and z not in cats for z in x]);b.append([isinstance(z,str) and z not in cats for z in y]);c['unknown_cat_mask']+=1
            a.append([z is None for z in x]);b.append([z is None for z in y]);c['missing']+=1
        else:
            a.append([not num(z) for z in x]);b.append([not num(z) for z in y]);c['missing']+=1
            vals=np.array([z for z in x if num(z)],float)
            if not len(vals):c['unavailable']+=1;continue
            floor=32*np.spacing(np.max(abs(vals)));q=np.quantile(vals,[.25,.75]);scales=(q[1]-q[0],np.std(vals),np.ptp(vals))
            den=next((z for z in scales if math.isfinite(z) and z>floor),None)
            if den is None:c['unresolved']+=1;continue
            center=np.median(vals)
            def cv(z):
                v=(z-center)/den if num(z) else 0.
                if not math.isfinite(v):raise ValueError('scaled overflow')
                return v
            a.append([cv(z) for z in x]);b.append([cv(z) for z in y]);c['numeric']+=1
    return np.asarray(a,float).T,np.asarray(b,float).T,dict(c)
def model(t):
    return LogisticRegression(C=.2,max_iter=2000,random_state=123) if t=='LR' else ExtraTreesClassifier(n_estimators=64,min_samples_leaf=2,max_features=1.,random_state=123,n_jobs=1)
def stat(y,p):
    return {'n':len(y),'brier':float(np.mean((p-y)**2)),'auc':float(roc_auc_score(y,p)) if len(set(y))==2 else None,'accuracy':float(np.mean((p>=.5)==y))}
def task(mode):
    cols=columns(mode);out={}
    for t in ('LR','ET'):
        a,b,cal_repr=design(cols,TRAIN,CAL);m=model(t).fit(a,Y[TRAIN]);pc=m.predict_proba(b)[:,1]
        dest={'CAL':stat(Y[CAL],pc),'CAL_representation':cal_repr}
        for split,te in TESTS.items():
            a,b,rep=design(cols,DEV,te);m=model(t).fit(a,Y[DEV]);p=m.predict_proba(b)[:,1]
            context={}
            for key in ('model','world','dt'):
                for value in sorted({ROW[i][key] for i in te}):
                    mask=np.array([ROW[i][key]==value for i in te]);context[f'{key}|{value}']=stat(Y[te][mask],p[mask])
            dest[split]=stat(Y[te],p)|{'probabilities':p.tolist(),'contexts':context,'representation':rep}
        out[t]=dest
    return mode,out
def ci(a,b,split):
    te=TESTS[split];err=(a-Y[te])**2-(b-Y[te])**2
    per=np.array([err[G[te]==g].mean() for g in sorted(set(G[te]))]);rng=np.random.default_rng(12563027)
    draws=per[rng.integers(len(per),size=(2000,len(per)))].mean(1);q=np.quantile(draws,[.05/16,1-.05/16])
    return {'gain':float(per.mean()),'bounds':q.tolist(),'passes':bool(q[0]>0),'n_groups':len(per)}
def diagnostics(rows):
    # Independent response results are never included in feat().
    out={}
    for model,split in sorted(set((r['model'],r['split']) for r in rows)):
      if split=='DEV':continue
      for world in sorted(set(r['world'] for r in rows)):
        s=[r for r in rows if (r['model'],r['split'],r['world'])==(model,split,world)]
        for stage in (0,2):
          rr=[r['response'][stage] for r in s];est={}
          for m in ('lag1_relax_rate','ar1_rate','ar2_rate','full_state_var_rate'):
            vals=[r['views'][f'{stage}|128']['full_state_var_rate'] if m=='full_state_var_rate' else r['views'][f'{stage}|128']['direct'][m] for r in s]
            er=[abs(v-q['lam']) for v,q in zip(vals,rr) if v is not None];est[m]={'available':len(er),'mae_lambda':float(np.mean(er)) if er else None}
          # CSD monotonicity after true source known, no averaging dimension anchors.
          out[f'{model}|{split}|{world}|{stage}']={'n':len(s),'true_lambda_mean':float(np.mean([q['lam'] for q in rr])),'response_rate_mae':float(np.mean([abs(q['lam']-q['rate_read']) for q in rr])),
                    'return_mean_ticks':float(np.mean([q['recovery'] for q in rr if q['recovery'] is not None])),'estimators':est}
    return out
def main():
    p=argparse.ArgumentParser();p.add_argument('--measures',required=True);p.add_argument('--output',required=True);p.add_argument('--workers',type=int,default=4);a=p.parse_args()
    modes=['BASE','29','SIGN']+['FAM_'+'+'.join(z) for n in range(1,5) for z in itertools.combinations(FAMILIES,n)]+['IND_'+f for f in FIELDS]
    out={}
    with ProcessPoolExecutor(a.workers,initializer=init,initargs=(a.measures,)) as ex:
        for i,(k,v) in enumerate(ex.map(task,modes),1):
            out[k]=v
            if i%10==0:print('variants',i,flush=True)
    init(a.measures);gates={}
    for a0,b0 in (('BASE','29'),('29','SIGN')):
        gates[a0+'->'+b0]={}
        for split in TESTS:
            dest={t:ci(np.array(out[a0][t][split]['probabilities']),np.array(out[b0][t][split]['probabilities']),split) for t in ('LR','ET')}
            dest['joint']=all(v['passes'] for v in dest.values());gates[a0+'->'+b0][split]=dest
    selection={t:min((m for m in modes if m.startswith(('IND_','FAM_'))),key=lambda m:(out[m][t]['CAL']['brier'],m)) for t in ('LR','ET')}
    summary={'input_sha256':sha(a.measures),'n_variants':len(modes),'n_fits':len(modes)*6,'train_groups':24,'CAL_groups':8,'HELD_groups':24,'TRANSFER_groups':16,'CAL_exploratory_selection':selection,
             'gates':gates,'models':out,'response_diagnostics':diagnostics(ROW)}
    dump(a.output,summary);print(gates,flush=True)
if __name__=='__main__':main()
