#!/usr/bin/env python3
import argparse, hashlib, importlib.util, json, math, pathlib, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
import numpy as np
from scipy.stats import norm
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier

ROOT=pathlib.Path(__file__).resolve().parent
MONO=ROOT.parent/'TLog_V3_4_0_Universel_Candidate.py'
mhash='e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e'
assert hashlib.sha256(MONO.read_bytes()).hexdigest()==mhash
spec=importlib.util.spec_from_file_location('tlog_v340',MONO); tlog=importlib.util.module_from_spec(spec);sys.modules[spec.name]=tlog;spec.loader.exec_module(tlog)
reg=tlog.h8_registry()['fields'];names=list(reg)
assert len(names)==29
nums=[x for x in names if x!='SpectralRegime']
C3=[x for x in nums if reg[x]['h8_class']=='C3']
assert set(C3)=={'CorrelationD2','InformationD1','TwoNN','VisibilityGraph','FisherInfo'}
P=json.loads((ROOT/'protocol.json').read_text())

def write(obj,path):
    path.write_text(json.dumps(obj,sort_keys=True,indent=1,allow_nan=False)+'\n')
def battery(x):
    v=tlog.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=1.,clock_provenance='simulated fixed observation coordinate')
    ds=v['fields'];assert set(ds)==set(names)
    return {k:[ds[k]['value'],ds[k]['status']] for k in names}
def descriptors(x):
    s=np.std(x);return [np.mean(x),np.log(max(s,1e-12)),np.corrcoef(x[:-1],x[1:])[0,1],np.mean(np.abs(np.diff(x))),np.log(max(np.mean(x*x),1e-12)),np.corrcoef(x[:-2],x[2:])[0,1]]
def observe(x,context,phase,noise,gain,offset):
    if not phase or context=='none':return x+noise*.12
    if context=='affine':return gain*x+offset+noise*.12
    if context=='compression':return np.tanh(x*gain)*2+offset+noise*.12
    return x+noise*.8+offset
