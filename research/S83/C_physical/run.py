"""S83-C, physical milling instrument dataset; frozen independent train/held protocol."""
from __future__ import annotations
import argparse, concurrent.futures, hashlib, importlib.util, itertools, json, math, os, sys, urllib.request, zipfile
from pathlib import Path
import numpy as np
import scipy.io
from sklearn.linear_model import Ridge
from sklearn.ensemble import ExtraTreesRegressor

ROOT=Path(__file__).resolve().parent
ARCHIVE_SHA='de9c8685cb0e07b4f39459dc282b49192a3ad660e9577ff99b68dc9994e35d27'
MAT_SHA='71486a857939d1416c86c7cf0c469d5e69c7c30495e01ec8a0e13aafd2a313cb'
MONO_SHA='c4e57f77765be01bc916511a8594363372b2fee77524cb815d8f1f5c23a5bdd7'
URL='https://data.nasa.gov/docs/legacy/mill.zip'
CHANNELS=['smcAC','smcDC','vib_table','vib_spindle','AE_table','AE_spindle']
F3_CHANNELS=['smcAC','AE_table']
BASE=['doc','feed','material','log1p_run']
N=256; WINDOW=128; START=3000
STAT_NAMES=['mean','std','rms','median','iqr','slope_per_sample','madiff','lag1']
LEARNERS=['ridge','et']
BRANCHES={'micro':['BASE','RAW','RAW_HIST','RESID','TREND','PAIR','RAW_RESID'],'macro':['BASE','RAW_CUR','RAW_HISTORY','MACRO_RESID','MACRO_TREND','MACRO_PAIR'],'f3':['RAW','RESID','PAIR','RAW29','RESID29','PAIR29']}
RNG_SEED=83003
M=None
def assure(cond,msg):
    if not cond:raise ValueError(msg)
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,o):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+'\n')
def source(raw):
    raw.mkdir(parents=True,exist_ok=True);p=raw/'mill.zip'
    if not p.exists():
        with urllib.request.urlopen(URL,timeout=150) as r:data=r.read()
        assure(hashlib.sha256(data).hexdigest()==ARCHIVE_SHA,'archive hash');p.write_bytes(data)
    assure(sha(p)==ARCHIVE_SHA,'archive hash')
    mat=raw/'mill.mat'
    if not mat.exists():
        with zipfile.ZipFile(p) as z:
            assure(z.testzip() is None,'source crc')
            mat.write_bytes(z.read('mill.mat'))
            (raw/'Readme.pdf').write_bytes(z.read('Readme.pdf'))
    assure(sha(mat)==MAT_SHA,'mat hash')
    return mat
def init(mono):
    global M
    assure(sha(mono)==MONO_SHA,'monolith hash')
    spec=importlib.util.spec_from_file_location('tlog_s83c',str(mono));M=importlib.util.module_from_spec(spec);sys.modules[spec.name]=M;spec.loader.exec_module(M)
def value(v):
    a=np.asarray(v)
    if a.size!=1:return None
    x=float(a.flat[0]);return x if np.isfinite(x) else None
def decomposition(acquired):
    assure(acquired.shape==(WINDOW+N,) and np.isfinite(acquired).all(),'support')
    z=np.lib.stride_tricks.sliding_window_view(acquired,WINDOW)[:N]
    t=np.arange(WINDOW,dtype=float);m=t.mean();t-=m;den=t@t
    # Center each window in signal space and use a one-step extrapolation.
    mean=z.mean(axis=1);sl=(z-mean[:,None])@t/den
    baseline=mean+(WINDOW-m)*sl
    x=acquired[WINDOW:];resid=x-baseline
    assure(np.all(np.isfinite(baseline)) and np.allclose(x,baseline+resid,rtol=1e-10,atol=1e-10),'decomposition integrity')
    return x,baseline,resid
