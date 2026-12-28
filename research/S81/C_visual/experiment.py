"""S81-C synthetic study. fit and held are separate invocations. No real images claimed."""
import argparse, csv, hashlib, importlib.util, json, math, os
from pathlib import Path
import sys
import numpy as np
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from scipy.stats import norm

ROOT=Path(__file__).resolve().parent
P=json.loads((ROOT/'protocol.json').read_text())
ARMS=P['arms']
def dump(path,data):
    Path(path).write_text(json.dumps(data,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def load_mono(path):
    assert sha(path)==P['monolith_sha256'], "Incorrect frozen monolith"
    spec=importlib.util.spec_from_file_location('tlog_frozen',path)
    mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod)
    return mod
def examples(role):
    p=P['roles'][role];rng=np.random.default_rng(p['seed'])
    t=np.arange(256)/64
    yy,xx=np.meshgrid(np.linspace(-1,1,8),np.linspace(-1,1,16),indexing='ij')
    for f in p['families']:
        for i in range(p['n_per_family']):
            y=i%2
            # Physical state: longitudinal oscillator + transverse activation.
            # Longitudinal projection weak, varied by family. Camera measures
            # distinct transverse state, not a deterministic rendering of x.
            phi=rng.uniform(-np.pi,np.pi);freq=rng.uniform(1.0,2.8)
            amp=rng.uniform(.65,1.35);offset=rng.normal(0,.2)
            a=rng.uniform(.24,.60)
            # family-specific temporal envelopes, held generator families disjoint
            carrier=amp*np.sin(2*np.pi*freq*t+phi)
            if f==0: shape=np.sin(2*np.pi*(freq+1.5)*t+phi)
            elif f==1: shape=np.tanh(3*np.sin(2*np.pi*freq*t+phi))
            elif f==2: shape=np.sin(2*np.pi*(freq*t+.10*t*t)+phi)
            elif f==3: shape=np.sin(2*np.pi*(freq+.7)*t+phi)*np.sin(.8*t)
            elif f==4: shape=np.sign(np.sin(2*np.pi*freq*t+phi))*np.cos(.3*t)
            else: shape=np.sin(2*np.pi*(freq*t+.2*np.sin(t))+phi)
            u=offset+carrier+y*a*shape+.1*rng.normal()*t
            sigma=rng.uniform(.28,.52)
            raw=u+rng.normal(0,sigma,256)
            red=u[:128]+rng.normal(0,sigma,128)
            # transverse pattern: y is a separate state parameter. Spatial pattern
            # orientation and phase variable and held distributions shifted.
            theta=rng.uniform(0,2*np.pi); k=rng.uniform(1.0,1.6)
            z=np.cos(theta)*xx+np.sin(theta)*yy
            transverse=np.cos(2*np.pi*k*z+phi)
            if f==1 or f==4: transverse=np.tanh(2*transverse)
            elif f in (2,5): transverse*=np.exp(-.4*(xx*xx+yy*yy))
            illumination=rng.normal(0,.35)+rng.normal(0,.20)*xx+rng.normal(0,.20)*yy
            camera=illumination+(rng.uniform(.55,.95) if y else rng.uniform(0,.15))*transverse+rng.normal(0,.36,xx.shape)
            yield dict(group=f'{role}-{f}-{i:03}',family=f,y=y,raw=raw,red=red,camera=camera)
def numeric(x):
    x=np.asarray(x);z=x-np.mean(x);sd=max(np.std(z),1e-12)
    feats=[x.mean(),sd,np.max(x)-np.min(x),np.median(x),np.mean(np.abs(np.diff(x))),np.mean(np.diff(x)**2),np.mean(np.diff(x,2)**2)]
    feats.extend(np.quantile(x,[.05,.25,.5,.75,.95]))
    feats.extend(np.dot(z[k:],z[:-k])/(len(x)-k)/sd**2 for k in (1,2,3,4,6,8,12,16,24,32))
    sp=np.abs(np.fft.rfft(z))**2/len(x)**2
    feats.extend(np.log1p(v.sum()) for v in np.array_split(sp[1:],16))
    feats.extend(np.std(v) for v in np.array_split(x,8))
    feats.extend(np.mean(v) for v in np.array_split(x,8))
    feats.extend([np.argmax(sp[1:])+1,np.sum(sp[1:]*np.arange(1,len(sp)))/max(np.sum(sp[1:]),1e-12)])
    return np.r_[x,feats]
def maps(x):
    # Derive all panels exclusively from 256 observed scalars. No raster text,
    # labels, color scaling fitted on outcome or true physical parameters.
    micro=x[-64:].reshape(8,8).mean(1)
    recurrence=np.abs(micro[:,None]-micro[None,:])
    spec=np.array([np.log1p(np.abs(np.fft.rfft(a))[1:9]**2/32**2) for a in x.reshape(8,32)])
    profile=[]
    for w in [32,48,64,80,112,144,192,256]:
        v=x[-w:];z=v-np.mean(v);sp=np.abs(np.fft.rfft(z))**2/w**2
        profile.append([np.mean(v),np.std(v),np.ptp(v),np.mean(np.abs(np.diff(v))),np.mean(np.diff(v)**2),np.mean(np.diff(v,2)**2),sp[1:4].sum(),sp[4:].sum()])
    return np.stack([recurrence,spec,np.array(profile)])
def camera_numeric(c):
    # Conventional camera features share same classifier as all arms.
    # Preserve pixels, gradients and two-dimensional spectrum, no label annotation.
    p=np.abs(np.fft.rfft2(c-c.mean()))**2/c.size**2
    return np.r_[c.ravel(),c.mean(),c.std(),np.ptp(c),np.mean(np.diff(c,axis=0)**2),np.mean(np.diff(c,axis=1)**2),np.quantile(c,[.1,.5,.9]),np.log1p(p.ravel())]
def tlog_features(mod,x):
    vals=[]
    for w in P['windows']:
        out=mod.s57_qualified_battery(x[-w:],backend='f3',order='ordered_time',dt=1/64,clock_provenance='synthetic exact 64 Hz')
        # function schema checked at preflight before freezing
        fields=out['fields']
        for k,v in sorted(fields.items()):
            q=v.get('value')
            if k=='SpectralRegime':
                vals.extend([float(q==cat) if v.get('status')=='AVAILABLE_CATEGORY' else np.nan for cat in ('powerlaw_fbm','nonqualified_spectrum')])
            elif v.get('status')=='AVAILABLE_POINT' and isinstance(q,(float,int)) and not isinstance(q,bool) and np.isfinite(q): vals.append(float(q))
            else: vals.append(np.nan)
        # spectral category retained separately if available; never blended into dimensions
    return np.array(vals)
def features(role,mod,output):
    rows=list(examples(role)); matrices={arm:[] for arm in ARMS}
    for q in rows:
        x=q['raw']; a=numeric(x); b=maps(x).ravel()
        c=tlog_features(mod,x)
        z=numeric(x[:128])
        matrices['numeric'].append(a)
        matrices['derived'].append(b)
        matrices['numeric_derived'].append(np.r_[a,b])
        matrices['numeric_tlog'].append(np.r_[a,c])
        matrices['numeric_camera'].append(np.r_[z,camera_numeric(q['camera'])])
        matrices['numeric_redundant'].append(np.r_[z,numeric(q['red'])])
    matrices={k:np.asarray(v,dtype=float) for k,v in matrices.items()}
    np.savez_compressed(output/f'{role}_observations.npz',raw=np.array([q['raw'] for q in rows]),redundant=np.array([q['red'] for q in rows]),camera=np.array([q['camera'] for q in rows]),y=np.array([q['y'] for q in rows]),family=np.array([q['family'] for q in rows]),group=np.array([q['group'] for q in rows]))
    np.savez_compressed(output/f'{role}_features.npz',**matrices)
    return rows,matrices
def transform_fit(X):
    finite=np.isfinite(X);mins=np.min(np.where(finite,X,np.inf),axis=0);maxs=np.max(np.where(finite,X,-np.inf),axis=0)
    size=np.maximum(np.abs(mins),np.abs(maxs))
    good=(finite.sum(axis=0)>=.80*len(X)) & np.isfinite(size)
    good &= np.where(good,np.abs(maxs-mins),0)>64*np.finfo(float).eps*np.where(good,size,1)
    idx=np.flatnonzero(good); A=X[:,idx]
    med=np.nanmedian(np.where(np.isfinite(A),A,np.nan),axis=0)
    filled=np.where(np.isfinite(A),A,med)
    sd=np.std(filled,axis=0)
    valid=sd>64*np.finfo(float).eps*np.max(np.abs(filled),axis=0)
    idx=idx[valid];med=med[valid];sd=sd[valid]
    V=filled[:,valid]
    lo=V.min(axis=0);hi=V.max(axis=0);span=hi-lo
    return dict(idx=idx.tolist(),median=med.tolist(),sd=sd.tolist(),lo=(lo-.1*span).tolist(),hi=(hi+.1*span).tolist())
def transform(X,p):
    a=X[:,p['idx']];ok=np.isfinite(a);filled=np.where(ok,a,p['median'])
    out=((filled-np.array(p['median']))/np.array(p['sd']))
    # Derived deterministic transforms may overflow common projections; clip after reporting.
    frac=np.mean((~ok)|(filled<np.array(p['lo']))|(filled>np.array(p['hi'])),axis=1)
    return np.clip(out,-12,12),frac,np.mean(~ok,axis=1)
def design(X,model,seed):
    if model=='logistic':return X
    rng=np.random.default_rng(seed);p=X.shape[1]
    weights=rng.normal(0,1/math.sqrt(p),(p,128));phase=rng.uniform(0,2*np.pi,128)
    return np.sqrt(2/128)*np.cos(X@weights+phase)
def predict(X,p):
    xx,frac,missing=transform(X,p['prep'])
    z=design(xx,p['model'],p['seed'])
    return expit(z@np.array(p['coef'])+p['intercept']),frac,missing
def fit(dev,cal,yd,yc):
    fits={}
    for ai,arm in enumerate(ARMS):
        prep=transform_fit(dev[arm]);D,_,_=transform(dev[arm],prep)
        for model in P['models']:
            seed=8110320
            Z=design(D,model,seed)
            lr=LogisticRegression(C=.3 if model=='logistic' else 10,solver='lbfgs',max_iter=2000,tol=1e-10)
            lr.fit(Z,yd)
            p=dict(prep=prep,seed=seed,coef=lr.coef_[0].tolist(),intercept=float(lr.intercept_[0]),model=model,dimension=Z.shape[1],raw_dimension=dev[arm].shape[1])
            _,frac,_=predict(cal[arm],p);p['c8_support_limit']=float(np.quantile(frac,.995,method='higher'))
            fits[f'{arm}/{model}']=p
    allp=np.array([predict(cal[key.split('/')[0]],p)[0] for key,p in fits.items()]).T
    nullmax=np.max(allp[yc==0],axis=1);rank=math.ceil((len(nullmax)+1)*.95)
    threshold=float(np.sort(nullmax)[rank-1]) if rank<=len(nullmax) else 1.
    return dict(fits=fits,c7_threshold=threshold,c7_n=len(nullmax),c7_rank=rank)
def metrics(rows,matrices,frozen):
    y=np.array([r['y'] for r in rows]);f=np.array([r['family'] for r in rows]);probs={};detail=[]
    for key,p in frozen['fits'].items():
        arm=key.split('/')[0];v,frac,missing=predict(matrices[arm],p)
        probs[key]=v
        for i,r in enumerate(rows):detail.append(dict(group=r['group'],family=int(f[i]),target=int(y[i]),arm=arm,model=p['model'],prob=float(v[i]),c8_out_fraction=float(frac[i]),missing_fraction=float(missing[i]),c8_qualified=bool(frac[i]<=p['c8_support_limit'])))
    losses={k:(v-y)**2 for k,v in probs.items()}
    rowscore=[]
    for k,v in probs.items():
        q=np.array([d['c8_qualified'] for d in detail if d['arm']+'/'+d['model']==k])
        rowscore.append(dict(key=k,brier=float(losses[k].mean()),errors=int(np.count_nonzero((v>=.5)!=y)),coverage=float(q.mean()),qualified_brier=float(np.mean(losses[k][q])) if q.any() else None))
    threshold=frozen['c7_threshold'];globalmax=np.max(np.stack(list(probs.values())),axis=0);null=globalmax[y==0]>threshold
    def wilson(k,n):
        z=norm.ppf(.975);p=k/n;den=1+z*z/n;center=(p+z*z/(2*n))/den;h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
        return [float(max(0,center-h)),float(min(1,center+h))]
    result=dict(scores=rowscore,c7=dict(null_count=len(null),false_alarms=int(null.sum()),wilson95=wilson(int(null.sum()),len(null)),threshold=threshold,positive_alert=int(np.count_nonzero((globalmax>threshold)&(y==1)))))
    return result,detail,losses
def gates(losses,rows):
    fam=np.array([q['family'] for q in rows]);rng=np.random.default_rng(P['randomization_seed']);out=[]
    n=len(rows);B=P['bootstrap_B'];R=P['permutation_B']
    for base,other in P['gates']:
        for model in P['models']:
            d=losses[base+'/'+model]-losses[other+'/'+model]
            bc=np.concatenate([rng.choice(np.flatnonzero(fam==k),size=(B,(fam==k).sum()),replace=True) for k in np.unique(fam)],axis=1)
            draws=d[bc].mean(1);lower,upper=np.quantile(draws,[.025,.975])
            signs=rng.choice([-1,1],size=(R,n));pv=(1+np.count_nonzero((signs*d).mean(1)>=d.mean()))/(R+1)
            out.append(dict(base=base,other=other,model=model,gain=float(d.mean()),ci95=[float(lower),float(upper)],p=float(pv),family_gains={str(k):float(d[fam==k].mean()) for k in np.unique(fam)}))
    order=np.argsort([d['p'] for d in out]);mx=0
    for rank,i in enumerate(order):
        mx=max(mx,(len(out)-rank)*out[i]['p']);out[i]['holm']=min(1,mx)
    for d in out:d['passes']=bool(d['gain']>=.01 and d['ci95'][0]>0 and d['holm']<=.05 and min(d['family_gains'].values())>0)
    return out
def main():
    p=argparse.ArgumentParser();p.add_argument('role',choices=['fit','held','preflight']);p.add_argument('--monolith',required=True);p.add_argument('--out',required=True);p.add_argument('--frozen');a=p.parse_args();output=Path(a.out);output.mkdir(parents=True,exist_ok=True);mod=load_mono(a.monolith)
    if a.role=='preflight':
        r=next(iter(examples('DEV')));o=mod.s57_qualified_battery(r['raw'],backend='f3',order='ordered_time',dt=1/64,clock_provenance='synthetic exact 64 Hz');print(o.keys());print(next(iter(o['fields'].items())))
        print(tlog_features(mod,r['raw']).shape);return
    if a.role=='fit':
        dev,X=features('DEV',mod,output);cal,Y=features('CAL',mod,output)
        f=fit(X,Y,np.array([q['y'] for q in dev]),np.array([q['y'] for q in cal]))
        f.update(protocolsha=sha(ROOT/'protocol.json'),sourcesha=sha(ROOT/'experiment.py'),DEV_sha=sha(output/'DEV_observations.npz'),CAL_sha=sha(output/'CAL_observations.npz'),DEV_feature_sha=sha(output/'DEV_features.npz'),CAL_feature_sha=sha(output/'CAL_features.npz'))
        dump(output/'frozen.json',f)
        for name,rows,M in [('DEV',dev,X),('CAL',cal,Y)]:
            result,detail,_=metrics(rows,M,f);dump(output/f'{name}_metrics.json',result);dump(output/f'{name}_predictions.json',detail)
    else:
        assert a.frozen
        f=json.loads(Path(a.frozen).read_text());assert f['protocolsha']==sha(ROOT/'protocol.json') and f['sourcesha']==sha(ROOT/'experiment.py'),"frozen source mismatch"
        rows,M=features('HELD',mod,output);result,detail,L=metrics(rows,M,f);result['gates']=gates(L,rows);result['frozen_sha']=sha(a.frozen);dump(output/'HELD_metrics.json',result);dump(output/'HELD_predictions.json',detail)
if __name__=='__main__':main()
