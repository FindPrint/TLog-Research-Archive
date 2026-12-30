"""S95-C paired equal slot acquisition; public reproducible pilot; no medical data."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1';os.environ['MKL_NUM_THREADS']='1'
import argparse,hashlib,importlib.util,sys,json,math,zipfile,re,warnings
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.stats import beta
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
warnings.filterwarnings('ignore',category=RuntimeWarning)
HERE=Path(__file__).resolve().parent
MON=HERE.parent/'TLog_V3_4_1_Universel_Candidate.py'
SHA='38fe9c94a17772270d29a05120bf5115a256ea5e98e2983203de7940bb443ba2'
DATA=HERE/'private/twin.zip';DATA_SHA='e8801de3a98d3db2b48fccf0be4d681879a1441f5732ac6fbee1c48a05b49167'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(MON)==SHA
spec=importlib.util.spec_from_file_location('tlog95c',MON)
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
FIELDS=list(m.V25_BATTERY_NAMES);assert len(FIELDS)==29
PART={'DEV':(24,95030101),'CAL':(24,95030102),'HELD':(48,95030103)}
BOARDS={'DEV':[1,2],'CAL':[3],'HELD':[4,5]}
GASES=['CO','Ea','Ey','Me']
CASES=['NULL','PHYS','SENSOR','MIX']
VIEWS={'RED':['Y','R'],'COMP':['Y','C'],'COMMON_BIAS':['Y','R']}
CONFIGS=['RAW','RAW29','29']
MODELS=['LR','ET']
def serialize(x):
    if isinstance(x,np.ndarray):return x.tolist()
    if isinstance(x,np.generic):return x.item()
    raise TypeError(type(x))
def dump(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,ensure_ascii=False,allow_nan=False,default=serialize,separators=(',',':'))+'\n')
def load(p):return json.loads(Path(p).read_text())
def quant(x,q):return np.round(x/q)*q
def measure(x,dt,provenance,res=None):
    r=m.s57_qualified_battery(x,backend='f3',order='ordered_time' if dt is not None else 'undeclared',dt=dt,clock_provenance=provenance if dt is not None else None,resolution=res)
    return {k:{'value':v['value'],'status':v['status']} for k,v in r['fields'].items()}
def sim(part,limit=None):
    n,seed=PART[part]; rng=np.random.default_rng(seed);rows=[]
    for g in range(n if limit is None else limit):
        # independent experimental worlds; challenge transfers from abrupt/linear to smooth/hysteretic.
        t=np.arange(128);u=np.tile(np.array([-1.,-.5,0,.5,1.,.5,0,-.5]),16)
        amp=rng.uniform(.7,1.4); phase=rng.uniform(0,2*np.pi)
        z=np.zeros(128);eps=rng.normal(0,.16,128)
        rho=rng.uniform(.1,.78)
        for i in range(1,128):z[i]=rho*z[i-1]+eps[i]
        base=amp*u+z+.1*np.sin(t*.11+phase)
        k=int(rng.integers(52,68));tau=t-k
        strength=rng.choice([-1,1])*rng.uniform(.22,1.0)
        fam=(['step_input','ramp_offset'] if part!='HELD' else ['saturating_input','pulse_offset'])[g%2]
        if fam=='step_input': h=strength*(tau>=0)*u
        elif fam=='ramp_offset':h=strength*np.clip(tau/25,0,1)
        elif fam=='saturating_input':h=strength*(1-np.exp(-np.maximum(tau,0)/9))*np.tanh(2*u)
        else:h=strength*np.where(tau>=0,np.exp(-np.maximum(tau,0)/24),0)
        q=float(rng.choice([.005,.025,.07] if part!='HELD' else [.01,.04,.09]))
        scale=float(rng.uniform(.8,1.2)); offset=float(rng.uniform(-.25,.25))
        # Exactly same secondary acquisition slots & distribution of sensor noise.
        e1=rng.normal(0,.10,128); e2=rng.normal(0,.10,128)
        for case in CASES:
            phys=case in ('PHYS','MIX');sensor=case in ('SENSOR','MIX')
            latent=base+h if phys else base
            observed=(base+2*h if case=='MIX' else base+h if case in ('PHYS','SENSOR') else base)
            y=quant(observed+e1,q);r=quant(scale*observed+offset+e2,q)
            c=quant(scale*latent+offset+e2,q)
            signals={'Y':y,'R':r,'C':c}
            rows.append(dict(world=g,case=case,partition=part,family=fam,truth=int(phys),sensor=int(sensor),intervention=u,axis=t,
                q=q,signal=signals,fields={p:measure(v,1.,'synthetic declared axis',q) for p,v in signals.items()}))
        a,b=rows[-3],rows[-2] # PHYS vs SENSOR
        for r in ('Y','R'):
            assert np.array_equal(a['signal'][r],b['signal'][r])
            assert a['fields'][r]==b['fields'][r]
        assert any(a['signal']['C']!=b['signal']['C'])
    return rows
def raw_features(x,u=None):
    # All signed quantities independent per channel; no across-estimator mean.
    x=np.asarray(x,float);chunks=np.array_split(x,4);f=[]
    for a in chunks:
        f += [float(np.mean(a)),float(np.std(a)),*np.quantile(a,[.1,.5,.9]),float(a[-1]-a[0]),float(np.mean(np.diff(a)**2))]
    if u is not None:
        for a,b in zip(chunks,np.array_split(u,4)):
            f.append(float(np.dot(a-a.mean(),b-b.mean())/(np.dot(b-b.mean(),b-b.mean())+1e-12)))
    f.extend([float(np.mean(chunks[-1])-np.mean(chunks[0])),float(np.std(chunks[-1])-np.std(chunks[0]))])
    return f
def field_features(d):
    out=[]
    for k in FIELDS:
        val=d[k]['value']; status=d[k]['status']
        if k=='SpectralRegime':
            out.extend([int(val=='powerlaw_fbm'),int(val=='nonqualified_spectrum'),int(val is not None)])
        else:
            out.extend([float(val) if status in ('AVAILABLE_POINT','AVAILABLE_ZERO') and val is not None and math.isfinite(float(val)) else np.nan,int(status in ('AVAILABLE_POINT','AVAILABLE_ZERO'))])
    return out
def feats(row,view,config):
    names=VIEWS[view];u=row.get('intervention');f=[]
    for p in names:
        if config in ('RAW','RAW29'):f+=raw_features(row['signal'][p],u)
        if config in ('29','RAW29'):f+=field_features(row['fields'][p])
    return f
def train(dev,real=False):
    fits={}
    views=['RED','COMP']
    for v in views:
        for c in CONFIGS:
            X=np.array([feats(r,v,c) for r in dev]); y=[r['truth'] for r in dev]
            for mode in MODELS:
                clf=LogisticRegression(C=.5,max_iter=2000,random_state=9503) if mode=='LR' else ExtraTreesClassifier(n_estimators=96,min_samples_leaf=2,max_features='sqrt',random_state=9503,n_jobs=1)
                estimator=make_pipeline(SimpleImputer(strategy='median',keep_empty_features=True),StandardScaler(),clf)
                estimator.fit(X,y)
                fits[(v,c,mode)]=estimator
    return fits
def predict(rows,fits,real=False):
    out={}
    for (v,c,mode),fit in fits.items():
        vv=v
        X=np.array([feats(r,v,c) for r in rows])
        out['|'.join((v,c,mode))]=fit.predict_proba(X)
        if not real and v=='COMP':
            out['|'.join(('COMMON_BIAS',c,mode))]=fit.predict_proba(np.array([feats(r,'COMMON_BIAS',c) for r in rows]))
    return out
def upper(k,n):return 1. if k==n or n==0 else float(beta.ppf(.95,k+1,n-k))
def tune(rows,preds,real=False):
    y=np.array([r['truth'] for r in rows]);out={}
    for model,p in preds.items():
        conf=np.max(p,axis=1);err=np.argmax(p,axis=1)!=y
        options=[]
        for threshold in sorted(set(conf.tolist()+[0.0])):
            keep=conf>=threshold
            if keep.mean()>=.80:options.append((err[keep].mean(),-keep.mean(),threshold))
        risk,negcov,cut=min(options)
        if not real:
            gs=sorted(set(r['world'] for r in rows))
            maxima=[max(p[i,1] for i,r in enumerate(rows) if r['world']==g and r['truth']==0) for g in gs]
            # 24 CAL negative world maxima -> no extrapolation; threshold strict > max.
            fprcut=max(maxima)
        else:fprcut=None
        out[model]=dict(conf_cut=cut,cal_risk=risk,cal_coverage=-negcov,c7_cut=fprcut)
    if not real:
        for key in list(out):
            if key.startswith('COMMON_BIAS|'):out[key]=dict(out[key.replace('COMMON_BIAS|','COMP|',1)])
    return out
def briers(y,p):
    k=p.shape[1];return ((p-np.eye(k)[y])**2).sum(axis=1)/2
def score(rows,preds,thresholds,real=False):
    y=np.array([r['truth'] for r in rows]);out={};groups=sorted(set(r['world'] for r in rows))
    for key,p in preds.items():
        conf=np.max(p,axis=1);err=np.argmax(p,axis=1)!=y
        keep=conf>=thresholds[key]['conf_cut'];loss=briers(y,p)
        d=dict(Brier=float(np.mean(loss)),error=int(err.sum()),n=len(y),retained=int(keep.sum()),coverage=float(keep.mean()),risk=float(err[keep].mean()) if keep.any() else None,groups=len(groups))
        if not real:
            fcut=thresholds[key]['c7_cut']; alert=p[:,1]>fcut
            fails=sum(any(alert[i] for i,r in enumerate(rows) if r['world']==g and r['truth']==0) for g in groups)
            tps=int(np.sum(alert & (y==1)))
            d.update(c7_false_worlds=fails,c7_upper95=upper(fails,len(groups)),c7_true_positives=tps,c7_positive_total=int((y==1).sum()))
            # exact alias test on predictive probabilities.
            dif=[]
            for g in groups:
                i,j=[next(i for i,r in enumerate(rows) if r['world']==g and r['case']==c) for c in ('PHYS','SENSOR')]
                dif.append(float(np.max(abs(p[i]-p[j]))))
            d.update(alias_probability_max=max(dif),alias_decision_differences=sum(x>0 for x in dif))
        else:
            d['per_board']={str(g):{"Brier":float(np.mean([loss[i] for i,r in enumerate(rows) if r['world']==g])),"n":sum(r['world']==g for r in rows),"error":int(sum(err[i] for i,r in enumerate(rows) if r['world']==g))} for g in groups}
        out[key]=d
    pairs={}
    for mode in MODELS:
        for a,b in [('RED|RAW','COMP|RAW'),('RED|RAW29','COMP|RAW29'),('COMP|RAW','COMP|RAW29'),('COMP|RAW','COMMON_BIAS|RAW'),('COMP|RAW29','COMMON_BIAS|RAW29')]:
            ka,kb=a+'|'+mode,b+'|'+mode
            if ka not in preds or kb not in preds:continue
            diff=briers(y,preds[ka])-briers(y,preds[kb])
            gd=np.array([np.mean([diff[i] for i,r in enumerate(rows) if r['world']==g]) for g in groups])
            sample=np.random.default_rng(953900).choice(gd,size=(10000,len(groups)),replace=True).mean(axis=1)
            pairs[ka+' -> '+kb]=dict(gain=float(gd.mean()),improved_groups=int((gd>0).sum()),group_gains=gd,CI99=np.quantile(sample,[.005,.995]).tolist() if not real else None)
    return out,pairs
def real_rows(part,limit=None):
    assert sha(DATA)==DATA_SHA
    z=zipfile.ZipFile(DATA); rows=[];refused=[]
    for board in BOARDS[part]:
        for g,gas in enumerate(GASES):
            for conc in [20,40,60,80,100]:
                for rep in [1,2]:
                    name=f'data1/B{board}_G{gas}_F{conc:03d}_R{rep}.txt'
                    if limit is not None and len(rows)>=limit:return rows,refused
                    # Read only exact predeclared member; never interpolate gaps.
                    raw=z.read(name);a=np.loadtxt(raw.splitlines())
                    if a.ndim!=2 or a.shape[1]!=9 or not np.isfinite(a).all() or np.any(np.diff(a[:,0])<=0):
                        refused.append((name,'bad time or shape'));continue
                    grid=np.arange(0,600,5.)
                    idx=np.searchsorted(a[:,0],grid)
                    if np.any(idx>=len(a)) or np.any(a[idx,0]-grid>.5):
                        refused.append((name,'no timely actual value within .5 seconds'));continue
                    tt=a[idx,0];delay=tt-grid
                    ss={'Y':a[idx,1],'R':a[idx,5],'C':a[idx,3]}
                    fields={p:measure(v,None,None) for p,v in ss.items()}
                    rows.append(dict(world=board,truth=g,gas=gas,concentration_index=conc,rep=rep,record=name,sha256=hashlib.sha256(raw).hexdigest(),
                        axis=tt,max_grid_lag=float(max(delay)),raw_count=len(a),signal=ss,fields=fields))
    return rows,refused
def preheld():
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=3) as pool:
        futures=[pool.submit(sim,'DEV'),pool.submit(sim,'CAL'),pool.submit(real_rows,'DEV'),pool.submit(real_rows,'CAL')]
        dev,cal,(rd,rdref),(rc,rcref)=[f.result() for f in futures]
    dump(HERE/'sim_dev.json',dev);dump(HERE/'sim_cal.json',cal)
    fits=train(dev);p=predict(cal,fits);th=tune(cal,p);dump(HERE/'sim_calibration.json',dict(predictions=p,thresholds=th))
    dump(HERE/'real_dev.json',dict(rows=rd,refused=rdref));dump(HERE/'real_cal.json',dict(rows=rc,refused=rcref))
    assert set(r['truth'] for r in rd)==set(range(4))
    rf=train(rd,real=True);rp=predict(rc,rf,real=True);rt=tune(rc,rp,real=True)
    dump(HERE/'real_calibration.json',dict(predictions=rp,thresholds=rt))
    manifest={p:sha(HERE/p) for p in ('run.py','PROTOCOL_FR.md','sim_dev.json','sim_cal.json','sim_calibration.json','real_dev.json','real_cal.json','real_calibration.json')}
    manifest['monolith']=SHA;manifest['real_source']=DATA_SHA;dump(HERE/'PREHELD_SHA256.json',manifest)
    with zipfile.ZipFile(HERE/'S95_C_PREHELD.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted(set(manifest)-{'monolith','real_source'}|{'PREHELD_SHA256.json'}):z.write(HERE/p,p)
    print('PREHELD READY',sha(HERE/'S95_C_PREHELD.zip'),flush=True)
def finish(replay=False):
    mf=load(HERE/'PREHELD_SHA256.json')
    for p,d in mf.items():
        if p not in ('monolith','real_source'):assert sha(HERE/p)==d,p
    sd,sc=load(HERE/'sim_dev.json'),load(HERE/'sim_cal.json');rdev=load(HERE/'real_dev.json')['rows'];rcal=load(HERE/'real_cal.json')['rows']
    sf=train(sd);rf=train(rdev,real=True)
    st=load(HERE/'sim_calibration.json');rt=load(HERE/'real_calibration.json')
    assert all(np.array_equal(p,np.array(st['predictions'][k])) for k,p in predict(sc,sf).items())
    assert all(np.array_equal(p,np.array(rt['predictions'][k])) for k,p in predict(rcal,rf,real=True).items())
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=2) as pool:
        fs,fr=pool.submit(sim,'HELD'),pool.submit(real_rows,'HELD')
        sh=fs.result();rh,refused=fr.result()
    sp=predict(sh,sf);rp=predict(rh,rf,real=True)
    # No common-bias calibration is performed on held; only same frozen COMP rule applies.
    ss,ps=score(sh,sp,st['thresholds']);rs,pr=score(rh,rp,rt['thresholds'],real=True)
    out=dict(synthetic=ss,synthetic_pairs=ps,real=rs,real_pairs=pr,real_refused=refused,
             counts=dict(sim_dev=len(sd),sim_cal=len(sc),sim_held=len(sh),real_dev=len(rdev),real_cal=len(rcal),real_held=len(rh)), c8={})
    # C8 declared missing and short support must refuse all 29; hidden common-mode remains observationally indistinguishable.
    for case,x in {'gap':np.r_[np.arange(60.),np.nan,np.arange(67.)],'short':np.arange(20.),'constant':np.ones(128)}.items():
        rec=measure(x,1.,'synthetic declared axis')
        out['c8'][case]=dict(status_counts=dict(Counter(v['status'] for v in rec.values())),fields=rec)
    out['gates']={}
    for mode in MODELS:
        for config in ('RAW','RAW29'):
            key=f'RED|{config}|{mode} -> COMP|{config}|{mode}';d=ps[key]
            out['gates'][f'complement_{config}_{mode}']=bool(d['gain']>=.02 and d['CI99'][0]>0)
        d=ps[f'COMP|RAW|{mode} -> COMP|RAW29|{mode}']
        out['gates'][f'29_increment_{mode}']=bool(d['gain']>=.02 and d['CI99'][0]>0)
        d=ss[f'COMP|RAW29|{mode}']
        out['gates'][f'c7_{mode}']=bool(d['c7_upper95']<=.10 and d['c7_true_positives']/d['c7_positive_total']>=.70)
        out['gates'][f'c8_{mode}']=bool(d['coverage']>=.60 and d['risk'] is not None and d['risk']<=.10)
    # raw third-party file and row-level sensor values remain private; publish only summary/IDs and source hash.
    out['real_sources']=[{k:r[k] for k in ('record','sha256','world','gas','concentration_index','rep','raw_count','max_grid_lag')} for r in rh]
    if not replay:
        dump(HERE/'sim_held.json',sh);dump(HERE/'real_held.json',dict(rows=rh,refused=refused))
        dump(HERE/'predictions.json',dict(synthetic=sp,real=rp));dump(HERE/'results.json',out)
    else:
        assert json.loads(json.dumps(out,default=serialize))==load(HERE/'results.json')
        assert json.loads(json.dumps(sh,default=serialize))==load(HERE/'sim_held.json')
        assert json.loads(json.dumps(dict(rows=rh,refused=refused),default=serialize))==load(HERE/'real_held.json')
        assert json.loads(json.dumps(dict(synthetic=sp,real=rp),default=serialize))==load(HERE/'predictions.json')
        print('full HELD regeneration and DEV/CAL refits exact',flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=['preheld','held','replay','smoke']);a=ap.parse_args()
    if a.phase=='preheld':preheld()
    elif a.phase=='held':finish()
    elif a.phase=='replay':finish(True)
    else:
        d=sim('DEV',1);r,ref=real_rows('DEV',1);print(len(d),len(r),ref)