def stats(x):
    x=np.asarray(x,float);m=float(np.mean(x));z=x-m;n=len(x);v=float(np.dot(z,z))
    t=np.arange(n,dtype=float);t-=t.mean()
    stat=[m,float(np.sqrt(v/n)),float(np.sqrt(np.mean(x*x))),float(np.median(x)),float(np.quantile(x,.75)-np.quantile(x,.25)),float(np.dot(t,z)/np.dot(t,t)),float(np.mean(np.abs(np.diff(x)))),float(np.dot(z[1:],z[:-1])/v) if v>0 else 0.0]
    return stat,bool(v==0)
def f3(x):
    try:
        obj=M.f3_compute_29_typed(x,m_embed=6,tau_override=None)
        assure(len(obj['fields'])==29,'29 field registry')
        return obj
    except (ValueError,ArithmeticError,np.linalg.LinAlgError) as e:
        return {'status':'REFUSED_NUMERICAL_'+type(e).__name__,'support':{'n':len(x)},'fields':{k:{'value':None,'class':v,'quantity':'dimension-proxy' if k in M.f3_DIM_FIELDS else 'witness','status':'NON_ESTIMABLE','dependency':M.f3_DEPENDENCIES.get(k)} for k,v in M.f3_ESTIMATOR_CLASSES_29.items()}}
def one(record):
    row,acq=record
    if acq is None:return row
    simple={key:[] for key in ['raw','trend','resid','hist']}
    status={key:[] for key in simple};batt={};diag={}
    for ch in CHANNELS:
        a=np.array(acq[ch],dtype=float);x,b,r=decomposition(a)
        diag[ch]={'max_reconstruction_error':float(np.max(np.abs(x-b-r))),'max_reconstruction_add_error':float(np.max(np.abs(x-(b+r)))),'sha256_acquired_float64_le':hashlib.sha256(np.asarray(a,dtype='<f8').tobytes()).hexdigest()}
        for key,v in [('raw',x),('trend',b),('resid',r),('hist',a[:WINDOW])]:
            ss,c=stats(v);simple[key]+=ss;status[key].append('CONSTANT' if c else 'OK')
        if ch in F3_CHANNELS:batt[ch]={'raw':f3(x),'resid':f3(r)}
    row['simple']=simple;row['channel_status']=status;row['f3']=batt;row['diagnostics']=diag
    return row
def prepare_records(mat,split):
    keep=set(range(1,9)) if split=='DEV' else set(range(9,17))
    out=[]
    for s in scipy.io.loadmat(mat,simplify_cells=True)['mill']:
        case=int(s['case'])
        if case not in keep:continue # No held signals/target accessed during DEV.
        run=int(s['run']);target=value(s['VB'])
        if target is not None and target<0:target=None
        b=[value(s[k]) for k in ['DOC','feed','material']]+[math.log1p(run)]
        row={'case':case,'run':run,'vb_mm':target,'target_status':'MEASURED' if target is not None else 'MISSING_NOT_IMPUTED','base':b,'status':'OK'}
        if any(v is None for v in b):
            row['status']='REFUSED_METADATA';out.append((row,None));continue
        acq={}
        for ch in CHANNELS:
            a=np.asarray(s[ch],float)
            if a.ndim!=1 or len(a)<START+N:
                row.update(status='REFUSED_SUPPORT',bad_channel=ch);break
            x=a[START-WINDOW:START+N]
            if not np.isfinite(x).all():
                row.update(status='REFUSED_GAP',bad_channel=ch);break
            acq[ch]=x.copy()
        out.append((row,acq if row['status']=='OK' else None))
    out.sort(key=lambda v:(v[0]['case'],v[0]['run']))
    assure(len(set((r['case'],r['run']) for r,_ in out))==len(out),'unique cases+runs')
    return out
