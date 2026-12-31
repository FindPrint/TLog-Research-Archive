"""S97-A: prefix-only adaptive family selection and signed multiscale responses."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse, hashlib, importlib.util, sys, json, math, concurrent.futures, functools
from pathlib import Path
import numpy as np
from scipy.stats import beta
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
P=Path(__file__).resolve().parent
MON=P.parent.parent/'s95/root/deliver/TLog_V3_4_2_Universel_Candidate.py'
SHA='950df6e54188440b213aac04422df65b5bbff35cf59f1bbec550a01aa42e0b06'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(MON)==SHA
sp=importlib.util.spec_from_file_location('tlog97a',MON)
m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m;sp.loader.exec_module(m)
F=list(m.h8_registry()['fields']);assert len(F)==29
CLS={'C2':'Higuchi Katz Petrosian Sevcik BoxCounting DFA_Dim PermutationEntropy'.split(),
'C3':'CorrelationD2 InformationD1 TwoNN VisibilityGraph FisherInfo'.split(),
'C5':'LevinaBickel PCAIntrinsic95 LocalPCA GraphDimension MFA_Dim LZ76_Witness'.split(),
'C6':'SpectralBeta SpectralR2 SpectralDimension SpectralDimensionBruteInfo SpectralRegime Hurst HurstRS_Raw SampleEn MaxLyapunov MultifractalDeltaAlpha SingularityFmax'.split()}
assert sorted(sum(CLS.values(),[]))==sorted(F)
PART={'DEV':(16,970101),'CAL':(24,970102),'HELD':(64,970103)}
W=(48,96,144); EVENT=144; ENDS=(144,192,240,288)
MODES=('RAW','29','SIGN','C1','C2','C3','C4','C5','C6')
CAND=('C1','C2','C3','C4','C5','C6','29','SIGN')
def dump(n,v): (P/n).write_text(json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False,default=lambda x:x.item() if isinstance(x,np.generic) else x.tolist())+'\n')
def load(n):return json.loads((P/n).read_text())
def corr(a,b):
    return float(np.corrcoef(a,b)[0,1]) if np.std(a)>1e-12 and np.std(b)>1e-12 else 0.
def raw(a):return [float(np.mean(a)),float(np.std(a)),*np.quantile(a,[.1,.5,.9]),float(np.ptp(a)),float(np.mean(np.diff(a)**2)),corr(a[:-1],a[1:]),corr(a[:-4],a[4:])]
def battery(a):
    r=m.s57_qualified_battery(a,backend='f3',order='ordered_time',dt=1.,clock_provenance='synthetic integer clock',resolution=.01)
    assert set(r['fields'])==set(F)
    return {k:{'value':v['value'],'status':v['status']} for k,v in r['fields'].items()}
def world(p,i):
    rng=np.random.default_rng(np.random.SeedSequence([PART[p][1],i])); t=np.arange(ENDS[-1]); n=len(t)
    z=rng.normal(size=n); u=np.zeros(n)
    for k in range(1,n):u[k]=.72*u[k-1]+z[k]
    theta=rng.uniform(.12,.23)*t+rng.uniform(0,6.2)
    latent=u*.35+np.sin(theta)
    # Same support and nuisance gain step for both paired labels; declared control measured before event.
    ctrl=(.15 if i%2==0 else .85)+rng.uniform(-.1,.1)
    noise=rng.normal(size=(2,n))*np.array([[.22],[ctrl]])
    nuisance=rng.uniform(-.25,.25); rate=rng.uniform(.85,1.25)
    delay=int(rng.choice([24,48])); amp=rng.uniform(.7,1.3)
    null=[latent+noise[0],rate*latent+noise[1]]
    for a in null:a[EVENT:]+=nuisance
    changed=[a.copy() for a in null]
    for c,a in enumerate(changed):
        j=EVENT+c*delay; length=n-j
        if p!='HELD':
            add=amp*(np.sin(theta[j:]*2.2) if i%2 else .8*np.sign(np.sin(theta[j:])))
        else:
            add=amp*(np.tanh(2*np.sin(2.7*theta[j:])) if i%2 else (np.sin(theta[j:]*3.1)**2-.5)*2)
        # distinct mechanisms; polarity of second response is allowed to invert
        a[j:]+=(1 if c==0 or i%3 else -1)*add
    quant=lambda a:np.round(a/.01)*.01
    cache={}; out=[]
    for y,seq in enumerate((null,changed)):
        signals=[quant(a) for a in seq]
        row={'world':i,'y':y,'stratum':int(ctrl>=.5),'control':ctrl,'delay':delay,'endpoints':[]}
        for end in ENDS:
            entry=[]
            for w in W:
                pieces=[a[end-w:end] for a in signals]
                bs=[]
                for a in pieces:
                    key=a.tobytes()
                    if key not in cache:cache[key]=battery(a)
                    bs.append(cache[key])
                a,b=pieces
                entry.append({'fields':bs,'raw':[raw(a),raw(b)],'cross':[corr(a,b),corr(a[1:],b[:-1]),corr(b[1:],a[:-1])]})
            row['endpoints'].append(entry)
        out.append(row)
    assert out[0]['endpoints'][0]==out[1]['endpoints'][0]
    return out
def generate(part):
    rows=[]
    if part=='HELD':
        workers=min(2,int(os.environ.get('S97_WORKERS','2')))
        with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as pool:
            for i,result in enumerate(pool.map(functools.partial(world,part),range(PART[part][0]))):
                rows+=result;print(part,i,flush=True)
    else:
        for i in range(PART[part][0]):
            rows+=world(part,i);print(part,i,flush=True)
    return rows
def typed(d,k):
    v=d[k]['value']; st=d[k]['status']
    if k=='SpectralRegime': return [float(v==a) for a in ('powerlaw_fbm','powerlaw_fgn','nonqualified_spectrum')]+[float(v is None)]
    ok=st in ('AVAILABLE_ZERO','AVAILABLE_POINT') and isinstance(v,(float,int))
    return [float(v) if ok else np.nan,float(ok)]
def feature(row,e,mode):
    f=[]
    for cur,pre in zip(row['endpoints'][e],row['endpoints'][0]):
        if mode in ('RAW','C1','C4'):
            for a,b in zip(cur['raw'],pre['raw']):
                ix=range(len(a)) if mode=='RAW' else [0,1,5] if mode=='C1' else [1,7,8]
                for j in ix:f += [a[j],a[j]-b[j]]
            if mode=='RAW':f+=cur['cross']+[a-b for a,b in zip(cur['cross'],pre['cross'])]
        for a,b in zip(cur['fields'],pre['fields']):
            keys=F if mode in ('29','SIGN') else CLS.get(mode,[])
            for k in keys:
                x,z=typed(a,k),typed(b,k);f+=x
                if mode=='SIGN' and k!='SpectralRegime':
                    delta=x[0]-z[0];f += [delta,np.sign(delta),float(np.isfinite(delta))]
    return f
def fit(rows):
    models={}
    for mode in MODES:
        X=[feature(r,e,mode) for r in rows for e in range(1,len(ENDS))]
        y=[r['y'] for r in rows for e in range(1,len(ENDS))]
        for name,clf in [('LR',LogisticRegression(C=.2,max_iter=2000,random_state=9701)),('ET',ExtraTreesClassifier(n_estimators=64,min_samples_leaf=3,max_features='sqrt',n_jobs=1,random_state=9701))]:
            models[mode+'|'+name]=make_pipeline(SimpleImputer(strategy='median',keep_empty_features=True),StandardScaler(),clf).fit(X,y)
    return models
def predict(rows,models):
    out={}
    for k,model in models.items():
        mode=k.split('|')[0]
        out[k]=model.predict_proba([feature(r,e,mode) for r in rows for e in range(1,len(ENDS))])[:,1].reshape(len(rows),-1)
    return out
def calibration(rows,p):
    y=np.array([r['y'] for r in rows]);s=np.array([r['stratum'] for r in rows]);out={}
    for method in ('LR','ET'):
        loss=lambda k,ix:float(np.mean((p[k][ix]-y[ix,None])**2))
        fixed=min(CAND,key=lambda k:(loss(k+'|'+method,np.ones(len(rows),bool)),k))
        adaptive={str(st):min(CAND,key=lambda k:(loss(k+'|'+method,s==st),k)) for st in (0,1)}
        out[method]={'fixed':fixed,'adaptive':adaptive}
    add_routes(rows,p,out)
    for k,v in p.items():out[k]={'null_max':float(v[y==0].max())}
    # Threshold for signed field responses, same estimator vs prefix; CAL group max across all dates.
    fieldlim={}
    for wi in range(len(W)):
     for ch in range(2):
      for k in F:
        if k=='SpectralRegime':continue
        key=f'{wi}|{ch}|{k}'
        ds=[abs(d) for r in rows if r['y']==0 for e in range(1,len(ENDS)) if (d:=difference(r,e,wi,ch,k)) is not None]
        fieldlim[key]=max(ds) if ds else None
    out['fieldlim']=fieldlim
    return out
def add_routes(rows,p,cal):
    for method in ('LR','ET'):
        fixed=cal[method]['fixed'];adaptive=cal[method]['adaptive']
        p['FIXED|'+method]=p[fixed+'|'+method].copy()
        p['ADAPT|'+method]=np.array([p[adaptive[str(r['stratum'])]+'|'+method][i] for i,r in enumerate(rows)])
def difference(r,e,wi,ch,k):
    a=typed(r['endpoints'][e][wi]['fields'][ch],k)[0];b=typed(r['endpoints'][0][wi]['fields'][ch],k)[0]
    return float(a-b) if np.isfinite(a) and np.isfinite(b) else None
def atlas(rows,cal):
    records=[]
    for r in rows:
      for wi,w in enumerate(W):
       for k in F:
        if k=='SpectralRegime':continue
        first=[]
        for ch in range(2):
            ds=[difference(r,e,wi,ch,k) for e in range(1,len(ENDS))]
            lim=cal['fieldlim'][f'{wi}|{ch}|{k}']
            alerts=[(ENDS[e+1],v) for e,v in enumerate(ds) if lim is not None and v is not None and abs(v)>lim]
            first.append({'first':alerts[0][0] if alerts else None,'sign':int(np.sign(alerts[0][1])) if alerts else None,'deltas':ds})
        records.append({'world':r['world'],'y':r['y'],'w':w,'field':k,'roles':first})
    return records
def evaluate(rows,p,cal):
    y=np.array([r['y'] for r in rows]);n=len(rows)//2;results={};gates={};duels={}
    rng=np.random.default_rng(970999);ids=rng.integers(0,n,(10000,n))
    for k,v in p.items():
        alerts=(v>cal[k]['null_max']).any(1);fp=int(alerts[y==0].sum());tp=int(alerts[y==1].sum());upper=float(beta.ppf(.95,fp+1,n-fp)) if fp<n else 1.
        results[k]={'brier':float(np.mean((v-y[:,None])**2)),'fp':fp,'tp':tp,'n':n,'upper95':upper,'power':tp/n}
    for method in ('LR','ET'):
      k='ADAPT|'+method;rr=results[k]
      gates['C7|'+method]=bool(rr['upper95']<=.05 and rr['power']>=.6)
      for base in ('RAW','29','FIXED'):
        delta=((p[base+'|'+method]-y[:,None])**2-(p[k]-y[:,None])**2).reshape(n,2,-1).mean((1,2));ci=np.quantile(delta[ids].mean(1),[.005,.995])
        kk=base+'|'+method;duels[kk]={'gain':float(delta.mean()),'CI99':ci.tolist()}
        gates[kk]=bool(delta.mean()>=.02 and ci[0]>0)
    a=atlas(rows,cal)
    pairs=[x for x in a if all(z['first'] is not None for z in x['roles'])]
    true=[x for x in pairs if x['y']==1]
    summary={'rows':len(a),'both_qualified':len(pairs),'true_both':len(true),'lead0':sum(x['roles'][0]['first']<x['roles'][1]['first'] for x in true),'lead1':sum(x['roles'][0]['first']>x['roles'][1]['first'] for x in true),'ties':sum(x['roles'][0]['first']==x['roles'][1]['first'] for x in true),'opposite_sign':sum(x['roles'][0]['sign']!=x['roles'][1]['sign'] for x in true),'null_groups_any':len(set(x['world'] for x in a if x['y']==0 and any(z['first'] is not None for z in x['roles'])))}
    return {'scores':results,'duels':duels,'gates':gates,'atlas_summary':summary},a
def frozen_check():
    for line in (P/'FREEZE.sha256').read_text().splitlines():
        h,n=line.split('  ');assert sha(P/n)==h,n
def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['preheld','held','replay']);a=p.parse_args()
    if a.stage=='preheld':
        for name in ('DEV','CAL'):dump(name+'.json',generate(name))
        rows=load('CAL.json');cal=calibration(rows,predict(rows,fit(load('DEV.json'))));dump('CALIBRATION.json',cal)
        (P/'FREEZE.sha256').write_text(''.join(sha(P/n)+'  '+n+'\n' for n in ['run.py','PROTOCOL.md','DEV.json','CAL.json','CALIBRATION.json']))
    else:
        frozen_check();rows=generate('HELD');p=predict(rows,fit(load('DEV.json')));cal=load('CALIBRATION.json');add_routes(rows,p,cal)
        result,atlas_rows=evaluate(rows,p,cal);suffix='_REPLAY' if a.stage=='replay' else ''
        for n,v in [('HELD',rows),('PRED',p),('RESULTS',result),('ATLAS',atlas_rows)]:dump(n+suffix+'.json',v)
        frozen_check()
if __name__=='__main__':main()