def generate(task):
    split,i=task;cfg=P['split'][split];r=np.random.default_rng(np.random.SeedSequence([cfg['seed'],i]))
    mech=cfg['mechanisms'][i%2];context=['none','affine','compression','noise'][(i//2)%4]
    n=[64,96,128][(i//8)%3]
    a=float(r.uniform(.20,.55));strength=float(r.uniform(.60,1.0));gain=float(r.uniform(1.25,1.80));offset=float(r.uniform(-.7,.7))
    eps=r.normal(size=2*n+128);obsnoise=r.normal(size=2*n);paths=[]
    for y in [0,1]:
        x=np.zeros(2*n+128)
        for k in range(2,len(x)):
            on=bool(y and k>=128+n)
            if mech=='AR': x[k]=(a+.30*strength*on)*x[k-1]+eps[k]
            elif mech=='diffusion_variance':x[k]=a*x[k-1]+(1+.65*strength*on)*eps[k]
            elif mech=='bounded_nonlinear':x[k]=a*x[k-1]+(.10+.95*strength*on)*np.tanh(x[k-1])+eps[k]
            else:x[k]=(a+.30*strength*on)*x[k-1]-(.12+.40*strength*on)*x[k-2]+eps[k]
        p=x[128:];paths.append(np.r_[observe(p[:n],context,0,obsnoise[:n],gain,offset),observe(p[n:],context,1,obsnoise[n:],gain,offset)])
    assert np.array_equal(paths[0][:n],paths[1][:n])
    assert all(np.all(np.isfinite(x)) and np.max(np.abs(x))<100 for x in paths)
    b0=battery(paths[0][:n]);out=[]
    for y,path in enumerate(paths):
        b1=battery(path[n:]);d=np.asarray(descriptors(path[n:]))-np.asarray(descriptors(path[:n]))
        fields={}
        for k in nums:
            u,v=b0[k][0],b1[k][0]
            m0=u is not None and np.isfinite(float(u));m1=v is not None and np.isfinite(float(v))
            fields[k]={'v':[float(u) if m0 else None,float(v) if m1 else None,float(v-u) if m0 and m1 else None],'m':[int(m0),int(m1),int(m0 and m1)]}
        v=[];m=[]
        for q in [b0,b1]:
            cat=q['SpectralRegime'][0];v.extend([int(cat=='powerlaw_fbm'),int(cat=='nonqualified_spectrum')]);m.extend([int(cat is not None)]*2)
        fields['SpectralRegime']={'v':v,'m':m}
        out.append({'y':y,'post_battery':b1,'pre_battery':b0,'fields':fields,'simple':d.tolist()})
    return {'i':i,'n':n,'mechanism':mech,'observer':context,'branches':out,'max_abs':max(np.max(np.abs(x)) for x in paths)}
def collect(split,workers):
    cfg=P['split'][split]
    with ProcessPoolExecutor(max_workers=workers) as ex:rows=list(ex.map(generate,[(split,i) for i in range(cfg['worlds'])]))
    write(rows,ROOT/f'{split}.json');return rows
def flatten(rows):return [b for r in rows for b in r['branches']]
def arrays(rows):
    b=flatten(rows);S=np.asarray([r['simple'] for r in b]);V={k:np.asarray([r['fields'][k]['v'] for r in b],float) for k in names};M={k:np.asarray([r['fields'][k]['m'] for r in b],float) for k in names};Y=np.array([r['y'] for r in b]);return S,V,M,Y
def fit_scale(X):
    med=[];std=[]
    for x in X.T:
        ok=x[np.isfinite(x)];m=float(np.median(ok)) if len(ok) else 0.;s=float(np.std(ok)) if len(ok) else 0.
        med.append(m);std.append(s if len(ok)>=4 and s>1e-8*max(1,abs(m)) else 0.)
    return np.array(med),np.array(std)
def scale(X,ms):
    m,s=ms;out=np.zeros_like(X);valid=np.isfinite(X)&(s>0);np.divide(X-m,s,out=out,where=valid);return np.clip(out,-8,8)
def prep_fit(A):
    S,V,M,Y=A;return fit_scale(S),{k:fit_scale(v) for k,v in V.items()}
def prep_apply(A,fit):
    S,V,M,Y=A;return scale(S,fit[0]),{k:scale(x,fit[1][k]) for k,x in V.items()},M,Y
def signatures(A,grp):
    _,V,M,_=A
    X=np.column_stack([V[k][:,2] for k in grp]);X-=np.mean(X,axis=0)
    norm=np.sqrt(np.sum(X*X,axis=0));Z=np.divide(X,norm,out=np.zeros_like(X),where=norm>1e-12)
    lam=np.maximum(np.linalg.eigvalsh(Z.T@Z),0);lam=lam[lam>1e-12]
    prob=lam/lam.sum() if len(lam) else np.array([1.]);rank=np.exp(-np.sum(prob*np.log(prob)))
    q=np.sort([M[k][:,2].mean() for k in grp]);joint=np.mean(np.all(np.column_stack([M[k][:,2] for k in grp])>0,axis=1))
    return np.r_[rank/len(grp),q,joint]
def matches(A):
    cand=list(combinations([k for k in nums if k not in C3],5));rng=np.random.default_rng(940404)
    choices=rng.choice(len(cand),size=2048,replace=False);target=signatures(A,C3)
    scored=[]
    for j in choices:
        grp=list(cand[j]);sig=signatures(A,grp)
        dist=float(np.sqrt(np.mean((sig-target)**2)));scored.append((dist,grp,sig.tolist()))
    scored.sort(key=lambda a:(a[0],a[1]));return target.tolist(),scored[:12]
def fmat(A,name,groups):
    S,V,M,Y=A
    if name=='simple':return S
    if name=='mask':return np.column_stack([M[k] for k in names])
    if name=='simple_mask':return np.column_stack([S,*[M[k] for k in names]])
    grp=groups[name]
    cols=[S]+[V[k] for k in grp]
    if name!='C3_nomask':cols += [M[k] for k in grp]
    return np.column_stack(cols)
def model(kind):
    return LogisticRegression(C=1,max_iter=1000,solver='lbfgs') if kind=='LR' else ExtraTreesClassifier(n_estimators=128,min_samples_leaf=4,random_state=9404,n_jobs=1)
def wilson(k,n):
    z=norm.ppf(.975);p=k/n;return float((p+z*z/(2*n)+z*np.sqrt(p*(1-p)/n+z*z/(4*n*n)))/(1+z*z/n))
def boot(d):
    d=d.reshape(-1,2).mean(1);r=np.random.default_rng(940405);b=d[r.integers(len(d),size=(10000,len(d)))].mean(1);return [float(z) for z in np.quantile(b,[.025,.975])]
def model_hash(m):
    if hasattr(m,'coef_'):payload=m.coef_.tobytes()+m.intercept_.tobytes()
    else:
        payload=b''.join(t.tree_.threshold.tobytes()+t.tree_.feature.tobytes()+t.tree_.value.tobytes()+t.tree_.children_left.tobytes()+t.tree_.children_right.tobytes() for t in m.estimators_)
    return hashlib.sha256(payload).hexdigest()
def eval_models(dev,cal,held=None):
    Da=arrays(dev);fit=prep_fit(Da);D=prep_apply(Da,fit);C=prep_apply(arrays(cal),fit)
    target,matched=matches(D)
    groups={'D1':['InformationD1'],'C3':C3,'C3_nomask':C3,'all29':names,**{f'match_{i:02d}':g for i,(_,g,_) in enumerate(matched)}}
    envelope={'target_signature':target,'matched':matched,'groups':groups,'scale':{'simple':[x.tolist() for x in fit[0]],'fields':{k:[a.tolist() for a in v] for k,v in fit[1].items()}},'models':{}}
    if held is not None:H=prep_apply(arrays(held),fit);hy=H[-1]
    res={}
    for kind in ['LR','ET']:
        out={};losses={};envelope['models'][kind]={}
        for name in ['simple','mask','simple_mask',*groups]:
            m=model(kind);m.fit(fmat(D,name,groups),D[-1])
            p=m.predict_proba(fmat(C,name,groups))[:,1];neg=p[C[-1]==0]
            t=float(np.sort(neg)[min(len(neg)-1,math.ceil(.95*(len(neg)+1))-1)])
            envelope['models'][kind][name]={'threshold':t,'cal_predictions':p.tolist(),'fit_sha256':model_hash(m)}
            if held is not None:
                pred=m.predict_proba(fmat(H,name,groups))[:,1];loss=(pred-hy)**2;losses[name]=loss
                fp=int(np.sum((pred>t)&(hy==0)));tp=int(np.sum((pred>t)&(hy==1)));n=int((hy==0).sum());pos=int((hy==1).sum())
                out[name]={'brier':float(loss.mean()),'p':pred.tolist(),'fp':fp,'tp':tp,'fpr':fp/n,'tpr':tp/pos,'fpr_Wilson95_upper':wilson(fp,n),'threshold':t}
        if held is not None:
            for name,d in out.items():
                delta=losses['simple']-losses[name];d.update(gain_over_simple=float(delta.mean()),ci95=boot(delta))
            delta=losses['D1']-losses['C3'];out['C3'].update(gain_over_D1=float(delta.mean()),ci95_vs_D1=boot(delta))
            res[kind]=out
    return envelope,res
def c8():
    x=np.random.default_rng(940406).normal(size=96);z=x.copy();z[10]=np.nan
    return {'NaN_refused':all(s=='REFUSED_PREFLIGHT' for v,s in battery(z).values()),'constant_refused':all(s=='REFUSED_PREFLIGHT' for v,s in battery(np.ones(96)).values()),'short_refused':all(s=='REFUSED_PREFLIGHT' for v,s in battery(x[:20]).values())}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=['preheld','held','existing-held','replay']);ap.add_argument('--workers',type=int,default=2);a=ap.parse_args()
    if a.phase=='preheld':
        dev=collect('DEV',a.workers);cal=collect('CAL',a.workers);f,_=eval_models(dev,cal);write(f,ROOT/'frozen.json')
        files=['protocol.json','run.py','DEV.json','CAL.json','frozen.json']
        (ROOT/'PREHELD.sha256').write_text(''.join(f'{hashlib.sha256((ROOT/f).read_bytes()).hexdigest()}  {f}\n' for f in files))
        print('PREHELD ready',flush=True)
    else:
        for line in (ROOT/'PREHELD.sha256').read_text().splitlines():
            h,f=line.split('  '); assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==h
        dev=json.loads((ROOT/'DEV.json').read_text());cal=json.loads((ROOT/'CAL.json').read_text())
        if a.phase=='held':held=collect('HELD',a.workers)
        else:
            held=json.loads((ROOT/'HELD.json').read_text())
            if a.phase=='replay':
                for split,rows in [('DEV',dev),('CAL',cal),('HELD',held)]:
                    for i in [0,1]:assert generate((split,i))==rows[i]
        f,res=eval_models(dev,cal,held);assert json.dumps(f,sort_keys=True,allow_nan=False)==json.dumps(json.loads((ROOT/'frozen.json').read_text()),sort_keys=True,allow_nan=False)
        lr=res['LR'];c=lr['C3'];d=lr['D1'];matches=[v['brier'] for n,v in lr.items() if n.startswith('match')]
        count=sum(q>c['brier'] for q in matches);median=float(np.median(matches));gates={'G1_C3_over_D1':c['gain_over_D1']>=.01 and c['ci95_vs_D1'][0]>0,'G2_D1_over_simple':d['gain_over_simple']>=.01 and d['ci95'][0]>0,'G3_matching_specificity':median-c['brier']>=.01 and count>=10,'G4_C7':c['fpr']<=.05 and c['fpr_Wilson95_upper']<=.10 and c['tpr']>=.5}
        rows=dev+cal+held
        st=Counter(s for r in rows for b in [r['branches'][0]['pre_battery'],r['branches'][0]['post_battery'],r['branches'][1]['post_battery']] for v,s in b.values())
        summary={'n_worlds':len(rows),'held':len(held),'actual_batteries':3*len(rows),'status':dict(st),'max_abs':max(r['max_abs'] for r in rows),'c3_better_matched_count':count,'median_matched_brier':median,'match_distances':[m[0] for m in f['matched']]}
        result={'models':res,'gates':gates,'summary':summary,'c8':c8(),'monolith_sha256':mhash}
        if a.phase=='replay':assert result==json.loads((ROOT/'results.json').read_text());print('Exact: six worlds, all fitted hashes and scores/predictions')
        else:write(result,ROOT/'results.json');print(json.dumps({'summary':summary,'gates':gates,'c8':result['c8']},indent=2))
if __name__=='__main__':main()