def macro(rows):
    for row in rows:
        group=row['case'];run=row['run'];hist=[q for q in rows if q['case']==group and q['run'] in [run-3,run-2,run-1]]
        if row['status']!='OK' or len(hist)!=3 or any(q['status']!='OK' for q in hist):
            row['macro_status']='WARMUP_GAP_OR_REFUSED';continue
        p=np.array([r['simple']['raw'] for r in hist]); current=np.array(row['simple']['raw'])
        t=np.array([-3.,-2.,-1.]);tc=t-t.mean();avg=p.mean(axis=0);slope=tc@(p-avg)/(tc@tc)
        trend=avg+slope*(0-t.mean());res=current-trend
        row['macro_status']='OK';row['macro']={'history':p.flatten().tolist(),'trend':trend.tolist(),'resid':res.tolist(),'prior_runs':[q['run'] for q in hist]}
    return rows
def measure(mat,split,mono,workers):
    records=prepare_records(mat,split)
    if workers==1:
        init(mono);result=[one(r) for r in records]
    else:
        with concurrent.futures.ProcessPoolExecutor(max_workers=workers,initializer=init,initargs=(mono,)) as pool:
            result=list(pool.map(one,records,chunksize=2))
    return macro(result)
def f3vec(row,key):
    out=[]
    for ch in F3_CHANNELS:
        fields=row['f3'][ch][key]['fields']
        for name in sorted(fields):
            v=fields[name]['value']
            if name=='SpectralRegime':
                out.extend([float(v=='powerlaw_fbm') if v is not None else None,float(v=='nonqualified_spectrum') if v is not None else None])
            else:out.append(value(v) if isinstance(v,(int,float)) else None)
    return out
def histfeats(row,volet,branch):
    if row['status']!='OK':return None
    base=list(row['base']);s=row['simple']
    if volet=='macro':
        if row['macro_status']!='OK':return None
        m=row['macro']
        table={'BASE':[],'RAW_CUR':s['raw'],'RAW_HISTORY':m['history']+s['raw'],'MACRO_RESID':m['resid'],'MACRO_TREND':m['trend'],'MACRO_PAIR':m['trend']+m['resid']}
        return base+table[branch]
    table={'BASE':[],'RAW':s['raw'],'RAW_HIST':s['hist']+s['raw'],'RESID':s['resid'],'TREND':s['trend'],'PAIR':s['trend']+s['resid'],'RAW_RESID':s['raw']+s['resid']}
    if volet=='micro':return base+table[branch]
    if branch in table:return base+table[branch]
    if branch=='RAW29':return base+s['raw']+f3vec(row,'raw')
    if branch=='RESID29':return base+s['resid']+f3vec(row,'resid')
    if branch=='PAIR29':return base+s['trend']+s['resid']+f3vec(row,'raw')+f3vec(row,'resid')
    raise ValueError('branch')
def prefit(X,W,G):
    fields=[]
    for j,a in enumerate(X.T):
        valid=np.isfinite(a);n=int(valid.sum());ng=int(len(set(G[valid])));rec={'index':j,'n_fit_finite':n,'groups_fit_finite':ng}
        if n<8 or ng<4:
            rec.update(status='REJECT_SUPPORT');fields.append(rec);continue
        y=a[valid];med=float(np.median(y));std=float(np.std(y));maxabs=float(np.max(np.abs(y)))
        floor=max(1e-12,32*float(np.spacing(maxabs)))
        if not np.isfinite(std) or std<=floor:
            rec.update(status='REJECT_DISPERSION',resolution_floor=floor);fields.append(rec);continue
        rec.update(status='OK',median=med,std=std,minimum=float(y.min()),maximum=float(y.max()),mask_feature=bool(n<len(a)))
        fields.append(rec)
    return fields
def transform(X,pre):
    result=[];missing=np.zeros(len(X),int);outside=np.zeros(len(X),int)
    for r in pre:
        if r['status']!='OK':continue
        v=X[:,r['index']];ok=np.isfinite(v);missing+=~ok;outside+=ok&((v<r['minimum'])|(v>r['maximum']))
        y=np.zeros(len(X));y[ok]=(v[ok]-r['median'])/r['std'];result.append(y)
        if r['mask_feature']:result.append((~ok).astype(float))
    assure(result and np.isfinite(result).all(),'qualified finite design')
    return np.column_stack(result),missing,outside
