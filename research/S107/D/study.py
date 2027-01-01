"""Qualified small-range task classifier; human feature caches stay local."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[key]='1'
import pathlib,sys,importlib.util,json,hashlib,math,warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.spatial.distance import pdist
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
import sklearn,scipy
from fetch import ROOT,LOC,META,WAV,head,split,SEL
CORE=pathlib.Path(os.environ.get('TLOG_V346', ROOT/'../../s104/root/deliver/TLog_V3_4_6_Universel_Candidate.py')).resolve()
assert hashlib.sha256(CORE.read_bytes()).hexdigest()==json.loads((ROOT/'protocol_R1.json').read_text())['core_sha256']
sys.path.insert(0,str(CORE.parent))
import TLog_V3_4_6_Universel_Candidate as core
assert pathlib.Path(core.__file__).resolve()==CORE
P=json.loads((ROOT/'protocol_R1.json').read_text()); FIELDS=tuple(core.V25_BATTERY_NAMES); assert len(FIELDS)==29
ACT=['sit','walk','run']; MODELS=['RAW_U','U_GEO','RAW_T','T_GEO','T_29','T_29_GEO','MOTION_T']
def dump(path,x):
    pathlib.Path(path).write_text(json.dumps(x,sort_keys=True,allow_nan=False,separators=(',',':'))+'\n')
def load(path):return json.loads(pathlib.Path(path).read_text())
def sha(path):return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()
def decode212(b, n):
    assert len(b)==n*27
    s=np.frombuffer(b,np.uint8).reshape(-1,3).astype(np.int16)
    a=s[:,0]+((s[:,1]&15)<<8); c=s[:,2]+((s[:,1]>>4)<<8)
    v=np.stack([a,c],axis=1).reshape(n,18);v=np.where(v>=2048,v-4096,v)
    return v
def data(rec,t):
    n,g,base=head(rec,(META/(rec+'.hea')).read_bytes())
    x=decode212((WAV/f'{rec}_{t}.bin').read_bytes(),768)[:,SEL]
    assert x.shape==(768,4)
    out=(x-np.array(base)[SEL])/np.array(g)[SEL]
    return out,x
def rho(a,b):return float(np.corrcoef(a,b)[0,1]) if min(np.std(a),np.std(b))>0 else None
def normalize(z):
    return (z-z.mean(axis=0))/z.std(axis=0)
def basic(z,ordered=False):
    x,y=z.T; o={}
    for j,v in enumerate((x,y)):
        for k,val in zip(('mean','sd','range','q10','q25','q50','q75','q90'),[v.mean(),v.std(),np.ptp(v),*np.quantile(v,[.1,.25,.5,.75,.9])]):o[f'{j}.{k}']=float(val)
    zx,zy=normalize(z).T
    o.update({'cov':float(np.cov(z.T)[0,1]),'corr':rho(x,y),'corr_x2_y':rho(zx*zx,zy),'corr_x_y2':rho(zx,zy*zy)})
    ds=pdist(np.column_stack((zx,zy)));o.update({f'dist{i}':float(v) for i,v in enumerate(np.quantile(ds,[.1,.5,.9]))})
    if ordered:
        for j,v in enumerate((x,y)):
            o[f'{j}.lag1']=rho(v[:-1],v[1:]);o[f'{j}.absdiff']=float(np.mean(np.abs(np.diff(v))))
        for lag in [1,5]:o[f'xy.lag{lag}']=rho(x[:-lag],y[lag:]);o[f'yx.lag{lag}']=rho(y[:-lag],x[lag:])
    return o
def compact(r):
    v=r.get('value');return float(v) if isinstance(v,(int,float,np.integer,np.floating)) and np.isfinite(v) else None
def geo(z):
    z=normalize(z);z=z[np.lexsort(z[:,::-1].T)]
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        f=core.s80_f3_cloud_detail(z,order='unordered',max_points=420,seed=0,theiler=0)
        return {k:compact(r) for k,r in [('native.LB',core.levina_bickel_cloud_detail(z)),('native.TwoNN',core.two_nn_points_detail(z)),('native.PCA95',core.s46_pca95_cloud_detail(z)),('F3.LB',f['LevinaBickel']),('F3.TwoNN',f['TwoNN'])]}
def hist(z):
    out={}
    for j,v in enumerate(z.T):
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            q=core.s57_qualified_battery(np.ascontiguousarray(v),backend='f3',order='ordered_time',dt=.002,clock_provenance='S107-D header 500Hz exact grid')
        assert set(q['fields'])==set(FIELDS)
        for k,f in q['fields'].items():
            v=f['value']; key=f'{j}.{k}'
            if k=='SpectralRegime':
                out[key]=v if isinstance(v,str) else None
            else:out[key]=float(v) if isinstance(v,(int,float,np.integer,np.floating)) and np.isfinite(v) else None
    return out
def compute(rec):
    rows=[]; ok=0
    for t in [20,60,100]:
        try:z,adc=data(rec,t)
        except Exception:continue
        for n in [256,512,768]:
            z0=z[:n,:]; adc0=adc[:n,:]
            if np.any(adc0==-2048) or not np.isfinite(z0).all() or np.any(np.ptp(z0,axis=0)==0):continue
            p,m=z0[:,:2],z0[:,2:]
            b=basic(p);time=basic(p,True);g=geo(p);h=hist(p)
            rows.append({'rec':rec,'t':t,'n':n,'U':b,'T':time,'G':g,'H':h,'M':basic(m,True)})
    return rec,rows
def features(row,model):
    if model=='MOTION_T':return row['M']
    d=dict(row['U' if model.startswith('U_') or model=='RAW_U' else 'T'])
    if 'GEO' in model:d.update({'G.'+k:v for k,v in row['G'].items()})
    if '29' in model:d.update({'H.'+k:v for k,v in row['H'].items()})
    return d
def prepare(mode):
    recs=load(LOC/'qualified.json')
    recs=[r for r in recs if (split(int(r[1:r.index('_')]))=='HELD')==(mode=='held')]
    rows=[]
    with ProcessPoolExecutor(max_workers=2) as ex:
        for i,(r,res) in enumerate(ex.map(compute,recs)):
            rows+=res
            if (i+1)%6==0:print('features',i+1,'/',len(recs),flush=True)
    dump(LOC/f'features_{mode}.json',rows)
    print('finished feature rows',len(rows),flush=True)
def completed(rows):
    output={}
    for r in rows:
        i=int(r['rec'][1:r['rec'].index('_')]);output.setdefault(i,[]).append(r)
    return {i:rr for i,rr in output.items() if len(rr)==27 and len({(r['rec'],r['t'],r['n']) for r in rr})==27 and set(r['rec'].split('_')[1] for r in rr)==set(ACT)}
def make_encoder(rows,model):
    fs=[features(r,model) for r in rows]; keys=sorted(set().union(*(f.keys() for f in fs)))
    cfg={}
    for k in keys:
        vals=[f.get(k) for f in fs]
        if any(isinstance(v,str) for v in vals):
            cfg[k]={'cat':sorted(set(v for v in vals if isinstance(v,str)))}
        else:
            fin=[float(v) for v in vals if v is not None]; med=float(np.median(fin)) if fin else 0.; mad=float(np.std(fin)) if fin else 0.
            cfg[k]={'median':med,'scale':mad if mad>max(1e-12,abs(med)*1e-12) else 1.}
    return cfg
def encode(rows,model,cfg):
    xs=[]
    for r in rows:
        f=features(r,model);x=[]
        for k,p in cfg.items():
            v=f.get(k)
            if 'cat' in p: x.extend([int(v==c) for c in p['cat']]+[int(v not in p['cat'])])
            else:x.extend([0. if v is None else float(np.clip((v-p['median'])/p['scale'],-12,12)),int(v is None)])
        xs.append(x)
    return np.asarray(xs,np.float64)
def labels(rows):return np.array([ACT.index(r['rec'].split('_')[1]) for r in rows])
def fit(rows,model,algo,cfg):
    x,y=encode(rows,model,cfg),labels(rows)
    est=(LogisticRegression(C=.1,max_iter=2000,random_state=107) if algo=='LR' else ExtraTreesClassifier(n_estimators=128,min_samples_leaf=2,random_state=107,n_jobs=1))
    est.fit(x,y);return est
def task_scores(est,subjects,model,cfg):
    per=[];acc=[]
    for i,rows in sorted(subjects.items()):
        pred=est.predict_proba(encode(rows,model,cfg));ys=labels(rows)
        pr=np.stack([pred[ys==j].mean(axis=0) for j in range(3)])
        per.append(np.mean(np.sum((pr-np.eye(3))**2,axis=1)));acc.append(np.mean(np.argmax(pr,axis=1)==np.arange(3)))
    return np.array(per),np.array(acc)
def counts(rows,groups):
    return {s:{'windows':sum(split(int(r['rec'][1:r['rec'].index('_')]))==s for r in rows),'complete':sum(split(i)==s for i in groups)} for s in ['DEV','CAL','HELD']}
def model_run(mode):
    rows=load(LOC/'features_preheld.json'); grp=completed(rows);dev={i:r for i,r in grp.items() if split(i)=='DEV'};cal={i:r for i,r in grp.items() if split(i)=='CAL'};train=[r for i,z in sorted(dev.items()) for r in z]
    if len(dev)<8 or len(cal)<3: raise RuntimeError('preheld subject support')
    cfg={m:make_encoder(train,m) for m in MODELS};calout={};seed={}
    for m in MODELS:
        for algo in ('LR','ET'):
            est=fit(train,m,algo,cfg[m]); sc,ac=task_scores(est,cal,m,cfg[m]);calout[f'{m}|{algo}']={'brier':float(sc.mean()),'acc':float(ac.mean())}
    pre={'n_DEV':len(dev),'n_CAL':len(cal),'preheld_features_sha256':sha(LOC/'features_preheld.json'),'encoder_sha256':hashlib.sha256(json.dumps(cfg,sort_keys=True).encode()).hexdigest(),'cal_metrics':calout}
    if mode=='train':
        dump(ROOT/'preheld_seal.json',pre); return
    assert pre==load(ROOT/'preheld_seal.json')
    held_rows=load(LOC/'features_held.json');held=completed(held_rows)
    if len(held)<6: raise RuntimeError('held subject support')
    allscores={};result={'status':'TASK_CLASSIFICATION_PILOT','subjects':counts(rows+held_rows,grp|held),'models':{},'checks':{},'availability':{},'raw_partial_sha256':{m:sha(LOC/f'ranges_{m}.json') for m in ['preheld','held']},'preheld_seal_sha256':sha(ROOT/'preheld_seal.json'),'versions':{'numpy':np.__version__,'scipy':scipy.__version__,'sklearn':sklearn.__version__}}
    for s,rr in [('DEV',train),('CAL',[r for z in cal.values() for r in z]),('HELD',[r for z in held.values() for r in z])]:
        result['availability'][s]={'windows':len(rr),'historical':{k:sum(r['H'].get(k) is not None for r in rr) for k in sorted(rr[0]['H'])},'geometry':{k:sum(r['G'].get(k) is not None for r in rr) for k in rr[0]['G']}}
    for m in MODELS:
        for algo in ('LR','ET'):
            est=fit(train,m,algo,cfg[m]);sc,ac=task_scores(est,held,m,cfg[m]);key=f'{m}|{algo}';allscores[key]=sc
            result['models'][key]={'brier':float(sc.mean()),'accuracy':float(ac.mean()),'subject_n':len(held)}
    rng=np.random.default_rng(107); ix=rng.integers(0,len(held),(10000,len(held)))
    for model,base in [('U_GEO','RAW_U'),('T_29_GEO','T_29'),('T_GEO','RAW_T'),('T_29','RAW_T')]:
        passed=[]
        for a in ('LR','ET'):
            d=allscores[f'{base}|{a}']-allscores[f'{model}|{a}']; rel=float(d.mean()/allscores[f'{base}|{a}'].mean());ci=[float(q) for q in np.quantile(d[ix].mean(axis=1),[.005,.995])];result['checks'][f'{base}->{model}|{a}']={'gain':float(d.mean()),'relative':rel,'CI99':ci,'pass':bool(rel>=.05 and ci[0]>0)}
    dump(ROOT/'results.json',result)
if __name__=='__main__':
    if sys.argv[1] in ('preheld','held'): prepare(sys.argv[1])
    elif sys.argv[1] in ('train','final'): model_run(sys.argv[1])
    else:raise ValueError(sys.argv[1])
