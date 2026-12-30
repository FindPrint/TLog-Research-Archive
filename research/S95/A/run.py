"""S95-A: synthetic paired observations, frozen train/cal; held only after parent GO."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('OMP_NUM_THREADS','1')
os.environ.setdefault('MKL_NUM_THREADS','1')
import argparse,sys,hashlib,json,math,importlib.util,zipfile,concurrent.futures
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.metrics import brier_score_loss
HERE=Path(__file__).resolve().parent
MON=HERE.parent/'TLog_V3_4_1_Universel_Candidate.py'
SHA='38fe9c94a17772270d29a05120bf5115a256ea5e98e2983203de7940bb443ba2'
assert hashlib.sha256(MON.read_bytes()).hexdigest()==SHA
spec=importlib.util.spec_from_file_location('tlog_s95a',MON)
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
REG=m.h8_registry()
FIELDS=list(REG['fields'])
assert len(FIELDS)==29 and len(set(FIELDS))==29
PART={'dev':(24,95110101),'cal':(32,95110102),'held':(48,95110103)}
STATES=('NULL','PHYS_POS','PHYS_NEG','SENSOR_POS','SENSOR_NEG')
ROLES=('U','Y','R','C')
VIEWS={'RED':('U','Y','R'),'COMP':('U','Y','C')}
WINDOWS=((0,64),(64,128),(128,192),(64,192),(0,192))
WNAMES=('EARLY','MIDDLE','MICRO','MESO','MACRO')
CONFIGS=('SIMPLE','SIMPLE_29','SIGNED','TRANSVERSE')
def js(o):return json.dumps(o,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n'
def write(p,o):(HERE/p).write_text(js(o))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def scalar(v):return None if not np.isfinite(v) else float(v)
def normalize(a):return (a-a.mean())/(a.std()+1e-10)
def corr(x,y):
    if np.std(x)<1e-12 or np.std(y)<1e-12:return 0.
    return float(np.corrcoef(x,y)[0,1])
def delay(x,k):
    return np.r_[np.repeat(x[0],k),x[:-k]] if k else x.copy()
def control(rng,family):
    n=192;a=rng.normal(size=n);u=np.zeros(n)
    if family=='AR':
        p=rng.uniform(.3,.7)
        for i in range(1,n):u[i]=p*u[i-1]+a[i]
    elif family=='OSC':
        t=np.arange(n);u=np.sin(t*rng.uniform(.17,.35)+rng.uniform(0,2*np.pi))+.35*a
    elif family=='TANH':
        p=rng.uniform(.7,1.2)
        for i in range(1,n):u[i]=np.tanh(p*u[i-1]+a[i])
    elif family=='MIX':
        t=np.arange(n);u=np.sin(t*rng.uniform(.10,.25))+np.sin(t*rng.uniform(.38,.55))+.35*a
    else:raise ValueError(family)
    u=normalize(u)
    # Shared observation stimulus, coincident amplitude change does not imply cascade
    u[64:] *= rng.uniform(1.3,2.1)
    return u
def transform(u,family):
    if family in ('AR','OSC'):return u+.15*u**3
    return np.tanh(u)+.15*u
def get_battery(x):
    r=m.f3_compute_29_typed(np.asarray(x),m_embed=6)
    assert set(r['fields'])==set(FIELDS)
    return {'support':r['support'],'status':r['status'],'fields':{k:{'value':r['fields'][k]['value'],'status':r['fields'][k]['status'],'qualification':r['fields'][k].get('qualification')} for k in FIELDS}}
def world(arg):
    part,i=arg
    rng=np.random.default_rng(np.random.SeedSequence([PART[part][1],i]))
    family=(('AR','OSC') if part!='held' else ('TANH','MIX'))[i%2]
    u=control(rng,family);g=transform(u,family)
    lag=int(rng.choice([6,8,10] if part!='held' else [5,9,13]))
    sig=float(rng.uniform(.10,.25) if part!='held' else rng.uniform(.16,.38))
    noises=rng.normal(size=(4,192))*sig
    # Independent acquisition noise; Y, R exactly paired between physical and sensor state.
    us=u+noises[0]
    lagged=delay(g,2*lag)
    middle=delay(g,lag)
    rows=[];cache={}
    for state in STATES:
        phys=state.startswith('PHYS')
        sign=-1 if state.endswith('NEG') else 1
        y=g if state=='NULL' else sign*lagged
        c=g if state=='NULL' else sign*(middle if phys else g)
        signals={'U':us,'Y':y+noises[1],'R':y+noises[2],'C':c+noises[3]}
        # Reverse and common joint permutation retain all same-time tuple distributions.
        perm=np.random.default_rng(np.random.SeedSequence([95119123,PART[part][1],i])).permutation(192)
        batteries={}
        for role,v in signals.items():
            batteries[role]={}
            # All ordered 29 fields at 5 distinct windows, cached only exact byte rows.
            for name,(a,b) in zip(WNAMES,WINDOWS):
                z=v[a:b];key=z.tobytes()
                if key not in cache:cache[key]=get_battery(z)
                batteries[role][name]=cache[key]
        rows.append(dict(part=part,world=i,family=family,state=state,physical=int(phys),direction=sign,
                         lag=lag,cutoff=192,axis={'kind':'time','unit':'sample_step','start':0,'stop_exclusive':192,'step':1},
                         roles={'U':'control','Y':'target','R':'redundant_flux','C':'complementary_flux'},
                         signals={k:v.tolist() for k,v in signals.items()},permutation=perm.tolist(),batteries=batteries))
    for a,b in ((1,3),(2,4)):
        for role in ('U','Y','R'):
            assert rows[a]['signals'][role]==rows[b]['signals'][role]
            assert rows[a]['batteries'][role]==rows[b]['batteries'][role]
    return rows
def generate(part,workers,limit=None):
    n=PART[part][0] if limit is None else limit
    rows=[]
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as pool:
        for r in pool.map(world,[(part,i) for i in range(n)]):
            rows+=r
            if len(rows)//len(STATES)%4==0:print(part,len(rows)//len(STATES),flush=True)
    return rows
def values(b):
    f=b['fields']
    out=[]
    for k in FIELDS:
        v=f[k]['value']
        if k=='SpectralRegime':
            # category never made a numeric dimension
            out.extend([float(v=='powerlaw_fbm'),float(v=='powerlaw_fgn'),float(v=='nonqualified_spectrum'),float(v is None)])
        else:out.extend([np.nan if v is None else float(v),float(v is None)])
    return out
def typed_numeric(b,k):
    v=b['fields'][k]['value'];return float(v) if isinstance(v,(int,float)) else np.nan
NUM=[k for k in FIELDS if k!='SpectralRegime']
def simple(signals,view,order='ordered'):
    out=[]
    for name,(a,b) in zip(WNAMES,WINDOWS):
        for role in VIEWS[view]:
            z=signals[role][a:b]
            out += [float(z.mean()),float(z.std()),float(np.quantile(z,.1)),float(np.quantile(z,.9)),corr(z[:-1],z[1:])]
        roles=VIEWS[view]
        for ai,ra in enumerate(roles):
            for rb in roles[ai+1:]:
                x=signals[ra][a:b];y=signals[rb][a:b]
                out += [corr(x,y)]
                for k in (2,4,6,8,12,16,24):
                    out += [corr(x[:-k],y[k:]),corr(y[:-k],x[k:])]
    return out
def transverse(signals,view):
    # strictly invariant as multiset of tuples: full support, no ordered feature.
    # Canonical lexicographic sorting before floating arithmetic.
    X=np.column_stack([signals[k] for k in VIEWS[view]])
    X=X[np.lexsort(tuple(X[:,k] for k in reversed(range(X.shape[1]))))]
    out=[]
    for x in X.T:out += [float(x.mean()),float(x.std()),*np.quantile(x,[.1,.25,.5,.75,.9]).tolist()]
    for i in range(X.shape[1]):
        for j in range(i+1,X.shape[1]):out += [corr(X[:,i],X[:,j]),corr(X[:,i]**2,X[:,j]**2)]
    return out
def signed(row,view):
    # Same-estimator differences only; all signs preserved, no mean of anchors.
    f=row['batteries'];out=[]
    for role in VIEWS[view]:
        for a,b in (('EARLY','MIDDLE'),('MIDDLE','MICRO'),('MICRO','MESO'),('MESO','MACRO')):
            for k in NUM:
                x=typed_numeric(f[role][a],k);y=typed_numeric(f[role][b],k)
                out.extend([y-x,float(np.isfinite(x) and np.isfinite(y)),np.sign(y-x)])
    for ra,rb in zip(VIEWS[view],VIEWS[view][1:]):
        for a,b in (('EARLY','MIDDLE'),('MIDDLE','MICRO'),('MICRO','MESO'),('MESO','MACRO')):
            for k in NUM:
                da=typed_numeric(f[ra][b],k)-typed_numeric(f[ra][a],k)
                db=typed_numeric(f[rb][b],k)-typed_numeric(f[rb][a],k)
                out.extend([np.sign(da)*np.sign(db),np.sign(da),np.sign(db)])
    return out
def row_features(row,view,config):
    signals={k:np.asarray(v) for k,v in row['signals'].items()}
    if config=='TRANSVERSE':return transverse(signals,view)
    x=simple(signals,view)
    if config in ('SIMPLE_29','SIGNED'):
        for r in VIEWS[view]:
            for s in WNAMES:x+=values(row['batteries'][r][s])
    if config=='SIGNED':x+=signed(row,view)
    return x
def fit(rows):
    models={}
    for view in VIEWS:
        for config in CONFIGS:
            X=np.array([row_features(r,view,config) for r in rows]);y=[r['physical'] for r in rows]
            for name in ('LR','ET'):
                clf=LogisticRegression(C=.2,max_iter=1000,solver='lbfgs') if name=='LR' else ExtraTreesClassifier(n_estimators=128,min_samples_leaf=3,max_features='sqrt',random_state=95115555,n_jobs=1)
                mod=make_pipeline(SimpleImputer(strategy='median',keep_empty_features=True),StandardScaler(),clf)
                mod.fit(X,y)
                models[(view,config,name)]=mod
    return models
def predict(rows,models):
    return {'|'.join(k):v.predict_proba(np.array([row_features(r,*k[:2]) for r in rows]))[:,1].tolist() for k,v in models.items()}
def c7raw(row):
    # Predeclared candidate max absolute change across 2 adjacent sequential blocks,
    # 28 numeric fields × 3 roles, calibrated by independent NULL whole worlds.
    out=[]
    for r in VIEWS['COMP']:
        for a,b in (('EARLY','MIDDLE'),('MIDDLE','MICRO')):
            for k in NUM:
                out.append(typed_numeric(row['batteries'][r][b],k)-typed_numeric(row['batteries'][r][a],k))
    return np.array(out)
def calibrate_c7(dev,cal):
    raw=np.array([c7raw(r) for r in dev if r['state']=='NULL'])
    # abstain on all-missing or near-zero dispersion; no artificial epsilon amplification
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        center=np.nanmedian(raw,axis=0);iqr=np.nanpercentile(raw,75,axis=0)-np.nanpercentile(raw,25,axis=0)
    eligible=(np.sum(np.isfinite(raw),axis=0)>=math.ceil(.8*len(raw))) & (iqr>1e-8*np.maximum(1,np.abs(center)))
    def scores(rows):
        a=np.array([c7raw(r) for r in rows])[:,eligible]
        z=np.abs((a-center[eligible])/iqr[eligible])
        # qualify at least 80% of DEV-eligible dimensions, max over present only.
        return [None if np.mean(np.isfinite(x))<.8 else float(np.nanmax(x)) for x in z]
    z=scores([r for r in cal if r['state']=='NULL'])
    zz=sorted(x for x in z if x is not None)
    rank=math.ceil(.95*(len(zz)+1))
    cutoff=zz[rank-1] if rank<=len(zz) else None
    return {'center':[scalar(v) for v in center],'iqr':[scalar(v) for v in iqr],'eligible':eligible.tolist(),'cal_scores':z,'cutoff':cutoff}
def c7predict(rows,info):
    c=np.array([np.nan if v is None else v for v in info['center']]);s=np.array([np.nan if v is None else v for v in info['iqr']]);e=np.array(info['eligible'])
    out=[]
    for r in rows:
        z=np.abs((c7raw(r)[e]-c[e])/s[e]);out.append(None if np.mean(np.isfinite(z))<.8 else float(np.nanmax(z)))
    return out
def paired_ci(rows,d):
    g=np.array([np.mean([v for r,v in zip(rows,d) if r['world']==w]) for w in sorted({r['world'] for r in rows})])
    boot=np.random.default_rng(95119999).choice(g,(5000,len(g)),replace=True).mean(1)
    return [float(g.mean()),*np.quantile(boot,[.005,.995]).tolist()]
def compare(rows,loss,base,new):
    ci=paired_ci(rows,loss[base]-loss[new]);return dict(base=base,new=new,gain_ci99=ci,passes=bool(ci[0]>=.01 and ci[1]>0))
def upper(k,n):
    if not n:return None
    z=1.96;p=k/n
    return float((p+z*z/(2*n)+z*np.sqrt(p*(1-p)/n+z*z/(4*n*n)))/(1+z*z/n))
def summarize(rows,pred,gate):
    y=np.array([r['physical'] for r in rows]);loss={k:(np.array(v)-y)**2 for k,v in pred.items()}
    metrics={k:dict(brier=float(l.mean()),error=float(np.mean((np.array(pred[k])>=.5)!=y)),by_family={f:float(np.mean([v for r,v in zip(rows,l) if r['family']==f])) for f in sorted({r['family'] for r in rows})}) for k,l in loss.items()}
    contrasts=[]
    for alg in ('LR','ET'):
        for view in VIEWS:
            for a,b in [('SIMPLE','SIMPLE_29'),('SIMPLE_29','SIGNED'),('TRANSVERSE','SIGNED'),('SIMPLE','SIGNED')]:
                contrasts.append(compare(rows,loss,f'{view}|{a}|{alg}',f'{view}|{b}|{alg}'))
        for cfg in CONFIGS:contrasts.append(compare(rows,loss,f'RED|{cfg}|{alg}',f'COMP|{cfg}|{alg}'))
    # Structural alias means every RED probability must be identical for paired states.
    alias={}
    n_pairs=len(rows)//5*2
    for k,p in pred.items():
        if not k.startswith('RED'):continue
        alias[k]=sum(p[i+a]==p[i+b] for i in range(0,len(rows),5) for a,b in ((1,3),(2,4)))
        assert alias[k]==n_pairs
    c7=c7predict(rows,gate);null=[x for r,x in zip(rows,c7) if r['state']=='NULL'];alt=[x for r,x in zip(rows,c7) if r['state']!='NULL'];cut=gate['cutoff']
    fp=sum(x is not None and cut is not None and x>cut for x in null);tp=sum(x is not None and cut is not None and x>cut for x in alt)
    c7info=dict(cutoff=cut,eligible=sum(gate['eligible']),false_alerts=fp,null_count=len(null),null_estimable=sum(x is not None for x in null),false_wilson_upper=upper(fp,len(null)),detections=tp,alternate_count=len(alt),alternate_estimable=sum(x is not None for x in alt),passes=bool(cut is not None and upper(fp,len(null))<=.10 and tp/len(alt)>=.5 and sum(x is not None for x in null)/len(null)>=.8))
    # Test orientation against same-time tuple-preserving reversal/permutation.
    # Only raw simple models are used on changed order (no pretending re-used 29 battery).
    temporal={}
    for v in VIEWS:
        for a in ('LR','ET'):
            key=f'{v}|SIMPLE|{a}'
            temporal[key]={}
            model=MODELS[(v,'SIMPLE',a)]
            for mode in ('REVERSE','PERMUTE'):
                xs=[];invariance=0
                for r in rows:
                    sig={k:np.asarray(x) for k,x in r['signals'].items()};ix=np.arange(192)[::-1] if mode=='REVERSE' else np.array(r['permutation']);changed={k:x[ix] for k,x in sig.items()}
                    assert transverse(sig,v)==transverse(changed,v);invariance+=1
                    xs.append(simple(changed,v))
                p=model.predict_proba(xs)[:,1]
                temporal[key][mode]={'brier':float(np.mean((p-y)**2)),'transverse_exact':invariance,'gain_ordered_ci99':paired_ci(rows,(p-y)**2-loss[key])}
    # Direct lag diagnostic (absolute cross-correlation signed by direction, never causal).
    # Measures U→Y, U→C, C→Y on full common axis, compare known synthetic mechanism.
    paths=[]
    for r in rows:
        sig={k:np.asarray(x) for k,x in r['signals'].items()}
        p={}
        for a,b in [('U','C'),('C','Y'),('U','Y')]:
            vals=[]
            for lag in range(-30,31):
                x,y=sig[a],sig[b]
                z=corr(x[-lag:],y[:lag]) if lag<0 else corr(x[:-lag],y[lag:]) if lag else corr(x,y)
                vals.append(z)
            j=int(np.argmax(np.abs(vals)));p[a+'>'+b]={'lag':j-30,'signed_corr':vals[j],'all_lags':vals}
        paths.append(dict(world=r['world'],state=r['state'],family=r['family'],paths=p))
    status={}
    for k in FIELDS:
        status[k]={role:{w:sum(r['batteries'][role][w]['fields'][k]['value'] is not None for r in rows) for w in WNAMES} for role in ROLES}
    return {'metrics':metrics,'contrasts':contrasts,'aliases':alias,'alias_pairs':n_pairs,'c7':c7info,'orientation':temporal,'paths':paths,'status_estimable':status}
def freeze(workers):
    dev=generate('dev',workers);cal=generate('cal',workers)
    write('DEV.json',dev);write('CAL.json',cal)
    models=fit(dev);write('CAL_PRED.json',predict(cal,models));write('C7_FROZEN.json',calibrate_c7(dev,cal))
    p=['run.py','PROTOCOL_FR.md','DEV.json','CAL.json','CAL_PRED.json','C7_FROZEN.json','REGISTRY.json']
    write('REGISTRY.json',REG)
    write('PREHELD.json',{'files':{x:sha(HERE/x) for x in p},'monolith_sha256':SHA,'held_opened':False})
    with zipfile.ZipFile(HERE/'S95_A_PREHELD.zip','w',zipfile.ZIP_DEFLATED) as z:
        for x in p+['PREHELD.json']:z.write(HERE/x,x)
    print('PREHELD',sha(HERE/'S95_A_PREHELD.zip'),flush=True)
def load_preheld():
    pre=json.loads((HERE/'PREHELD.json').read_text())
    for k,v in pre['files'].items():assert sha(HERE/k)==v,k
    dev=json.loads((HERE/'DEV.json').read_text());cal=json.loads((HERE/'CAL.json').read_text())
    models=fit(dev)
    assert js(predict(cal,models))==(HERE/'CAL_PRED.json').read_text()
    assert js(calibrate_c7(dev,cal))==(HERE/'C7_FROZEN.json').read_text()
    return models,json.loads((HERE/'C7_FROZEN.json').read_text())
def held(workers):
    global MODELS
    MODELS,gate=load_preheld()
    rows=generate('held',workers);write('HELD.json',rows)
    pred=predict(rows,MODELS);write('HELD_PRED.json',pred)
    write('RESULTS.json',summarize(rows,pred,gate))
def replay(workers):
    global MODELS
    MODELS,gate=load_preheld();rows=json.loads((HERE/'HELD.json').read_text())
    # Recalculate 4 independent worlds (2 mechanisms each family) all batteries.
    selected=generate('held',workers,4)
    assert js(selected)==js(rows[:len(selected)])
    pred=predict(rows,MODELS)
    assert js(pred)==(HERE/'HELD_PRED.json').read_text()
    assert js(summarize(rows,pred,gate))==(HERE/'RESULTS.json').read_text()
    write('REPLAY.json',{'held_worlds_recomputed':4,'all_predictions_and_results_exact':True,'all_preheld_files_exact':True,'all_cal_predictions_exact':True})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['freeze','held','replay']);p.add_argument('--workers',type=int,default=2);args=p.parse_args()
    globals()[args.mode](args.workers)
