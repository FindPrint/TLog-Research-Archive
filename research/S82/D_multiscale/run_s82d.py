"""S82-D synthetic multiscale falsification, see protocol. No physical claims."""
from __future__ import annotations
import argparse, hashlib, importlib.util, io, json, math, pickle, sys, gzip
from pathlib import Path
import numpy as np
from scipy.optimize import lsq_linear
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

BASE=Path(__file__).resolve().parent
MONO_NAME='TLog_V3_2_7_Universel_Candidate.py'
MONO_HASH='c4e57f77765be01bc916511a8594363372b2fee77524cb815d8f1f5c23a5bdd7'
B=np.array([1.,1.35,1.9,2.7,3.9,5.8]); E=np.log(B); DE=np.diff(E)
T=np.arange(-255.5,256.5,.5); NPAST=512
WINS=[64,128,256]; NS=[32,64,128]; HONS=WINS
CFAMS=['stable','step','oscillation','stairs']
TFAMS=['new_interaction','two_couplings','hidden_bias','rapid_alias']
NOM=np.array([.72,3.4,.45])
ALT=np.array([.9,4.8,.28])
SEED=82028029
SPEC=None

def dumps(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+"\n"
def save_json(path,obj):
    Path(path).write_text(dumps(obj),encoding='utf-8')
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def load_core(path=None):
    global SPEC
    candidates=[Path(path)] if path else [BASE/MONO_NAME,BASE.parent/'shared'/MONO_NAME]
    source=next((p for p in candidates if p.is_file()),None)
    if source is None or sha(source)!=MONO_HASH: raise RuntimeError('Monolith exact hash not found')
    spec=importlib.util.spec_from_file_location('s82d_frozen_core',source)
    module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module
    spec.loader.exec_module(module); SPEC=module
    return module

def flow_solution(d,u0,params):
    c,r,a=params
    k=c*(r-np.asarray(d))[:,None]; ell=E[None,:]
    x=k*ell
    # Stable expm1 with limiting expression at k=0.
    term=np.zeros_like(x)
    np.divide(-np.expm1(-x),k,out=term,where=np.abs(k)>1e-12)
    term=np.where(np.abs(k)>1e-12,term,ell)
    return 1./(np.exp(-x)/u0[:,None]+a*term)

def dynamic_truth(rng,kind):
    if kind=='stable':
        return np.full(len(T),int(rng.integers(2,7)),dtype=int)
    if kind=='step':
        before=int(rng.integers(2,7)); after=int(rng.choice([d for d in range(2,7) if d!=before]))
        point=rng.uniform(-160,160); return np.where(T<point,before,after)
    if kind=='oscillation':
        period=rng.uniform(100.,360.); phase=rng.uniform(-np.pi,np.pi)
        return np.clip(np.rint(4+2*np.sin(2*np.pi*T/period+phase)),2,6).astype(int)
    if kind=='stairs':
        slope=rng.choice([-1.,1.])*rng.uniform(.012,.033)
        location=rng.uniform(-100.,100.); center=rng.uniform(3.5,4.5)
        return np.clip(np.rint(center+slope*(T-location)),2,6).astype(int)
    raise ValueError(kind)

def generate(split,index,kind,level=None,base=None):
    # Independent substreams for geometry, flow, dynamics and noises.
    sr=np.random.SeedSequence([SEED,split,index]); s=sr.spawn(5)
    rng,rg,ru,rnoise,rmix=[np.random.default_rng(q) for q in s]
    if level is not None: D=np.full(len(T),level,dtype=int)
    elif kind=='rapid_alias': D=np.where((np.arange(len(T))+int(rng.integers(0,2)))%2==0,2,6)
    else: D=dynamic_truth(rng,base or kind)
    # Every group has same ambient coordinate count. No labels appended to observables.
    Q=np.linalg.qr(rg.normal(size=(8,8)))[0]
    latent=rg.uniform(-1.,1.,size=(len(T),8)); latent *= np.arange(8)[None,:] < D[:,None]
    x=latent@Q
    x+=.22*(latent[:,0:1]**2-1./3.)*Q[-1][None,:]
    x+=rg.normal(0,.006,x.shape)
    u0=ru.uniform(.055,.32,size=len(T))
    if kind=='new_interaction': u=flow_solution(D,u0,ALT)
    elif kind=='hidden_bias': u=flow_solution(D+1.25,u0,NOM)
    elif kind=='two_couplings':
        u_a=flow_solution(D,u0,NOM)
        # Opposing effective scale rate hidden in the scalar observable.
        u_b=flow_solution(8.5-D,u0,np.array([1.25,4.2,.15]))
        w=rmix.uniform(.38,.62)
        u=w*u_a+(1-w)*u_b
    else: u=flow_solution(D,u0,NOM)
    u*=np.exp(rnoise.normal(0,.018,size=u.shape))
    # Current observations and future truth distinct objects.
    xp,up=x[:NPAST].copy(),u[:NPAST].copy()
    dh=hashlib.sha256(xp.tobytes()+up.tobytes()).hexdigest()
    return {'id':f'{split:02d}-{index:04d}','kind':kind,'base':base or kind,'x':xp,'u':up,
            'past_D':D[:NPAST].copy(),'future_D':D[NPAST:].copy(),'t':T[:NPAST].copy(),
            'b':B.copy(),'input_sha256':dh}

def groups(split,n_each,families):
    return [generate(split,i*f+n,k,base=(CFAMS[n%4] if k in TFAMS and k!='rapid_alias' else None))
            for i,k in enumerate(families) for f in [n_each] for n in range(f)]

def indices(W,n,shift=False):
    start=NPAST-int(2*W); stop=NPAST-1
    idx=np.rint(np.linspace(start,stop,n)).astype(int)
    if shift:
        # Move non-endpoint samples by +dt where next sample leaves a free slot.
        alt=idx.copy(); ok=idx[2:]-idx[1:-1]>1; alt[1:-1]+=ok.astype(int); idx=alt
    assert len(np.unique(idx))==n and idx[0]==start and idx[-1]==stop
    return idx

def contract(g,idx):
    t=np.asarray(g['t'])[idx]; u=np.asarray(g['u'])[idx]; x=np.asarray(g['x'])[idx]; b=np.asarray(g['b'])
    if not np.isfinite(t).all() or np.any(np.diff(t)<=0): return 'NON_ESTIMABLE_TIME'
    if b.shape!=B.shape or not np.isfinite(b).all() or np.any(b<=0) or np.any(np.diff(b)<=0): return 'NON_ESTIMABLE_SCALE'
    if len(idx)<20 or not np.isfinite(x).all() or not np.isfinite(u).all() or np.any(u<=0): return 'NON_ESTIMABLE_GAP_OR_MEASURE'
    return 'AVAILABLE_CONTRACT_ONLY'

def slope_v(u):
    return -np.diff(np.log(u),axis=1)/DE[None,:], .5*(u[:,1:]+u[:,:-1])
def scalar_d(s,v,p):
    c,r,a=p
    return r+(s-a*v)/c
def group_flow(g,p,idx):
    s,v=slope_v(g['u'][idx]); dd=scalar_d(s,v,p)
    return float(np.mean(np.average(dd,axis=1,weights=DE)))
def fit_flow(glist,ref=None):
    dims=[float(g['past_D'][0]) for g in glist]
    if len(set(dims))<3:
        raise ValueError('NON_IDENTIFIABLE_REF: fewer than three D levels')
    X=[];Y=[]
    for g,d in zip(glist,dims):
        s,v=slope_v(g['u'][indices(128,64)])
        if ref is None: x=np.c_[np.full(s.size,d),np.ones(s.size),v.ravel()]
        else: x=np.c_[np.full(s.size,d-ref),v.ravel()]
        X.append(x);Y.append(s.ravel())
    X=np.concatenate(X);Y=np.concatenate(Y)
    if np.linalg.matrix_rank(X)!=X.shape[1]: raise ValueError('NON_IDENTIFIABLE_RANK')
    bounds=([.05,-50,0],[5,50,5]) if ref is None else ([.05,0],[5,5])
    res=lsq_linear(X,Y,bounds=bounds)
    if not res.success: raise ValueError('fit failed')
    if ref is None:
        c,alpha,a=res.x; r=-alpha/c
        if np.any(res.active_mask) or not (0<=r<=10): raise ValueError('NON_IDENTIFIABLE_OR_BOUNDARY')
    else:
        c,a=res.x; r=ref
    return [float(c),float(r),float(a)],float(np.linalg.cond(X))
def flow_fit_all(et):
    p,cond=fit_flow(et)
    params={'free':p}
    error={}
    idx=indices(128,64)
    for r in [2,3,4,5,8]:
        params[f'fixed{r}']=fit_flow(et,r)[0]
        error[f'fixed{r}']=float(np.mean([abs(group_flow(g,params[f'fixed{r}'],idx)-g['past_D'][0]) for g in et]))
    best=min(error,key=lambda k:(error[k],k))
    rng=np.random.default_rng(SEED+10)
    # Stratified cluster bootstrap, group unit; each dimension retains anchors.
    # Solve unconstrained least squares per replicate; skip boundary violations explicitly.
    XX=[]; YY=[]
    for g in et:
        s,v=slope_v(g['u'][idx]); d=float(g['past_D'][0]); x=np.c_[np.full(s.size,d),np.ones(s.size),v.ravel()]
        XX.append(x.T@x); YY.append(x.T@s.ravel())
    XX=np.asarray(XX);YY=np.asarray(YY)
    bootstrap=[]
    for _ in range(1000):
        ix=np.concatenate([rng.integers(i*12,(i+1)*12,12) for i in range(5)])
        c,alpha,a=np.linalg.solve(XX[ix].sum(axis=0),YY[ix].sum(axis=0))
        r=-alpha/c
        if .05<c<5 and 0<a<5 and 0<r<10: bootstrap.append([c,r,a])
    boot=np.asarray(bootstrap)
    return {'params':params,'condition':cond,'best_fixed':best,'calibration_fixed_mae':error,'bootstrap_valid':len(boot),'bootstrap_ci95':np.quantile(boot,[.025,.975],axis=0).tolist() if len(boot)>0 else None}

def geo(x):
    return [SPEC.two_nn_points(x), SPEC.levina_bickel_cloud(x)]
def fit_geo(et):
    fits={}
    for n in NS:
        x=np.array([[float(v) if v is not None else np.nan for v in geo(g['x'][indices(128,n)])] for g in et])
        y=np.array([g['past_D'][0] for g in et])
        fits[str(n)]=[]
        for j in range(2):
            ok=np.isfinite(x[:,j])
            if ok.sum()<20 or np.ptp(x[ok,j])==0: fits[str(n)].append(None)
            else:
                co=np.linalg.lstsq(np.c_[np.ones(ok.sum()),x[ok,j]],y[ok],rcond=None)[0]
                fits[str(n)].append(co.tolist())
    return fits

def safe(a):
    return [None if not np.isfinite(x) else float(x) for x in a]
def feature(g,W,n,shift,fit):
    idx=indices(W,n,shift); stat=contract(g,idx)
    if stat!='AVAILABLE_CONTRACT_ONLY':
        return {'status':stat,'n':n,'W':W,'shift':shift}
    u=g['u'][idx]; x=g['x'][idx]; t=g['t'][idx]
    s,v=slope_v(u)
    # p is exact model fitted before CAL/HELD; arrays remain separate.
    p=fit['flow']['params']['free']; dd=scalar_d(s,v,p); dt=np.average(dd,axis=1,weights=DE)
    raw=np.average(s,axis=1,weights=DE); ut=np.average(v,axis=1,weights=DE)
    spread=np.ptp(dd,axis=1)
    dsets={k:float(np.average(np.mean(scalar_d(s,v,par),axis=0),weights=DE))
           for k,par in fit['flow']['params'].items()}
    gg=geo(x); gg=[np.nan if a is None else float(a) for a in gg]
    gf=fit['geometry'][str(n)]
    gc=[np.nan if f is None or not np.isfinite(z) else float(f[0]+f[1]*z) for f,z in zip(gf,gg)]
    eig=np.linalg.eigvalsh(np.cov(x,rowvar=False)); pca=(eig.sum()**2/np.dot(eig,eig))
    norm=np.linalg.norm(x-x.mean(axis=0),axis=1)
    midpoint=len(raw)//2
    base=[raw.mean(),raw[midpoint:].mean()-raw[:midpoint].mean(),ut.mean(),4+raw.mean(),
          pca,np.var(np.log(u)),norm.mean(),np.ptp(norm)]
    enh=base+[dt.mean(),dt[midpoint:].mean()-dt[:midpoint].mean(),spread.mean(),
         np.quantile(spread,.9),*gg,*gc,dt.mean()-gc[0],dt.mean()-gc[1]]
    current_D=g['past_D'][idx]
    return {'status':stat,'W':W,'n':n,'shift':shift,'duration':float(t[-1]-t[0]),
            'times_sha256':hashlib.sha256(t.tobytes()).hexdigest(),'sample_truth_D':float(current_D.mean()),
            'full_truth_D':float(g['past_D'][-2*W:].mean()),'pure_dimension': bool(np.ptp(current_D)==0),
            'simple':safe(base),'enhanced':safe(enh),'raw_reference4':float(4+raw.mean()),
            'flow':dsets,'geo_raw':safe(gg),'geo_cal':safe(gc),'C7':float(spread.mean()),
            'sign_ref4':int(np.sign(dt.mean()-4))}
def configs():
    return [(w,n,sh) for w in WINS for n,sh in [(32,False),(64,False),(128,False),(64,True)]]
def target(g,H):
    return float(g['future_D'][:2*H].mean())
def primary_features(g,w,fit):
    return feature(g,w,64,False,fit)
def matrix(records,key):
    return np.array([[np.nan if z is None else z for z in r[key]] for r in records])
def train_transform(x):
    med=np.array([np.nanmedian(x[:,i]) if np.isfinite(x[:,i]).any() else 0 for i in range(x.shape[1])])
    return med,np.concatenate([np.where(np.isfinite(x),x,med[None,:]),(~np.isfinite(x)).astype(float)],axis=1)
def transform(x,med):
    return np.concatenate([np.where(np.isfinite(x),x,med[None,:]),(~np.isfinite(x)).astype(float)],axis=1)
def make_model(method):
    if method=='Ridge': return make_pipeline(StandardScaler(),Ridge(alpha=1.0))
    return ExtraTreesRegressor(n_estimators=64,min_samples_leaf=4,random_state=SEED+11,n_jobs=1)
def dev(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    et=[generate(1,(d-2)*12+i,'stable',level=d) for d in range(2,7) for i in range(12)]
    fit={'flow':flow_fit_all(et),'geometry':fit_geo(et)}
    dv=groups(2,32,CFAMS)
    cal=groups(3,40,CFAMS)
    dfs={w:[primary_features(g,w,fit) for g in dv] for w in WINS}
    ms={};records=[]
    for w in WINS:
        for h in HONS:
            yy=np.array([target(g,h) for g in dv])
            for rep in ['simple','enhanced']:
                med,X=train_transform(matrix(dfs[w],rep))
                for method in ['Ridge','ExtraTrees']:
                    model=make_model(method);model.fit(X,yy);key=f'{w}_{h}_{method}_{rep}'
                    ms[key]=(med,model)
                    records.append({'key':key,'dev_fit_mae':float(np.mean(np.abs(yy-model.predict(X))))})
    cal_max=np.array([max(feature(g,w,n,sh,fit)['C7'] for w,n,sh in configs()) for g in cal])
    threshold=float(np.quantile(cal_max,.95,method='higher'))
    fit['c7_threshold']=threshold
    fit['cal_max']=cal_max.tolist()
    fit['counts']={'etalon':len(et),'dev':len(dv),'cal':len(cal)}
    fit['dev_fit_records']=records
    fit['groups']={k:[{'id':g['id'],'kind':g['kind'],'sha256':g['input_sha256']} for g in gg] for k,gg in [('etalon',et),('dev',dv),('cal',cal)]}
    save_json(out/'fit.json',fit)
    (out/'models.pkl').write_bytes(pickle.dumps(ms,protocol=5))
    print('DEV seal available:',sha(out/'fit.json'),sha(out/'models.pkl'),flush=True)
    print('free parameters',fit['flow']['params']['free'],'best fixed',fit['flow']['best_fixed'],'C7 threshold',threshold,flush=True)

def quant_ci(d,seed=99):
    d=np.asarray(d,dtype=float);rng=np.random.default_rng(SEED+seed)
    z=d[rng.integers(0,len(d),size=(3000,len(d)))].mean(axis=1)
    ci=np.quantile(z,[.025,.975]);return [float(v) for v in ci]
def signp(d,seed):
    d=np.asarray(d);rng=np.random.default_rng(SEED+seed)
    obs=d.mean(); signs=rng.choice([-1.,1.],size=(9999,len(d)))
    return float((1+(signs@d>=obs-1e-15).sum())/10000)
def holm(p):
    p=np.array(p);order=np.argsort(p,kind='stable');o=np.empty_like(p)
    o[order]=np.minimum(1.,np.maximum.accumulate(p[order]*(len(p)-np.arange(len(p)))))
    return o
def wilson(k,n):
    z=1.95996398454; p=k/n; q=1+z*z/n
    m=(p+z*z/(2*n))/q; r=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/q
    return [max(0.,m-r),min(1.,m+r)]
def prepare_stress(g,kind):
    a=dict(g)
    if kind=='gap':
        a['u']=g['u'].copy();a['u'][-1,0]=np.nan
    elif kind=='duplicate':
        a['t']=g['t'].copy();a['t'][-1]=a['t'][-2];a['t'][-2]=a['t'][-3];a['t'][-3]=a['t'][-4];a['t'][-4]=a['t'][-5];a['t'][-5]=a['t'][-6]
        # Ensure a duplicate at a sampled index, not just a hidden unobserved grid.
        idx=indices(64,64);a['t'][idx[-1]]=a['t'][idx[-2]]
    elif kind=='scale': a['b']=g['b'].copy();a['b'][3]=a['b'][2]
    return a
def write_gz(path,obj):
    data=dumps(obj).encode();Path(path).write_bytes(gzip.compress(data,mtime=0))
def held(out,fitdir,permit):
    if permit!='REMOTE_PREHELD_EXACT_READBACK_GO': raise ValueError('reserve not authorized')
    fitdir=Path(fitdir); out=Path(out);out.mkdir(parents=True,exist_ok=False)
    fit=json.loads((fitdir/'fit.json').read_text())
    models=pickle.loads((fitdir/'models.pkl').read_bytes())
    hh=groups(4,40,CFAMS); trans=groups(5,40,TFAMS)
    gm=hh+trans
    alias=[]
    for i in range(24):
        g=generate(6,i,'stable',level=4)
        for d in [2,6]:
            a=dict(g);a['future_D']=np.full(len(T)-NPAST,d,dtype=int);a['id']=f'06-{i:04d}-future{d}';a['kind']='alias_future';a['base']='alias_future';a['pair']=i
            alias.append(a)
    allg=gm+alias
    rows=[]; feats={}; C7={}; metadata=[]
    for g in allg:
        metadata.append({'id':g['id'],'kind':g['kind'],'base':g['base'],'input_sha256':g['input_sha256'],'t0_D':int(g['past_D'][-1]),'future':{str(h):target(g,h) for h in HONS}})
        rr=[]
        for w,n,sh in configs():
            # Exact same histories, but no need to manufacture more independence.
            r=feature(g,w,n,sh,fit);rr.append(r)
            rows.append({'id':g['id'],'kind':g['kind'],**r})
        feats[g['id']]={r['W']:r for r in rr if r['n']==64 and not r['shift']}
        C7[g['id']]=max(r['C7'] for r in rr)
    stress=[]
    for g in hh[:24]:
        for kind in ['gap','duplicate','scale']:
            corrupt=prepare_stress(g,kind)
            ss=feature(corrupt,64,64,False,fit)['status']
            stress.append({'id':g['id'],'kind':kind,'status':ss})
    pred=[]
    for w in WINS:
        fr=[feats[g['id']][w] for g in allg]
        for h in HONS:
            yy=np.array([target(g,h) for g in allg])
            for m in ['Ridge','ExtraTrees']:
                for rep in ['simple','enhanced']:
                    md,model=models[f'{w}_{h}_{m}_{rep}']
                    pp=model.predict(transform(matrix(fr,rep),md))
                    for g,y,p in zip(allg,yy,pp):
                        pred.append({'id':g['id'],'kind':g['kind'],'W':w,'H':h,'method':m,'rep':rep,'true':float(y),'pred':float(p)})
            for key in ['raw_reference4','free',fit['flow']['best_fixed'],'geoTwoNN','geoLB']:
                for g,r,y in zip(allg,fr,yy):
                    estimate=r['raw_reference4'] if key=='raw_reference4' else r['geo_cal'][0] if key=='geoTwoNN' else r['geo_cal'][1] if key=='geoLB' else r['flow'][key]
                    if estimate is not None:
                        pred.append({'id':g['id'],'kind':g['kind'],'W':w,'H':h,'method':'persistence','rep':key,'true':float(y),'pred':float(estimate)})
    th=fit['c7_threshold']
    summary={'counts':{'nominal':len(hh),'transfer':len(trans),'alias_pairs':len(alias)//2,'feature_rows':len(rows),'predictions':len(pred)},'fit_sha256':sha(fitdir/'fit.json'),'models_sha256':sha(fitdir/'models.pkl')}
    gs={}
    best=fit['flow']['best_fixed']
    for label,subset in [('G1_nominal_stable',[g for g in hh if g['kind']=='stable']),('G2_new_interaction',[g for g in trans if g['kind']=='new_interaction'])]:
        rr=[feats[g['id']][128] for g in subset]
        yy=np.array([r['sample_truth_D'] for r in rr])
        e={key:np.abs(np.array([r['flow'][key] for r in rr])-yy) for key in fit['flow']['params']}
        diff=e[best]-e['free'];ci=quant_ci(diff,100)
        gs[label]={'n':len(rr),'mae':{k:float(v.mean()) for k,v in e.items()},'best_fixed_DEV':best,'gain':float(diff.mean()),'CI95':ci,
                   'pass':bool(diff.mean()>=.10 and ci[0]>0 and e['free'].mean()<=.25),'estimand':'sample-time mean D; pure only G1; G2 dynamic mean scalar coefficient truth'}
    score=[]; tests=[]
    for w in WINS:
        for h in HONS:
            for m in ['Ridge','ExtraTrees']:
                cf=[p for p in pred if p['W']==w and p['H']==h and p['method']==m]
                simple={p['id']:abs(p['pred']-p['true']) for p in cf if p['rep']=='simple'}
                enhanced={p['id']:abs(p['pred']-p['true']) for p in cf if p['rep']=='enhanced'}
                diff=np.array([simple[g['id']]-enhanced[g['id']] for g in hh])
                famgain={}
                for family in CFAMS+TFAMS:
                    z=[g['id'] for g in gm if g['kind']==family]
                    famgain[family]=float(np.mean([simple[i]-enhanced[i] for i in z]))
                score.append({'W':w,'H':h,'method':m,'nominal_mae_simple':float(np.mean([simple[g['id']] for g in hh])),'nominal_mae_enriched':float(np.mean([enhanced[g['id']] for g in hh])),'gain':float(diff.mean()),'CI95':quant_ci(diff,200+len(score)),'p':signp(diff,300+len(score)),'family_gain':famgain})
    for s,q in zip(score,holm([s['p'] for s in score])):
        s['p_holm']=float(q);s['pass']=bool(s['gain']>=.10 and s['CI95'][0]>0 and q<.05 and min(s['family_gain'].values())>=-.10)
    complete=[]
    for w in WINS:
        for h in HONS:
            if all(s['pass'] for s in score if s['W']==w and s['H']==h): complete.append([w,h])
    gs['G3_predictive']={'pass':bool(complete),'complete_duels':complete,'cells':score}
    alerts={}
    for fam in CFAMS+TFAMS+['alias_future']:
        subset=[g for g in allg if g['kind']==fam]; k=sum(C7[g['id']]>th for g in subset)
        alerts[fam]={'k':k,'n':len(subset),'rate':k/len(subset),'CI95_Wilson':wilson(k,len(subset))}
    fp=sum(C7[g['id']]>th for g in hh); fci=wilson(fp,len(hh))
    gs['G4_C7']={'pass':bool(fp/len(hh)<=.05 and fci[1]<=.10 and alerts['two_couplings']['rate']>=.70),'threshold_CAL':th,'nominal_FP':fp,'nominal_n':len(hh),'nominal_CI95':fci,'per_family':alerts}
    nr=sum(row['status']!='AVAILABLE_CONTRACT_ONLY' for row in stress)
    allclean=sum(feats[g['id']][64]['status']=='AVAILABLE_CONTRACT_ONLY' for g in hh)
    hidden=[g for g in trans if g['kind']=='hidden_bias']
    admitted=[g for g in hidden if C7[g['id']]<=th]
    herr=[abs(feats[g['id']][128]['flow']['free']-feats[g['id']][128]['sample_truth_D']) for g in admitted]
    gs['G5_C8']={'pass':bool(nr==72 and allclean/len(hh)>=.95),'refusal':nr,'stress_n':len(stress),'clean_available':allclean,'clean_n':len(hh),
                 'hidden_bias_C8_available':len(hidden),'hidden_bias_C7_and_C8_admitted':len(admitted),'hidden_bias_MAE_if_admitted':float(np.mean(herr)) if herr else None}
    eq_feat=0;eq_pred=0
    for i in range(24):
        g0,g1=alias[2*i:2*i+2];match=(g0['input_sha256']==g1['input_sha256'])
        for w in WINS: match=match and (feats[g0['id']][w]==feats[g1['id']][w])
        eq_feat+=int(match)
        rr0=[p for p in pred if p['id']==g0['id'] and p['method']!='persistence'];rr1=[p for p in pred if p['id']==g1['id'] and p['method']!='persistence']
        eq_pred+=sum(p0['pred']==p1['pred'] for p0,p1 in zip(rr0,rr1))
    gs['G6_alias']={'pass':bool(eq_feat==24 and eq_pred==24*36),'pairs_equal_features':eq_feat,'prediction_pairs_exact':eq_pred,'prediction_pairs_expected':24*36}
    sens=[]
    rindex={(r['id'],r['W'],r['n'],r['shift']):r for r in rows}
    for fam in CFAMS+TFAMS:
        subset=[g for g in gm if g['kind']==fam]
        for w in WINS:
            for n,sh in [(32,False),(128,False),(64,True)]:
                ref=[rindex[(g['id'],w,64,False)] for g in subset]
                var=[rindex[(g['id'],w,n,sh)] for g in subset]
                sens.append({'kind':fam,'W':w,'n':n,'shift':sh,'groups':len(ref),'flow_changes_sign_around_4':sum(a['sign_ref4']!=b['sign_ref4'] for a,b in zip(ref,var)),
                    'Dflow_mae_change':float(np.mean([abs(b['flow']['free']-b['sample_truth_D'])-abs(a['flow']['free']-a['sample_truth_D']) for a,b in zip(ref,var)])),
                    'sample_truth_change_mean_abs':float(np.mean([abs(b['sample_truth_D']-a['sample_truth_D']) for a,b in zip(ref,var)])),
                    'geometry_change_mean_abs':[float(np.mean([abs(a['geo_cal'][j]-b['geo_cal'][j]) for a,b in zip(ref,var) if a['geo_cal'][j] is not None and b['geo_cal'][j] is not None])) if any(a['geo_cal'][j] is not None and b['geo_cal'][j] is not None for a,b in zip(ref,var)) else None for j in range(2)]})
        for w in [128,256]:
            ref=[rindex[(g['id'],w,64,False)] for g in subset];var=[rindex[(g['id'],w//2,64,False)] for g in subset]
            sens.append({'kind':fam,'W':w,'W_comparison':w//2,'n':64,'shift':False,'groups':len(ref),'flow_changes_sign_around_4':sum(a['sign_ref4']!=b['sign_ref4'] for a,b in zip(ref,var)),'sample_truth_change_mean_abs':float(np.mean([abs(b['sample_truth_D']-a['sample_truth_D']) for a,b in zip(ref,var)]))})
    summary['gates']=gs;summary['passed']=sum(v['pass'] for v in gs.values())
    summary['sensitivity']=sens
    summary['C7_global_max']={g['id']:C7[g['id']] for g in allg}
    write_gz(out/'features.json.gz',rows);write_gz(out/'predictions.json.gz',pred);save_json(out/'groups.json',metadata);save_json(out/'stress.json',stress);save_json(out/'summary.json',summary)
    print('HELD done',summary['passed'],'/',len(gs), 'gates:',{k:v['pass'] for k,v in gs.items()},'sha',sha(out/'summary.json'),flush=True)

def selftest():
    ds=np.array([2.,3.,4.,5.,6.]);u0=np.array([.10,.2,.15,.25,.17]);uu=flow_solution(ds,u0,NOM)
    assert np.array_equal(uu[:,0],u0) or np.allclose(uu[:,0],u0,rtol=1e-15)
    # Exact independent closed-form identity for reciprocal u at nonzero k.
    for j,d in enumerate(ds):
        k=NOM[0]*(NOM[1]-d); ex=1/(np.exp(-k*E)/u0[j]+NOM[2]/k*(1-np.exp(-k*E)))
        assert np.allclose(ex,uu[j],rtol=1e-14)
    # Marginality not a constant solution; scale_tension reports observed ratio.
    um=flow_solution(np.array([NOM[1]]),np.array([.1]),NOM)[0]
    assert np.allclose(um,.1/(1+.1*NOM[2]*E))
    zz=SPEC.scale_tension(B,1/uu[0],np.ones(len(B)))
    assert np.allclose(zz['local'],slope_v(uu)[0][0],rtol=1e-14)
    for w,n,sh in configs():
        idx=indices(w,n,sh); assert len(idx)==n and len(np.unique(idx))==n
        assert idx[-1]==NPAST-1 and idx[0]==NPAST-2*w and np.all(idx<NPAST)
    g=generate(0,0,'stable',level=4)
    assert contract(g,indices(64,64))=='AVAILABLE_CONTRACT_ONLY'
    for kind in ['gap','duplicate','scale']: assert contract(prepare_stress(g,kind),indices(64,64))!='AVAILABLE_CONTRACT_ONLY'
    try:fit_flow([g,g,g])
    except ValueError as e: assert 'NON_IDENTIFIABLE_REF' in str(e)
    else:raise AssertionError('single D accepted')
    gg=generate(0,0,'stable',level=4); assert gg['input_sha256']==g['input_sha256']
    print('selftest PASS: closed form, marginality, monolith scale_tension, 12 supports, contract, single D refusal and repeat seed')
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=['selftest','dev','held']);p.add_argument('--out');p.add_argument('--core');p.add_argument('--fit',default=str(BASE/'dev'));p.add_argument('--permit',default='')
    args=p.parse_args();load_core(args.core)
    if args.mode=='selftest': selftest()
    elif args.mode=='dev': dev(args.out)
    elif args.mode=='held': held(args.out,args.fit,args.permit)
if __name__=='__main__':main()
