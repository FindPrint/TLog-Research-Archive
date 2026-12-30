#!/usr/bin/env python3
import argparse, hashlib, importlib.util, json, math, pathlib, sys
from collections import Counter
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from concurrent.futures import ProcessPoolExecutor
from scipy.stats import norm

ROOT=pathlib.Path(__file__).resolve().parent
MONO=ROOT.parent/'TLog_V3_4_0_Universel_Candidate.py'
mhash='e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e'
assert hashlib.sha256(MONO.read_bytes()).hexdigest()==mhash
spec=importlib.util.spec_from_file_location('tlog_v340',MONO); tlog=importlib.util.module_from_spec(spec); sys.modules[spec.name]=tlog;spec.loader.exec_module(tlog)
reg=tlog.h8_registry()['fields']; names=list(reg)
assert len(names)==29
nums=[x for x in names if x!='SpectralRegime']
classes={x:reg[x]['h8_class'] for x in names}
P=json.loads((ROOT/'protocol.json').read_text())
N=96

def series(r, mechanism, active, sensor, complementary=False, held=False):
    x=np.zeros(2*N); eps=r.normal(size=2*N); typ=mechanism
    x[0]=eps[0]
    for i in range(1,len(x)):
        after=i>=N and active
        strength=1 if complementary else .33
        if typ=='AR':
            a=.38+(.52*strength if after else 0); x[i]=a*x[i-1]+eps[i]
        elif typ=='variance':
            x[i]=.35*x[i-1]+(1+.9*strength*after)*eps[i]
        elif typ=='bounded_nonlinear':
            v=x[i-1]; x[i]=(.4*v+.08*np.tanh(v)+eps[i]) if not after else (.4*v+1.8*strength*np.tanh(v)+eps[i])
        elif typ=='oscillator':
            a=.75 if after else .25
            c=(a-.25)*strength+.25
            x[i]=c*x[i-1]-(.5*strength if after else .10)*x[max(i-2,0)]+eps[i]
    # Complementary channel is an actual separate measurement, not a transformed first flux.
    x+=r.normal(scale=(.85 if held and complementary else .20 if complementary else .30),size=x.size)
    if sensor: x[N:]=x[N:]*(1.6 if held else 1.3)+(1.0 if held else .6)
    return x

def desc(x):
    s=np.std(x); return [float(np.mean(x)),float(np.log(max(s,1e-12))),float(np.corrcoef(x[:-1],x[1:])[0,1]),float(np.mean(np.abs(np.diff(x)))),float(np.log(max(np.mean(x*x),1e-12)))]
def battery(x):
    v=tlog.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=1.0,clock_provenance='simulated fixed observation coordinate')
    ds=v['fields']; assert set(ds)==set(names)
    return {k:[ds[k]['value'],ds[k]['status']] for k in names}
def channel(x):
    b0,b1=battery(x[:N]),battery(x[N:])
    d=np.array(desc(x[N:]))-np.array(desc(x[:N]))
    vals=[]; masks=[]
    for k in nums:
        v0=b0[k][0];v1=b1[k][0]
        ok0=v0 is not None and np.isfinite(float(v0)); ok1=v1 is not None and np.isfinite(float(v1))
        vals.extend([float(v0) if ok0 else None,float(v1) if ok1 else None,float(v1-v0) if ok0 and ok1 else None])
        masks.extend([int(ok0),int(ok1),int(ok0 and ok1)])
    for phase in [b0,b1]:
        cat=phase['SpectralRegime'][0]; vals.extend([int(cat=='powerlaw_fbm'),int(cat=='nonqualified_spectrum')]); masks.extend([int(cat is not None)]*2)
    return {'values':vals,'masks':masks,'simple':d.tolist(),'battery_pre':b0,'battery_post':b1}
def affine(a,b):
    ac=a-a.mean();bc=b-b.mean()
    coeff=np.dot(ac,bc)/np.dot(ac,ac)
    return bool(np.max(np.abs(bc-coeff*ac))<=1e-10*max(1,np.max(np.abs(bc))))