def weights(g):
    out=np.array([1/np.count_nonzero(g==v) for v in g],float);return out*len(g)/out.sum()
def serialize_tree(t):
    tr=t.tree_
    return {'left':tr.children_left.tolist(),'right':tr.children_right.tolist(),'feature':tr.feature.tolist(),'threshold':tr.threshold.tolist(),'value':tr.value[:,0,0].tolist()}
def pred_model(spec,X):
    if spec['kind']=='ridge':return X@np.array(spec['coef'])+spec['intercept']
    # ExtraTrees predict accepts float32 design exactly as in sklearn.
    y=np.asarray(X,np.float32);out=np.zeros(len(y),float)
    for tr in spec['trees']:
        for i,row in enumerate(y):
            j=0
            while tr['left'][j]!=tr['right'][j]:
                j=tr['left'][j] if row[tr['feature'][j]]<=tr['threshold'][j] else tr['right'][j]
            out[i]+=tr['value'][j]
    return out/len(spec['trees'])
def train(rows):
    fits={}
    for group,branches in BRANCHES.items():
        fits[group]={}
        for branch in branches:
            vals=[(r,histfeats(r,group,branch)) for r in rows]
            vals=[(r,v) for r,v in vals if v is not None and r['vb_mm'] is not None]
            if not vals:fits[group][branch]={'status':'NO_TRAIN_SUPPORT'};continue
            X=np.array([v for r,v in vals],float);Y=np.array([r['vb_mm'] for r,v in vals]);G=np.array([r['case'] for r,v in vals]);W=weights(G)
            pre=prefit(X,W,G)
            X,missing,outside=transform(X,pre)
            fs={'status':'FIT','preprocessing':pre,'n':len(X),'group_n':len(set(G)),'feature_n':X.shape[1],'train_ids':[[r['case'],r['run']] for r,v in vals],'models':{}}
            for learner in LEARNERS:
                estimator=Ridge(alpha=10) if learner=='ridge' else ExtraTreesRegressor(n_estimators=160,min_samples_leaf=3,max_features=1.0,random_state=RNG_SEED,n_jobs=1)
                estimator.fit(X,Y,sample_weight=W)
                if learner=='ridge':spec={'kind':'ridge','coef':estimator.coef_.tolist(),'intercept':float(estimator.intercept_)}
                else:spec={'kind':'et','trees':[serialize_tree(t) for t in estimator.estimators_]}
                assure(np.allclose(pred_model(spec,X),estimator.predict(X),rtol=1e-12,atol=1e-12),'frozen tree parity')
                fs['models'][learner]=spec
            fits[group][branch]=fs
    return fits
def predictions(rows,fit):
    result={}
    for group,branches in BRANCHES.items():
        result[group]={}
        for branch in branches:
            f=fit[group][branch];result[group][branch]={}
            for learner in LEARNERS:
                out=[]
                for r in rows:
                    v=histfeats(r,group,branch);record={'case':r['case'],'run':r['run'],'vb_mm':r['vb_mm'],'pred_mm':None}
                    if v is None or f['status']!='FIT':
                        record.update(status='UNAVAILABLE_SUPPORT')
                    else:
                        X,miss,oor=transform(np.array([v],float),f['preprocessing'])
                        pred=float(pred_model(f['models'][learner],X)[0])
                        record.update(pred_mm=pred,status='PREDICTED' if r['vb_mm'] is not None else 'PREDICTED_TARGET_MISSING',missing_features=int(miss[0]),ood_feature_count=int(oor[0]))
                    out.append(record)
                result[group][branch][learner]=out
    return result
def score(pred):
    cases=sorted({r['case'] for r in pred})
    by={}
    for case in cases:
        rr=[r for r in pred if r['case']==case and r['vb_mm'] is not None and r['pred_mm'] is not None]
        err=[abs(r['vb_mm']-r['pred_mm']) for r in rr]
        by[str(case)]={'n':len(rr),'mae':float(np.mean(err)) if len(err)>=3 else None}
    return {'by_case':by,'n_eval':sum(v['n'] for v in by.values()),'groups_eval':sum(v['mae'] is not None for v in by.values()),'balanced_mae':float(np.mean([v['mae'] for v in by.values()])) if all(v['mae'] is not None for v in by.values()) else None}
