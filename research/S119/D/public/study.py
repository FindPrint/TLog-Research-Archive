#!/usr/bin/env python3
"""S119-D independent synthetic sensor-transfer test. Requires unchanged V3.6.0."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
from pathlib import Path
import argparse, collections, gzip, hashlib, importlib.util, itertools, json, sys
import numpy as np
from scipy.signal import hilbert, fftconvolve
from scipy.stats import kurtosis, skew
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.metrics import roc_auc_score, balanced_accuracy_score
HERE=Path(__file__).resolve().parent; P=json.loads((HERE/'protocol.json').read_text())
CORE=Path(os.getenv('TLOG_V360',str(HERE.parent.parent.parent/'s117/E/public/TLog_V3_6_0_Universel_Candidate.py')))
assert hashlib.sha256(CORE.read_bytes()).hexdigest()==P['monolith_sha256']
sp=importlib.util.spec_from_file_location('tlog360_s119d',CORE); core=importlib.util.module_from_spec(sp); sys.modules[sp.name]=core; sp.loader.exec_module(core)
N=P['n']; FS=P['sample_rate']; SEED=P['seed']
FAMS={'C2':['Higuchi','Katz','Petrosian','Sevcik','BoxCounting','DFA_Dim','PermutationEntropy'],'C3':['CorrelationD2','InformationD1','TwoNN','VisibilityGraph','FisherInfo'],'C5':['LevinaBickel','PCAIntrinsic95','LocalPCA','GraphDimension','MFA_Dim','LZ76_Witness'],'C6':['SpectralBeta','SpectralR2','SpectralDimension','SpectralDimensionBruteInfo','SpectralRegime','Hurst','HurstRS_Raw','SampleEn','MaxLyapunov','MultifractalDeltaAlpha','SingularityFmax']}
NAMES=sum(FAMS.values(),[]); assert len(set(NAMES))==29
CHECK=collections.Counter()
def ck(k,b): CHECK[k]+=1; assert b,k
def fn(v): return isinstance(v,(float,int,np.number)) and np.isfinite(v)
def js(v): return float(v) if fn(v) else v if isinstance(v,str) else None
def dump(p,obj,z=False):
    b=(json.dumps(obj,sort_keys=True,allow_nan=False,separators=(',',':'))+'\n').encode()
    p.write_bytes(gzip.compress(b,compresslevel=9,mtime=0) if z else b)
def world(i):
    rng=np.random.default_rng(np.random.SeedSequence([SEED,i]))
    dev=i<P['groups_dev']; branch=i%3; mechanism=(i//3)%2
    hz=rng.uniform(23,31) if dev else rng.uniform(28,37)
    load=rng.uniform(.2,1); t=np.arange(N)/FS; phase=rng.uniform(0,2*np.pi)
    shaft=np.sin(2*np.pi*hz*t+phase)+.21*load*np.cos(2*np.pi*2*hz*t+phase)
    shaft*=rng.uniform(.8,1.2)
    # Off/on changes an assigned impulse force; shape not borrowed from S118.
    order=3.4 if mechanism==0 else 5.6; pulse_freq=hz*order
    timings=np.arange(-.04,N/FS,1/pulse_freq)+rng.uniform(0,1/pulse_freq)
    force=np.zeros(N)
    for j,u in enumerate(timings):
        idx=int(round(u*FS+rng.normal(0,.7 if dev else 1.6)))
        if 0<=idx<N: force[idx]+=rng.uniform(.6,1.4)*(1+.25*np.sin(2*np.pi*hz*u+phase))
    tt=np.arange(100)/FS; carrier=rng.uniform(320,500) if dev else rng.uniform(430,680)
    kernel=np.exp(-tt*(90 if dev else 130))*np.sin(2*np.pi*carrier*tt)
    burst=fftconvolve(force,kernel)[:N]
    amp=rng.uniform(.13,.63); burst*=amp
    gains=({'A':.68,'R':.40,'C':2.0} if branch==0 else {'A':.68,'R':1.8,'C':.30} if branch==1 else {'A':.68,'R':.95,'C':1.8})
    # Independent scalar calibration probe: sensitivity estimate plus measurement error; in branch 2 probe fails to detect overlapping operational nuisance.
    gains={k:v*rng.uniform(.8,1.2) for k,v in gains.items()}
    noise={'A':.17,'R':.17,'C':.17}
    probe={k:float(max(0,gains[k]/noise[k]+rng.normal(0,1.2))) for k in gains}
    pick='C' if probe['C']>probe['R'] else 'R'
    # Stationary independent nuisance pulsations at a similar order, not associated with actuator state.
    for y in (0,1):
        signals={}
        for k in gains:
            rr=np.random.default_rng(np.random.SeedSequence([SEED,i,y,ord(k)]))
            nterm=rr.normal(0,noise[k],N)
            cm=shaft*(1 if k in ('A','R') else .48)+rr.normal(0,.08,N)
            if branch==2 and k=='C':
                # strong nuisance, stronger in HELD, invisible to short probe
                j=np.zeros(N); ix=rr.integers(0,N,size=12 if dev else 20); np.add.at(j,ix,rr.normal(0,1. if dev else 1.8,len(ix)))
                cm+=fftconvolve(j,kernel)[:N]
            signals[k]=cm+y*gains[k]*burst+nterm
        yield {'group':i,'split':'DEV' if dev else 'HELD','context':branch,'mechanism':mechanism,'target':y,'rpm':hz*60,'load':load,'probe':probe,'policy_pick':pick,'signals':signals}
def features(x,hz):
    rms=np.sqrt(np.mean(x*x)); f=np.fft.rfftfreq(len(x),1/FS); ps=abs(np.fft.rfft(x-x.mean()))**2; ps[0]=0; tot=max(ps.sum(),1e-29); en=abs(hilbert(x-x.mean())); es=abs(np.fft.rfft(en-en.mean()))**2; es[0]=0; tol=1.5*FS/len(x)
    band=lambda order: abs(f-hz*order)<=tol
    sound={'RMS':rms,'crest':max(abs(x))/rms,'kurtosis':kurtosis(x,fisher=False),'centroid':np.dot(f,ps)/tot,'HF':ps[f>300].sum()/tot}
    phys=sound|{'shaft':ps[band(1)].sum()/tot,'harmonic':ps[band(2)].sum()/tot,'envelope':es[band(3.4)|band(5.6)].sum()/max(es.sum(),1e-29),'peak_to_peak':np.ptp(x),'skew':skew(x),'lag1':np.corrcoef(x[:-1],x[1:])[0,1]}
    return {k:float(v) for k,v in sound.items()},{k:float(v) for k,v in phys.items()}
def extract(w):
    views={}
    for k,x in w['signals'].items():
        sound,phys=features(x,w['rpm']/60)
        b=core.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=1/FS,clock_provenance='fixed simulation dt')
        ck('29_fields',set(b['fields'])==set(NAMES))
        ck('no_certification',b['physical_qualification']=='NOT_ESTABLISHED')
        views[k]={'sound':sound,'phys':phys,'fields':{f:{'value':js(v['value']),'status':v['status'],'embedding_check':v.get('embedding_dimension_check')} for f,v in b['fields'].items()},'raw_sha256':hashlib.sha256(x.astype('<f8').tobytes()).hexdigest()}
    return {k:v for k,v in w.items() if k!='signals'}|{'views':views}
def vec(row,policy,mode):
    other={'FIX_R':'R','FIX_C':'C','PROBE_MAX':row['policy_pick']}[policy]
    r={'rpm':row['rpm'],'load':row['load']}|{'probe_'+k:v for k,v in row['probe'].items()}
    for tag,src in [('A','A'),('B',other)]:
        b=row['views'][src]
        r.update({tag+'_'+k:v for k,v in b['sound' if mode=='SOUND' else 'phys'].items()})
        if mode in ('PHYS29','SIGNED'): fields=NAMES
        elif mode.startswith('ONE:'): fields=[mode[4:]]
        elif mode.startswith('C'): fields=sum((FAMS[k] for k in mode.split('+')),[])
        else: fields=[]
        for f in fields:
            item=b['fields'][f]; x=item['value']; r[tag+'_'+f+'_status='+item['status']]=1.
            if isinstance(x,str): r[tag+'_'+f+'='+x]=1.
            elif fn(x): r[tag+'_'+f]=x
        r[tag+'_selected_probe']=row['probe'][src]
    if mode=='SIGNED':
        for f in NAMES:
            a,b=[row['views'][k]['fields'][f]['value'] for k in ('A',other)]
            if fn(a) and fn(b): r['delta_'+f]=b-a; r['sign_'+f]=float(np.sign(b-a))
            else: r['delta_missing_'+f]=1.
    return r
def predict(tr,te,policy,mode,fit):
    d=DictVectorizer(sparse=False); X=d.fit_transform([vec(r,policy,mode) for r in tr]); Y=d.transform([vec(r,policy,mode) for r in te])
    m=np.median(X,axis=0); sd=X.std(axis=0); use=sd>32*np.spacing(np.maximum(np.max(abs(X),axis=0),1.))
    X=np.clip((X[:,use]-m[use])/sd[use],-20,20); Y=np.clip((Y[:,use]-m[use])/sd[use],-20,20)
    clf=LogisticRegression(C=1,max_iter=3000) if fit=='LR' else ExtraTreesClassifier(n_estimators=120,min_samples_leaf=3,random_state=SEED,n_jobs=1)
    clf.fit(X,[r['target'] for r in tr]); return clf.predict_proba(Y)[:,1],int(use.sum())
def score(y,p):
    return {'brier':float(np.mean((y-p)**2)),'auc':float(roc_auc_score(y,p)),'bal_acc':float(balanced_accuracy_score(y,p>=.5))}
def gain(p,q,y,g):
    a=(y-p)**2-(y-q)**2; per=np.array([a[g==i].mean() for i in np.unique(g)])
    rng=np.random.default_rng(SEED+2); b=per[rng.integers(len(per),size=(P['bootstrap'],len(per)))].mean(axis=1); lo,hi=np.quantile(b,[.005,.995])
    return {'gain':float(per.mean()),'ci99':[float(lo),float(hi)],'pass':bool(lo>0)}
def analysis(rows):
    tr=[r for r in rows if r['split']=='DEV']; te=[r for r in rows if r['split']=='HELD']; g=np.array([r['group'] for r in te]); y=np.array([r['target'] for r in te]); contexts=np.array([r['context'] for r in te])
    ck('group_disjoint',not set(g)&set(r['group'] for r in tr))
    policies=('FIX_R','FIX_C','PROBE_MAX'); primary=('SOUND','PHYS','PHYS29','SIGNED')
    secondary=list(FAMS)+['+'.join(k) for k in itertools.combinations(FAMS,2)]+['ONE:'+k for k in NAMES]
    scores={}; pred={}; pp=[]
    for policy in policies:
        modes=list(primary)+(secondary if policy=='PROBE_MAX' else [])
        for mode in modes:
            for fit in ('LR','ET'):
                key='/'.join((policy,mode,fit)); p,k=predict(tr,te,policy,mode,fit); pred[key]=p
                scores[key]=score(y,p)|{'n_features':k,'contexts':{str(c):score(y[contexts==c],p[contexts==c]) for c in range(3)}}
                pp.extend({'group':int(i),'target':int(yy),'model':key,'prob':float(pr)} for i,yy,pr in zip(g,y,p))
    pairs=[(fixed+'/'+mode,'PROBE_MAX/'+mode) for fixed in ('FIX_R','FIX_C') for mode in ('PHYS','PHYS29')]+[(p+'/PHYS',p+'/PHYS29') for p in policies]+[(p+'/PHYS29',p+'/SIGNED') for p in policies]
    gate={}
    for a,b in pairs:
        d={fit:gain(pred[a+'/'+fit],pred[b+'/'+fit],y,g) for fit in ('LR','ET')}; gate[a+' -> '+b]=d|{'joint':all(v['pass'] for v in d.values())}
    individual={}
    for mode in secondary:
        d={fit:gain(pred['PROBE_MAX/PHYS/'+fit],pred['PROBE_MAX/'+mode+'/'+fit],y,g) for fit in ('LR','ET')}; individual[mode]=d|{'joint':all(v['pass'] for v in d.values())}
    picks={str(c):dict(collections.Counter(r['policy_pick'] for r in te if r['context']==c and r['target']==0)) for c in range(3)}
    return {'scores':scores,'primary':gate,'secondary':individual,'probe_picks_held_by_group':picks},pp
def main():
    a=argparse.ArgumentParser(); a.add_argument('--out',type=Path,default=HERE); a.add_argument('--smoke',action='store_true'); a=a.parse_args(); a.out.mkdir(parents=True,exist_ok=True)
    if a.smoke: print('SMOKE',extract(next(world(0)))['probe'],CHECK); return
    rows=[]
    for i in range(P['groups_dev']+P['groups_held']):
        rows.extend(extract(w) for w in world(i))
        if i%12==11: print(i+1,'groups',flush=True)
    result,preds=analysis(rows)
    ck('rows',len(rows)==144)
    dump(a.out/'cells.json.gz',rows,True); dump(a.out/'predictions.json.gz',preds,True); dump(a.out/'results.json',result|{'checks':dict(CHECK),'batteries':len(rows)*3,'fields':len(rows)*3*29})
    print('DONE',CHECK,flush=True)
if __name__=='__main__':main()
