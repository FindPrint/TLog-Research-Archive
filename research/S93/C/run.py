import argparse, hashlib, importlib.util, json, math, os
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from scipy.special import expit
from scipy.stats import spearmanr

HERE=Path(__file__).resolve().parent
MON=HERE.parent/'TLog_V3_4_0_Universel_Candidate.py'
SHA='e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e'
assert hashlib.sha256(MON.read_bytes()).hexdigest()==SHA
spec=importlib.util.spec_from_file_location('tlog_s93c',MON)
m=importlib.util.module_from_spec(spec)
import sys
sys.modules[spec.name]=m
spec.loader.exec_module(m)
N=160
PARTS={'dev':(32,93031001,.55,.2,2), 'cal':(32,93031002,.7,.25,2), 'held':(64,93031003,.85,.35,3)}
METHODS=['T_original','T_neff','T_cov','T_rank','T_info']
QUALITY=['info','cov','rank','min','confidence']

def number(v):
    return float(v) if v is not None and np.isfinite(v) else None

def dumps(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n'

def ess(a):
    if not np.isfinite(a).all(): return None
    z=a-a.mean()
    v=float(z@z)
    if not v>0: return None
    rho=np.correlate(z,z,'full')[len(z)-1:]/v
    # Geyer-like initial positive adjacent positive pairs, no claim of rigorous MCMC ESS.
    s=0.
    for i in range(1,len(z)-1,2):
        p=rho[i]+rho[i+1]
        if p<=0: break
        s+=p
    return float(np.clip(len(z)/(1+2*s),1,len(z)))

def rank_ratio(a):
    if len(a)<2 or np.any(np.std(a,axis=0)==0): return None
    r=np.corrcoef(a.T)
    return float(len(r)/np.sum(r*r))

def maxrun(mask):
    ends=np.diff(np.r_[False,mask,False].astype(int))
    return int(np.max(np.flatnonzero(ends==-1)-np.flatnonzero(ends==1),initial=0))

def oracle_ess(n,rho):
    k=np.arange(1,n)
    return float(n/(1+2*np.sum((1-k/n)*rho**k)))

def observe(x,view,rng,rho,gap,dup):
    if view=='ar':
        y=x.copy()
        for t in range(1,len(y)):
            y[t]=rho*y[t-1]+np.sqrt(1-rho**2)*y[t]
        return y
    if view=='repeat':
        return np.repeat(x[::4],4,axis=0)
    if view=='gap':
        y=x.copy()
        y[rng.choice(len(x),int(round(gap*len(x))),replace=False)] = np.nan
        return y
    if view=='affine':
        y=x.copy()
        for k in range(dup): y[:,k+1]=(k+2)*x[:,0]+k
        return y
    return x.copy()

def measure(a,part,world,D,view):
    mask=np.isfinite(a).all(1)
    b=a[mask] # geometric unordered estimator, not temporal compaction
    d=number(m.s47_f3_levina_bickel_detail(b,k=10,theiler=0)['value'])
    w_cov=float(mask.mean())
    e=ess(a[:,0]); w_info=None if e is None else e/len(b)
    w_rank=rank_ratio(b)
    t=None if d is None else (d-4)*math.log(len(b))
    scores={'T_original':t,
        'T_neff':None if d is None or e is None else (d-4)*math.log(e),
        'T_cov':None if t is None else t*w_cov,
        'T_rank':None if t is None or w_rank is None else t*w_rank,
        'T_info':None if t is None or w_info is None else t*w_info}
    quality={'info':w_info,'cov':w_cov,'rank':w_rank,
        'min':None if w_info is None or w_rank is None else min(w_info,w_cov,w_rank),
        'confidence':None if t is None else abs(t)}
    battery=m.f3_compute_29_estimators(a[:,0])
    assert len(battery)==29
    if not mask.all(): assert all(v is None for v in battery.values())
    return dict(part=part,world=world,D=D,y=int(D>4),view=view,nobs=int(mask.sum()),max_contiguous=maxrun(mask),d=d,n_eff=e,quality=quality,scores=scores,fields=battery)

def generate(part,max_world=None):
    nw,seed,rho,gap,dup=PARTS[part]
    rng=np.random.default_rng(seed)
    rows=[]
    for i in range(nw if max_world is None else max_world):
        D=[2,3,5,6][i%4]
        q,_=np.linalg.qr(rng.normal(size=(6,D)))
        x=rng.normal(size=(N,D))@q.T
        for view in ['iid','ar','repeat','gap','affine']:
            rows.append(measure(observe(x,view,rng,rho,gap,dup),part,i,D,view))
        if (i+1)%8==0: print(part,i+1,flush=True)
    return rows

def fit(dev,cal):
    models={}
    for k in METHODS:
        use=[r for r in dev if r['scores'][k] is not None]
        x=np.array([r['scores'][k] for r in use])
        y=np.array([r['y'] for r in use])
        # Same preprocessing, DEV only.
        mu=float(x.mean()); sd=float(x.std())
        model=LogisticRegression(C=1,solver='lbfgs',max_iter=1000).fit(((x-mu)/sd)[:,None],y)
        models[k]=[mu,sd,float(model.coef_[0,0]),float(model.intercept_[0])]
    thr={}
    for k in QUALITY:
        ss=sorted(r['quality'][k] for r in cal if r['quality'][k] is not None and r['d'] is not None)
        # coverage goal counts all records, including unavailable; equality retained
        target=int(np.ceil(.7*len(cal)))
        thr[k]=float(ss[max(0,len(ss)-target)]) if ss else None
    return dict(models=models,thresholds=thr,cal_coverage={k:sum(r['quality'][k] is not None and r['d'] is not None and r['quality'][k]>=thr[k] for r in cal)/len(cal) for k in QUALITY})

def ci_by_world(rows,diff):
    groups=np.array([np.mean([v for r,v in zip(rows,diff) if r['world']==w]) for w in sorted({r['world'] for r in rows})])
    z=np.random.default_rng(93031999).choice(groups,(2000,len(groups)),replace=True).mean(1)
    return [float(np.mean(groups)),*[float(q) for q in np.quantile(z,[.025,.975])]]

def wrong(r): return float((r['d']>4)!=bool(r['y'])) if r['d'] is not None else None

def summarize(rows,fitdata):
    def avg(a): return float(np.mean(a)) if len(a) else None
    common=[r for r in rows if all(r['scores'][k] is not None for k in METHODS)]
    loss={}
    for k,(mu,sd,a,b) in fitdata['models'].items():
        loss[k]=np.array([(expit(a*(r['scores'][k]-mu)/sd+b)-r['y'])**2 for r in common])
    metrics={}
    for k in METHODS:
        use=[r for r in rows if r['scores'][k] is not None]
        flips=sum((r['scores'][k]>0)!=(r['scores']['T_original']>0) for r in use)
        metrics[k]={'coverage':len(use)/len(rows),'common_brier':avg(loss[k]),'gain_ci_world':ci_by_world(common,loss['T_original']-loss[k]),'sign_changes':flips}
    quality={}
    base=[r for r in rows if r['d'] is not None]
    for k in QUALITY:
        thr=fitdata['thresholds'][k]
        a=[r for r in base if r['quality'][k] is not None and r['quality'][k]>=thr]
        # comparator at equal observed held count, deterministic tie-break predeclared.
        q=sorted(base,key=lambda r:(-r['quality']['confidence'],r['world'],r['view']))[:len(a)]
        wa={w:[wrong(r) for r in a if r['world']==w] for w in sorted({r['world'] for r in rows})}
        wq={w:[wrong(r) for r in q if r['world']==w] for w in wa}
        # paired bootstrap on counts rather than assuming each view independent
        g=np.array([[sum(wa[w]),len(wa[w]),sum(wq[w]),len(wq[w])] for w in wa])
        reps=g[np.random.default_rng(93031999).integers(0,len(g),(2000,len(g)))].sum(1)
        good=(reps[:,1]>0)&(reps[:,3]>0)
        delta=reps[good,2]/reps[good,3]-reps[good,0]/reps[good,1]
        quality[k]={'coverage':len(a)/len(rows),'risk':avg([wrong(r) for r in a]),'same_count_confidence_risk':avg([wrong(r) for r in q]),'risk_gain_ci95':[float(v) for v in np.quantile(delta,[.025,.975])] if len(delta) else None,'accepted_by_view':{v:sum(r['view']==v for r in a) for v in sorted({r['view'] for r in rows})}}
    views={}
    for v in sorted({r['view'] for r in rows}):
        s=[r for r in rows if r['view']==v]
        views[v]={'count':len(s),'d_coverage':sum(r['d'] is not None for r in s)/len(s),'mae_d':avg([abs(r['d']-r['D']) for r in s if r['d'] is not None]),'sign_error':avg([wrong(r) for r in s if r['d'] is not None]),'n_eff_median':number(np.median([r['n_eff'] for r in s if r['n_eff'] is not None])) if any(r['n_eff'] is not None for r in s) else None,'coverage_median':float(np.median([r['quality']['cov'] for r in s])),'rank_median':float(np.median([r['quality']['rank'] for r in s])),'field_non_estimable':{f:sum(r['fields'][f] is None for r in s) for f in s[0]['fields']}}
    # C7: within world, average score quality and average sign error; permute world aggregates.
    worlds=sorted({r['world'] for r in rows})
    q=np.array([np.mean([r['quality']['rank'] for r in rows if r['world']==w]) for w in worlds])
    e=np.array([np.mean([wrong(r) for r in base if r['world']==w]) for w in worlds])
    z=float(spearmanr(q,e).statistic)
    rng=np.random.default_rng(93031997)
    null=[abs(float(spearmanr(q,rng.permutation(e)).statistic)) for _ in range(999)]
    return {'rows':len(rows),'common_support':len(common),'scores':metrics,'quality':quality,'views':views,'c7_rank_error_world_spearman':{'rho':z,'p_empirical':(1+sum(v>=abs(z) for v in null))/1000},'oracle_ess_AR1':{part:oracle_ess(N,p[2]) for part,p in PARTS.items()}}

def controls():
    rng=np.random.default_rng(93031000)
    x=rng.normal(size=(160,3))
    a=np.c_[x,x]
    # Same observations; unknown extra latent dimensions can vary independently.
    b=np.c_[x,rng.normal(size=x.shape)]; observed=np.c_[b[:,:3],b[:,:3]]
    assert np.array_equal(a,observed)
    geom=m.s47_f3_levina_bickel_detail(a,theiler=0)['value']
    geom_b=m.s47_f3_levina_bickel_detail(observed,theiler=0)['value']
    assert geom==geom_b
    assert rank_ratio(a)==rank_ratio(observed)
    # Effective rank is coordinate-dependent under invertible mixing.
    mix=x.copy(); mix[:,1]+=20*x[:,0]
    rep=np.repeat(x[:,0],4)
    # Coverage is non-identifiable without declared planned grid.
    return {'alias_D3_D6':{'observed_identical':True,'LB_equal':geom==geom_b,'w_rank_equal':rank_ratio(a)==rank_ratio(observed),'observed_n':len(a),'true_D':[3,6]},'invertible_mix_rank_ratio':[rank_ratio(x),rank_ratio(mix)],'repeat_same_support':{'n':[len(x),len(rep)],'unique_rows':[len(np.unique(x,axis=0)),len(np.unique(rep))],'ess_est':[ess(x[:,0]),ess(rep)],'oracle_mean_independent':len(x)},'coverage_same_80_samples':[80/80,80/160],'T_D4_exact_zero':all((4-4)*math.log(n)*w==0 for n in [2,32,160,640] for w in [.01,.5,1,10])}

def main():
    p=argparse.ArgumentParser(); p.add_argument('stage',choices=['preheld','held','replay']); args=p.parse_args()
    if args.stage=='preheld':
        dev=generate('dev'); cal=generate('cal'); data={'dev':dev,'cal':cal,'fit':fit(dev,cal),'exact_controls':controls()}
        (HERE/'preheld.json').write_text(dumps(data))
        seal={f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in ['run.py','PROTOCOL_FR.md','preheld.json']}
        (HERE/'PREHELD_SHA256.json').write_text(dumps(seal))
    else:
        seal=json.loads((HERE/'PREHELD_SHA256.json').read_text())
        assert all(hashlib.sha256((HERE/f).read_bytes()).hexdigest()==sha for f,sha in seal.items())
        data=json.loads((HERE/'preheld.json').read_text())
        if args.stage=='held':
            held=generate('held')
            (HERE/'held.json').write_text(dumps(held))
            (HERE/'results.json').write_text(dumps(dict(summary=summarize(held,data['fit']),controls=data['exact_controls'],fit=data['fit'])))
        else:
            saved=json.loads((HERE/'held.json').read_text())
            fresh=generate('held',8)
            assert dumps(fresh)==dumps(saved[:len(fresh)])
            assert dumps(summarize(saved,data['fit']))==dumps(json.loads((HERE/'results.json').read_text())['summary'])
            (HERE/'replay.json').write_text(dumps({'held_groups_recomputed':8,'rows':len(fresh),'byte_equal':True,'summary_recomputed_exact':True,'scope':'Not full raw replay'}))
if __name__=='__main__': main()