def compare(ref,cand,primary=False):
    cases=sorted({r['case'] for r in ref});by={}
    for case in cases:
        d1={r['run']:r for r in ref if r['case']==case and r['vb_mm'] is not None and r['pred_mm'] is not None}
        d2={r['run']:r for r in cand if r['case']==case and r['vb_mm'] is not None and r['pred_mm'] is not None}
        common=sorted(set(d1)&set(d2));err1=[];err2=[]
        for run in common:
            a,b=d1[run],d2[run];assure(a['vb_mm']==b['vb_mm'],'paired target')
            err1.append(abs(a['vb_mm']-a['pred_mm']));err2.append(abs(b['vb_mm']-b['pred_mm']))
        v1=float(np.mean(err1)) if len(common)>=3 else None;v2=float(np.mean(err2)) if len(common)>=3 else None
        by[str(case)]={'common_n':len(common),'ref_mae':v1,'cand_mae':v2,'gain':v1-v2 if v1 is not None else None,'ref_n':len(d1),'cand_n':len(d2)}
    v=[x for x in by.values() if x['gain'] is not None]
    result={'by_case':by,'n_groups':len(v),'ref_balanced_mae':None,'cand_balanced_mae':None,'gain_mm':None,'relative_gain':None,'ci95':None,'p':None,'criterion':False}
    if len(v)==8:
        d=np.array([x['gain'] for x in v]);r=float(np.mean([x['ref_mae'] for x in v]));c=float(np.mean([x['cand_mae'] for x in v]));observed=float(d.mean());rel=observed/r if r>0 else None
        result.update(ref_balanced_mae=r,cand_balanced_mae=c,gain_mm=observed,relative_gain=rel)
        if primary:
            rng=np.random.default_rng(RNG_SEED);bs=d[rng.integers(0,len(d),size=(20000,len(d)))].mean(axis=1)
            perms=np.array(list(itertools.product([-1,1],repeat=len(d))),float)@d/len(d)
            p=float(np.count_nonzero(perms>=observed-1e-14)/len(perms))
            result.update(ci95=np.quantile(bs,[.025,.975]).tolist(),p=p)
    return result
def summarize(rows,pred):
    scores={v:{b:{l:score(rr) for l,rr in m.items()} for b,m in t.items()} for v,t in pred.items()}
    primary={}
    for learner in LEARNERS:
        for ref,cand in [('BASE','RAW'),('RAW','RESID'),('RAW','PAIR')]:
            primary[f'{learner}:{cand}_vs_{ref}']=compare(pred['micro'][ref][learner],pred['micro'][cand][learner],True)
    order=sorted(primary,key=lambda k:primary[k]['p'] if primary[k]['p'] is not None else 1.)
    running=0.
    for i,k in enumerate(order):
        o=primary[k];p=o['p'] if o['p'] is not None else 1.;running=max(running,min(1.,(len(order)-i)*p));o['p_holm']=running if o['p'] is not None else None
        o['criterion']=bool(o['n_groups']==8 and o['gain_mm']>=.01 and o['relative_gain'] is not None and o['relative_gain']>=.10 and o['ci95'][0]>0 and o['p_holm']<=.05)
    secondary={}
    for group,pairs in [('micro',[('RAW','TREND'),('RAW','RAW_HIST'),('RAW','RAW_RESID'),('BASE','RESID'),('BASE','PAIR')]),('macro',[('RAW_CUR','RAW_HISTORY'),('RAW_CUR','MACRO_RESID'),('RAW_CUR','MACRO_TREND'),('RAW_CUR','MACRO_PAIR'),('BASE','RAW_CUR')]),('f3',[('RAW','RAW29'),('RESID','RESID29'),('PAIR','PAIR29'),('RAW29','RESID29'),('RAW29','PAIR29')])]:
        secondary[group]={}
        for ref,cand in pairs:
            for learner in LEARNERS:secondary[group][f'{learner}:{cand}_vs_{ref}']=compare(pred[group][ref][learner],pred[group][cand][learner])
    f3states={};f3n=0
    for r in rows:
        if r['status']!='OK':continue
        for ch in F3_CHANNELS:
            for view in ['raw','resid']:
                b=r['f3'][ch][view];f3n+=1
                for field,entry in b['fields'].items():
                    key=f'{ch}:{view}:{field}'
                    a=f3states.setdefault(key,{'available':0,'unavailable':0})
                    a['available' if entry['value'] is not None else 'unavailable']+=1
    return {'rows':len(rows),'valid_micro':sum(r['status']=='OK' for r in rows),'valid_macro':sum(r['macro_status']=='OK' for r in rows),'target_observed':sum(r['vb_mm'] is not None for r in rows),'f3_batteries':f3n,'f3_states':f3states,'scores':scores,'primary':primary,'secondary':secondary,'adoption':any(all(primary[f'{l}:{b}_vs_RAW']['criterion'] and secondary['micro'][f'{l}:{b}_vs_BASE']['gain_mm'] is not None and secondary['micro'][f'{l}:{b}_vs_BASE']['gain_mm']>=0 for l in LEARNERS) for b in ['RESID','PAIR'])}