def gen(task):
    split,i=task; cfg=P['partition'][split];r=np.random.default_rng(np.random.SeedSequence([cfg['seed'],i]))
    held=split=='HELD';y=int(i%2);mechanism=cfg['mechanisms'][(i//2)%2]; sensor=(i//4)%3==0
    x=series(r,mechanism,y,sensor,False,held)
    dup=(2.7 if (i//8)%2 else -.8)*x+2.0
    z=series(r,mechanism,y,sensor,True,held)
    return {'i':i,'label':y,'mechanism':mechanism,'sensor':sensor,'x':channel(x),'red':channel(dup),'comp':channel(z),'c8_affine_red':affine(x,dup),'c8_affine_comp':affine(x,z)}
def write(obj,path):
    path.write_text(json.dumps(obj,sort_keys=True,indent=1,allow_nan=False)+'\n')
def collect(split, workers):
    cfg=P['partition'][split]
    with ProcessPoolExecutor(max_workers=workers) as ex: rows=list(ex.map(gen,[(split,i) for i in range(cfg['worlds'])]))
    write(rows,ROOT/f'{split}.json')
    return rows
def arr(rows,panel):
    def block(key):
        return np.array([row['x'][key]+row[panel][key] for row in rows],dtype=float)
    return block('simple'),block('values'),block('masks'),np.array([r['label'] for r in rows])
def fit_scale(X):
    med=[]; std=[]
    for x in X.T:
        ok=x[np.isfinite(x)]
        m=float(np.median(ok)) if len(ok) else 0.
        s=float(np.std(ok)) if len(ok) else 0.
        med.append(m);std.append(s if s>1e-8*max(1,abs(m)) and len(ok)>=4 else 0.)
    return np.array(med),np.array(std)
def scale(X,ms):
    m,s=ms; out=np.zeros_like(X); valid=np.isfinite(X)&(s>0)
    np.divide(X-m,s,out=out,where=valid)
    return np.clip(out,-8,8)
def rms(w):
    return w/np.sqrt(np.mean(w*w))
def corr(X):
    c=X-X.mean(axis=0); s=np.sqrt(np.sum(c*c,axis=0)); unit=np.divide(c,s,out=np.zeros_like(c),where=s>1e-12)
    return unit.T@unit
def weights(X):
    c=corr(X); abs_c=np.abs(c); np.fill_diagonal(abs_c,1)
    g=rms(1/np.sqrt(abs_c.sum(1)))
    width=X.shape[1]//2
    tags=[classes[k] for k in nums for _ in range(3)]+[classes['SpectralRegime']]*4
    assert len(tags)==width
    h=np.ones(len(g))
    for cl in sorted(set(tags)):
        ids=np.where(np.array(tags*2)==cl)[0]
        h[ids]=1/np.sqrt(abs_c[np.ix_(ids,ids)].sum(1))
    h=rms(h)
    # Flux geometry counts across matched feature coordinates, independent of orientation.
    f=float(np.median(np.abs(np.diag(c[:width,width:]))))
    # Symmetric two-flux scalar cannot distinguish the two; preserve this null-control insight.
    fweights=np.full(len(g),1/np.sqrt(1+f))
    fweights=rms(fweights)
    # Internal spectral effective rank is a geometry descriptor, not a reliability probability.
    flux_ranks=[]
    for sl in [slice(0,width),slice(width,2*width)]:
        ev=np.maximum(np.linalg.eigvalsh(c[sl,sl]),0.)
        ev=ev[ev>1e-12]
        p=ev/ev.sum() if len(ev) else np.array([1.])
        flux_ranks.append(float(np.exp(-np.sum(p*np.log(p)))))
    rankw=rms(np.repeat(np.sqrt(flux_ranks),width))
    joint=rms(h*rankw)
    eig,vec=np.linalg.eigh(c); loading=vec[:,-1]**2
    # Positive, sign invariant loading. Do not interpret dominance as reliability.
    pca=rms(np.clip(np.sqrt(loading*len(loading)),.25,4))
    methods={'equal':np.ones(len(g)),'geometry':g,'h8_geometry':h,'flux_geometry':fweights,'flux_rank':rankw,'combined':joint,'pca':pca}
    rng=np.random.default_rng(930204)
    for j in range(12):
        w=g.copy()
        for cl in sorted(set(tags)):
            for offset in [0,width]:
                ids=np.where(np.array(tags)==cl)[0]+offset
                w[ids]=rng.permutation(w[ids])
        methods[f'random_{j:02d}']=w
    return methods,{'cross_flux_abs_corr_median':f,'flux_effective_ranks':flux_ranks,'top_eigenvalue':float(eig[-1]),'top_eigengap':float(eig[-1]-eig[-2])}
def fmat(name,S,V,M,ws):
    if name=='simple':return S
    if name=='mask':return M
    return np.c_[S,V*ws[name],M]
def model(kind):
    if kind=='LR':return LogisticRegression(C=1,max_iter=1000,solver='lbfgs')
    return ExtraTreesClassifier(n_estimators=128,min_samples_leaf=4,random_state=9302,n_jobs=1)
def wilson(k,n):
    z=norm.ppf(.975);p=k/n;return float((p+z*z/(2*n)+z*np.sqrt(p*(1-p)/n+z*z/(4*n*n)))/(1+z*z/n))
def bootstrap(d):
    r=np.random.default_rng(930205); b=d[r.integers(len(d),size=(10000,len(d)))].mean(1);return [float(x) for x in np.quantile(b,[.025,.975])]
def eval_models(Dev,Cal,Held=None):
    res={}; frozen={}
    for panel in ['red','comp']:
        ds,dv,dm,dy=arr(Dev,panel); cs,cv,cm,cy=arr(Cal,panel)
        scales=[fit_scale(ds),fit_scale(dv)]
        ds=scale(ds,scales[0]);dv=scale(dv,scales[1]);cs=scale(cs,scales[0]);cv=scale(cv,scales[1])
        ws,meta=weights(dv); frozen[panel]={'weights':{k:v.tolist() for k,v in ws.items()},'scales':[[x.tolist() for x in z] for z in scales],'geometry':meta,'models':{}}
        if Held is not None:
            hs,hv,hm,hy=arr(Held,panel);hs=scale(hs,scales[0]);hv=scale(hv,scales[1])
        res[panel]={}
        for kind in ['LR','ET']:
            out={}; losses={}
            for name in ['simple','mask',*ws]:
                mod=model(kind);mod.fit(fmat(name,ds,dv,dm,ws),dy)
                lo=mod.predict_proba(fmat(name,cs,cv,cm,ws))[:,1][cy==0]
                threshold=float(np.sort(lo)[min(len(lo)-1,math.ceil(.95*(len(lo)+1))-1)])
                frozen[panel]['models'][f'{kind}_{name}']={'threshold':threshold,'cal_neg':lo.tolist()}
                if Held is not None:
                    pred=mod.predict_proba(fmat(name,hs,hv,hm,ws))[:,1]; loss=(pred-hy)**2;losses[name]=loss
                    fp=int(np.sum((pred>threshold)&(hy==0)));tp=int(np.sum((pred>threshold)&(hy==1)));neg=int((hy==0).sum());pos=int((hy==1).sum())
                    out[name]={'brier':float(loss.mean()),'fp':fp,'tp':tp,'fpr':fp/neg,'fpr_Wilson95_upper':wilson(fp,neg),'tpr':tp/pos,'p':pred.tolist(),'threshold':threshold}
            if Held is not None:
                for n in out:
                    d=losses['equal']-losses[n];out[n].update(gain_over_equal=float(d.mean()),ci95=bootstrap(d))
                res[panel][kind]=out
    return frozen,res

def c8_stress():
    x=np.random.default_rng(930206).normal(size=96)
    bad=x.copy();bad[20]=np.nan
    b=battery(bad); const=battery(np.ones(96))
    return {'declared_nan_refused':all(s=='REFUSED_PREFLIGHT' for v,s in b.values()),'constant_refused':all(s=='REFUSED_PREFLIGHT' for v,s in const.values()),'affine_pos_neg_and_offset':all(affine(x,a*x+2) for a in [.5,-2,3]),'independent_not_affine':not affine(x,np.roll(x,1))}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=['preheld','refreeze','held','replay']);ap.add_argument('--workers',type=int,default=2);a=ap.parse_args()
    if a.phase in ('preheld','refreeze'):
        if a.phase=='preheld':
            dev=collect('DEV',a.workers);cal=collect('CAL',a.workers)
        else:
            assert not (ROOT/'HELD.json').exists()
            dev=json.loads((ROOT/'DEV.json').read_text());cal=json.loads((ROOT/'CAL.json').read_text())
        frozen,_=eval_models(dev,cal);write(frozen,ROOT/'frozen.json')
        files=['protocol.json','run.py','DEV.json','CAL.json','frozen.json']
        (ROOT/'PREHELD.sha256').write_text(''.join(f'{hashlib.sha256((ROOT/f).read_bytes()).hexdigest()}  {f}\n' for f in files))
        print('PREHELD ready',flush=True)
    else:
        for line in (ROOT/'PREHELD.sha256').read_text().splitlines():
            h,f=line.split('  ');assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==h
        dev=json.loads((ROOT/'DEV.json').read_text());cal=json.loads((ROOT/'CAL.json').read_text())
        if a.phase=='held':held=collect('HELD',a.workers)
        else:
            held=json.loads((ROOT/'HELD.json').read_text())
            for split,rows in [('DEV',dev),('CAL',cal),('HELD',held)]:
                for i in [0,1]:assert gen((split,i))==rows[i]
        frozen,res=eval_models(dev,cal,held);assert frozen==json.loads((ROOT/'frozen.json').read_text())
        status=Counter(s for row in dev+cal+held for k in ['x','red','comp'] for half in ['battery_pre','battery_post'] for v,s in row[k][half].values())
        counts={'worlds_held':len(held),'affine_red':sum(r['c8_affine_red'] for r in held),'affine_comp':sum(r['c8_affine_comp'] for r in held),'status':dict(status)}
        primary=all(res[p]['LR']['geometry']['gain_over_equal']>=.01 and res[p]['LR']['geometry']['ci95'][0]>0 for p in ['red','comp'])
        gates={'primary_geometry_gain':primary,'primary_c7':all(res[p]['LR']['geometry']['fpr']<=.05 and res[p]['LR']['geometry']['fpr_Wilson95_upper']<=.10 and res[p]['LR']['geometry']['tpr']>=.5 for p in ['red','comp'])}
        result={'models':res,'counts':counts,'c8_stress':c8_stress(),'gates':gates,'monolith_sha256':mhash}
        if a.phase=='replay':assert result==json.loads((ROOT/'results.json').read_text());print('Exact replay: 6 worlds, all models/weights/predictions',flush=True)
        else:write(result,ROOT/'results.json');print(json.dumps({'gates':gates,'counts':counts,'c8':result['c8_stress']},indent=2),flush=True)
if __name__=='__main__':main()
