"""S96-A exact-paired orientation; never use sample order for a transverse input."""
import os
for k in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
import argparse,hashlib,importlib.util,sys,json,pathlib,math,concurrent.futures
import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.metrics import brier_score_loss
H=pathlib.Path(__file__).resolve().parent
MON=H.parent.parent/'s95/root/deliver/TLog_V3_4_2_Universel_Candidate.py'
SHA='950df6e54188440b213aac04422df65b5bbff35cf59f1bbec550a01aa42e0b06'
assert hashlib.sha256(MON.read_bytes()).hexdigest()==SHA
sp=importlib.util.spec_from_file_location("tlog96a",MON)
m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m;sp.loader.exec_module(m)
FIELDS=list(m.h8_registry()['fields']);assert len(FIELDS)==29
FAMS={'C2':FIELDS[:0]+['Higuchi','Katz','Petrosian','Sevcik','BoxCounting','DFA_Dim','PermutationEntropy'],
'C3':['CorrelationD2','InformationD1','TwoNN','VisibilityGraph','FisherInfo'],
'C5':['LevinaBickel','PCAIntrinsic95','LocalPCA','GraphDimension','MFA_Dim','LZ76_Witness'],
'C6':['SpectralBeta','SpectralR2','SpectralDimension','SpectralDimensionBruteInfo','SpectralRegime','Hurst','HurstRS_Raw','SampleEn','MaxLyapunov','MultifractalDeltaAlpha','SingularityFmax']}
assert sorted(sum(FAMS.values(),[]))==sorted(FIELDS)
PART={'dev':(16,9610401),'cal':(16,9610402),'held':(32,9610403)}
VIEWS=('R','C','HIDDEN')
CONFIG=('TRANSVERSE','ORDERED','ORDERED29','SIGNED29','PERM29','C2','C3','C5','C6')
WINS=(48,96,144)
def write(p,o): p.write_text(json.dumps(o,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def corr(a,b):
    if np.std(a)<1e-12 or np.std(b)<1e-12:return 0.
    return float(np.corrcoef(a,b)[0,1])
def canon(X):return X[np.lexsort(tuple(X[:,k] for k in reversed(range(X.shape[1]))))]
def trans(X):
    X=canon(X);a,b=X.T
    return [*np.quantile(a,[.1,.5,.9]),*np.quantile(b,[.1,.5,.9]),float(a.std()),float(b.std()),corr(a,b),corr(a*a,b),corr(a,b*b),corr(a*a,b*b)]
def simple(X):
    out=[]
    for w in WINS:
        x,y=X[-w:].T
        out+=trans(X[-w:])
        for a in (x,y):
            delta=np.diff(a)
            out += [float(np.mean(delta)),float(np.mean(delta**3)),float(np.mean(np.abs(delta))),corr(a[:-1],a[1:]),corr(a[:-3],a[3:])]
        for lag in (1,3,6,12):
            out += [corr(x[:-lag],y[lag:]),corr(y[:-lag],x[lag:])]
    return out
def bat(x):
    r=m.f3_compute_29_typed(x,m_embed=6)
    assert set(r['fields'])==set(FIELDS)
    return {k:{'value':r['fields'][k]['value'],'status':r['fields'][k]['status']} for k in FIELDS}
def typed(f,fields):
    out=[]
    for k in fields:
        v=f[k]['value']
        if k=='SpectralRegime':
            out += [float(v=='powerlaw_fbm'),float(v=='powerlaw_fgn'),float(v=='nonqualified_spectrum'),float(v is None)]
        else:
            out += [np.nan if v is None else float(v),float(v is None)]
    return out
def feat(b,fields,sign=False):
    out=[]
    for channel in range(2):
        for f in b[channel]:out+=typed(f,fields)
        if sign:
            for f,g in zip(b[channel],b[channel][1:]):
                for k in fields:
                    a,c=f[k]['value'],g[k]['value']
                    if isinstance(a,(int,float)) and isinstance(c,(int,float)):
                        out += [float(np.sign(c-a)),float(c-a),1.]
                    else:out += [np.nan,np.nan,0.]
    return out
def world(arg):
    part,i=arg
    rng=np.random.default_rng(np.random.SeedSequence([PART[part][1],i]))
    n=144; family=('HARMONIC','SAW') [i%2] if part!='held' else ('BURST','ASIN')[i%2]
    theta=np.arange(n)*rng.uniform(.13,.32)+rng.uniform(0,2*np.pi)
    p=np.sin(theta)
    if family=='HARMONIC':x=p+.45*np.sin(2*theta+.4)
    elif family=='SAW':x=(theta%(2*np.pi))/np.pi-1+.15*p
    elif family=='BURST':x=np.exp(1.4*p)+.32*np.cos(3*theta)
    else:x=np.arcsin(.9*p)+.35*np.cos(2*theta+.4)
    x=(x-x.mean())/x.std()
    noise=rng.normal(size=(3,n))*rng.uniform(.08,.22)
    X=x+noise[0]
    R=rng.uniform(.7,1.4)*x+rng.uniform(-1,1)+noise[1]
    # Separate directional transport measurement. Unknown offset, current modulated by position.
    # Positive and negative directions share x, R exactly as a multiset. 
    g=(x*x-1)*rng.uniform(.45,.9)+.3*x
    bias=rng.uniform(-1,1)
    Cplus=bias+g+noise[2];Cminus=bias-g+noise[2]
    perm=rng.permutation(n)
    rows=[];cache={}
    for label in (0,1):
        idx=np.arange(n) if label else np.arange(n)[::-1]
        for view in VIEWS:
            # Hidden sign bias flips negative current sensor, thereby creating exact unordered alias.
            c=R if view=='R' else Cplus if (label or view=='HIDDEN') else Cminus
            M=np.column_stack([X[idx],c[idx]])
            # identical permutation of underlying tuple positions, no hidden chronology.
            P=np.column_stack([X[perm],c[perm]])
            features={'TRANSVERSE':trans(M),'ORDERED':simple(M)}
            assert trans(M)==trans(P)
            def batteries(A):
                out=[]
                for q in range(2):
                    bs=[]
                    for w in WINS:
                        v=np.ascontiguousarray(A[-w:,q]);ky=v.tobytes()
                        if ky not in cache:cache[ky]=bat(v)
                        bs.append(cache[ky])
                    out.append(bs)
                return out
            b=batteries(M);bp=batteries(P)
            features['ORDERED29']=features['ORDERED']+feat(b,FIELDS)
            features['SIGNED29']=features['ORDERED29']+feat(b,FIELDS,True)
            features['PERM29']=trans(P)+feat(bp,FIELDS)
            for fam,fs in FAMS.items():features[fam]=features['ORDERED']+feat(b,fs,True)
            def clean(z):return [float(v) if np.isfinite(v) else None for v in z]
            rows.append({'world':i,'family':family,'label':label,'view':view,'features':{k:clean(v) for k,v in features.items()},'batteries':b,'permuted_batteries':bp,'samples':M.tolist(),'permuted_samples':P.tolist()})
    for v in ('R','HIDDEN'):
        a,b=[r for r in rows if r['view']==v]
        assert a['features']['TRANSVERSE']==b['features']['TRANSVERSE'] and a['features']['PERM29']==b['features']['PERM29']
    return rows
def generate(part,workers):
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as pool:
        rows=[]
        for r in pool.map(world,[(part,i) for i in range(PART[part][0])]):
            rows+=r
            if len(rows)%24==0:print(part,len(rows)//6,flush=True)
        return rows
def xy(rows,v,c):
    z=[r for r in rows if r['view']==v]
    return np.asarray([[np.nan if item is None else item for item in r['features'][c]] for r in z]),np.array([r['label'] for r in z])
def eval_all(parts):
    probs={};scores={}
    for v in VIEWS:
        for c in CONFIG:
            x,y=xy(parts['dev'],v,c)
            for model in ('LR','ET'):
                mod=make_pipeline(SimpleImputer(strategy='median',keep_empty_features=True),StandardScaler(),LogisticRegression(C=.3,max_iter=2000) if model=='LR' else ExtraTreesClassifier(n_estimators=128,min_samples_leaf=3,max_features='sqrt',random_state=961100,n_jobs=1))
                mod.fit(x,y)
                for split in ('cal','held'):
                    if split not in parts:continue
                    xt,yt=xy(parts[split],v,c)
                    p=mod.predict_proba(xt)[:,1]
                    key='|'.join([split,v,c,model])
                    probs[key]=p.tolist();scores[key]=float(brier_score_loss(yt,p))
    gates={};contrasts={}
    if 'held' in parts:
        for model in ('LR','ET'):
            def dual(a,b):
                p0=np.array(probs['held|'+a+'|'+model]);p1=np.array(probs['held|'+b+'|'+model]);y=xy(parts['held'],'R','TRANSVERSE')[1]
                d=((p0-y)**2-(p1-y)**2).reshape(-1,2).mean(1)
                rng=np.random.default_rng(961333)
                ci=np.quantile(d[rng.integers(len(d),size=(10000,len(d)))].mean(1),[.005,.995])
                return {'gain':float(d.mean()),'ci99':ci.tolist(),'pass':bool(d.mean()>=.02 and ci[0]>0)}
            for name,a,b in [('trans_complement','R|TRANSVERSE','C|TRANSVERSE'),('ordered_redundant','R|TRANSVERSE','R|ORDERED'),('29_ordered','C|ORDERED','C|ORDERED29'),('signed29','C|ORDERED29','C|SIGNED29')]:
                k=model+'|'+name;contrasts[k]=dual(a,b);gates[k]=contrasts[k]['pass']
            for v in ('R','HIDDEN'):
                for c in ('TRANSVERSE','PERM29'):
                    p=np.array(probs[f'held|{v}|{c}|{model}']).reshape(-1,2);assert np.array_equal(p[:,0],p[:,1])
    return dict(scores=scores,probabilities=probs,contrasts=contrasts,gates=gates)
def main():
    p=argparse.ArgumentParser();p.add_argument('phase',choices=('devcal','held','replay'));p.add_argument('--workers',type=int,default=2);a=p.parse_args()
    if a.phase=='devcal':
        parts={k:generate(k,a.workers) for k in ('dev','cal')}
        write(H/'devcal.json',parts);write(H/'cal_score.json',eval_all(parts))
    elif a.phase=='held':
        parts=json.loads((H/'devcal.json').read_text());parts['held']=generate('held',a.workers);write(H/'held.json',parts['held']);write(H/'results.json',eval_all(parts))
    else:
        parts={k:generate(k,a.workers) for k in PART}
        for k,actual in [('devcal.json',{k:parts[k] for k in ('dev','cal')}),('held.json',parts['held']),('results.json',eval_all(parts))]:
            target=H/('replay_'+k);write(target,actual);assert target.read_bytes()==(H/k).read_bytes(),k
        write(H/'replay_report.json',{'exact':True,'files':['devcal.json','held.json','results.json']})
if __name__=='__main__':main()