def selftest():
    rng=np.random.default_rng(RNG_SEED);a=3+2*np.arange(WINDOW+N,dtype=float)
    x,b,r=decomposition(a);assure(np.max(np.abs(r))<1e-10,'affine prediction')
    x,b,r=decomposition(np.ones(WINDOW+N)*1e8);assure(np.array_equal(x,b) and np.array_equal(r,np.zeros(N)),'constant')
    a=rng.normal(size=9000);v=a[START-WINDOW:START+N].copy();d=decomposition(v);a[START+N:]=1e7
    d2=decomposition(a[START-WINDOW:START+N]);assure(all(np.array_equal(x,y) for x,y in zip(d,d2)),'suffix')
    a=v.copy();a[WINDOW+10:]+=77; x,b,r=decomposition(a)
    assure(np.array_equal(b[:11],d[1][:11]) and np.array_equal(r[:10],d[2][:10]),'strictly causal')
    a=v+1000; x,b,r=decomposition(a);assure(np.max(abs(r-d[2]))<1e-9,'offset')
    a=v.copy();a[3]=np.nan
    try:decomposition(a)
    except ValueError:pass
    else:raise AssertionError('gaps')
    print('6 selftests passed')
def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['selftest','dev','held']);p.add_argument('--raw',type=Path);p.add_argument('--mono',type=Path);p.add_argument('--out',type=Path);p.add_argument('--fit',type=Path);p.add_argument('--permit');p.add_argument('--workers',type=int,default=2);a=p.parse_args()
    if a.mode=='selftest':selftest();return
    assure(a.raw is not None and a.mono is not None and a.out is not None and not a.out.exists(),'output contract')
    if a.mode=='held':assure(a.permit=='REMOTE_PREHELD_EXACT_READBACK_GO' and a.fit is not None,'HELD permission')
    assure(sha(a.mono)==MONO_SHA,'monolith hash')
    mat=source(a.raw);rows=measure(mat,a.mode.upper(),a.mono,a.workers)
    write(a.out/'measurements.json',rows)
    fit=train(rows) if a.mode=='dev' else read(a.fit)
    if a.mode=='dev':write(a.out/'fit.json',fit)
    pred=predictions(rows,fit);write(a.out/'predictions.json',pred)
    summ=summarize(rows,pred);write(a.out/'summary.json',summ)
    print(json.dumps({k:summ[k] for k in ['rows','valid_micro','valid_macro','target_observed','f3_batteries','adoption']},indent=2))
if __name__=='__main__':main()
