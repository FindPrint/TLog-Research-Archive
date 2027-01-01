#!/usr/bin/env python3
"""Separate audit: no import of study.py; validates archive and computes quadrature."""
import json, math, hashlib, pathlib
import numpy as np
from scipy.integrate import quad
from scipy.stats import qmc
from scipy.special import ndtri
here=pathlib.Path(__file__).parent
p=json.loads((here/'protocol.json').read_text()); data=json.loads((here/'results.json').read_text())
checks=0
def ok(c):
    global checks
    assert c
    checks+=1
def close(a,b,rtol=1e-11,atol=1e-11):
    ok(np.allclose(a,b,rtol=rtol,atol=atol))
def slope(b,q):
    # Pairwise formula, independent implementation without regression fit.
    t=list(map(math.log,b)); y=list(map(math.log,q))
    pairs=[(t[j]-t[i],y[j]-y[i]) for i in range(len(t)) for j in range(i+1,len(t))]
    return math.fsum(x*z for x,z in pairs)/math.fsum(x*x for x,z in pairs)
def exact_cont(D,p,b):
    v=D-2*p
    return math.log(2) if v==0 else ((2/b)**v-(1/b)**v)/v
for name,len_expected in [('train',90),('held',360),('challenge',80),('crossover',40)]:
    rows=data[name];ok(len(rows)==len_expected)
    seen=set()
    for r in rows:
        tag=(r['family'],r['p'],r['D'],r['rep'])
        ok(tag not in seen);seen.add(tag);ok(r['b']==p[name]['scales']);ok(len(r['q'])==4);ok(min(r['q'])>0)
        close(slope(r['b'],r['q']),r['slope'])
        if name=='challenge':
            close(slope(r['b'],r['observed']),r['observed_slope'])
            close(slope(r['b'],r['corrected']),r['corrected_slope'])
            close(r['q'],r['corrected'])
for order in [1,2,3]:
    r=[x for x in data['train'] if x['p']==order]; D=[x['D'] for x in r]; y=[x['slope'] for x in r]
    R=math.fsum(a+b for a,b in zip(D,y))/len(D);close(R,data['fit'][str(order)]['free_R'])
    dbar=np.mean(D); ybar=np.mean(y); m=np.dot(np.array(D)-dbar,np.array(y)-ybar)/np.sum((np.array(D)-dbar)**2)
    close([m,ybar-m*dbar],data['fit'][str(order)]['affine'])
close(math.fsum(r['D']+r['slope'] for r in data['train'])/len(data['train']),data['fit']['common_R'])
# Exact continuum integration with independent adaptive quadrature at each D,p,b
for D in range(1,11):
    for order in [1,2,3]:
        b=p['held']['scales']; exact=[exact_cont(D,order,v) for v in b]
        for v,Q in zip(b,exact):
            numerical=quad(lambda k:k**(D-1-2*order),1/v,2/v,epsabs=1e-12,epsrel=1e-10)[0]
            close(numerical,Q,rtol=1e-9,atol=1e-12)
        close(slope(b,exact),2*order-D)
# Independent metrics and bootstrap verification
G1=G2=G3=G4=G5=G6=True
i=0
for fam in p['held']['families']:
    for order in [1,2,3]:
        rr=[r for r in data['held'] if r['family']==fam and r['p']==order]
        D=np.array([r['D'] for r in rr]);Y=np.array([slope(r['b'],r['q']) for r in rr])
        preds={str(R):R-D for R in [2,4,6]}
        f=data['fit'][str(order)]; preds.update(free_R=f['free_R']-D,affine=f['affine'][0]*D+f['affine'][1],common_R=data['fit']['common_R']-D)
        err={k:abs(Y-v) for k,v in preds.items()}
        ar=data['assessment']['held'][fam][str(order)]
        for k,v in err.items(): close(np.mean(v),ar['MAE'][k])
        c=err[str(2*order)]
        for R in [2,4,6]:
            if R==2*order: continue
            ds=err[str(R)]-c
            i+=1; rg=np.random.default_rng(1054117+i)
            chunks=[]
            for d in np.unique(D):
                z=ds[D==d]
                chunks.append(np.sum(z[rg.integers(0,len(z),(2000,len(z)))],axis=1))
            interval=np.percentile(np.sum(chunks,axis=0)/len(rr),[.5,99.5])
            close(interval,ar['fixed_gain'][str(R)]['CI99']);close(np.mean(ds),ar['fixed_gain'][str(R)]['gain'])
            G1 &= bool(np.mean(ds)>=.5 and interval[0]>0)
        G2 &= bool(abs(f['free_R']-2*order)<=.25 and np.mean(err['free_R'])<=.25)
        G3 &= bool(np.mean(c)<=.25 and max(c[D==2*order])<=.25)
for order in [1,2]:
    rr=[r for r in data['challenge'] if r['p']==order]
    y=np.array([slope(r['b'],r['observed']) for r in rr]); d=np.array([r['D'] for r in rr])
    c=np.array([slope(r['b'],r['corrected']) for r in rr])
    v=[np.mean(abs(y-(2*order-d))),np.mean(abs(y-(2*(order+1)-d))),np.mean(abs(c-(2*order-d)))]
    rec=data['assessment']['challenge'][str(order)]
    close(v,[rec['observed_true_R_mae'],rec['observed_wrong_R_mae'],rec['corrected_true_R_mae']])
    G4 &= bool(v[0]-v[1]>=.5 and v[2]<=.25)
for order in [2,3]:
    rr=[r for r in data['crossover'] if r['p']==order]
    d=np.array([r['D'] for r in rr]); y=np.array([slope(r['b'],r['q']) for r in rr])
    e=np.mean(abs(y-(2*order-d))); g=np.mean(abs(y-(2-d)))
    close(e,data['assessment']['crossover'][str(order)]['declared_high_order_mae'])
    close(g,data['assessment']['crossover'][str(order)]['lower_order_R2_mae'])
    G5 &= bool(e>.25)
ok(len(data['cumulative'])==48)
def fit(x,y):
    X=np.column_stack([x,np.ones(len(x))]); return np.linalg.lstsq(X,y,rcond=None)[0]
for order in [1,2,3]:
    tr=[r for r in data['cumulative'] if r['p']==order and r['split']=='train']
    he=[r for r in data['cumulative'] if r['p']==order and r['split']=='held']
    x=np.array(tr[0]['b']);y=np.mean([r['q'] for r in tr],axis=0);z=np.array(he[0]['b']); t=np.array([r['q'] for r in he])
    models={}
    for n,xt,yt,zt in [('log',np.log(x),y,np.log(z)),('power',np.log(x),np.log(y),np.log(z)),('linear',x,y,z)]:
        a,b=fit(xt,yt);pred=a*zt+b
        if n=='power':pred=np.exp(pred)
        close(pred,data['assessment']['cumulative'][str(order)]['held_predictions'][n])
        models[n]=float(np.mean(abs(np.log(pred)-np.log(t))))
        close(models[n],data['assessment']['cumulative'][str(order)]['mae_log_Q'][n])
    G6 &= bool(all(models[k]-models['log']>=.005 for k in ['power','linear']))
for i,G in enumerate([G1,G2,G3,G4,G5,G6],1):ok(G==data['assessment']['gates'][f'G{i}'])
# Independent quasi-Monte Carlo quadrature of the anisotropic dispersion.
# No reuse of Gaussian amplitudes or PRNG seed from the experiment.
# Marginal angular direction normalisation; numerical oracle, not empirical truth.
oracle=[]
for D in range(1,11):
    b=p['held']['scales']
    out=[]
    for seed in [35417,35419]:
        sam=qmc.Sobol(d=D+1,scramble=True,seed=seed+D).random_base2(m=14)
        dirs=ndtri(sam[:,1:]);dirs/=np.linalg.norm(dirs,axis=1,keepdims=True)
        qs={j:[] for j in [1,2,3]}
        for v in b:
            r=np.exp(-math.log(v)+sam[:,0]*math.log(2));k=r[:,None]*dirs
            omega=np.sum(4*np.sin(k/2)**2*np.linspace(.7,1.3,D)[None,:],axis=1)
            w=r**D*math.log(2)
            for j in qs:qs[j].append(float(np.mean(w/omega**j)))
        out.append({j:slope(b,v) for j,v in qs.items()})
    for j in [1,2,3]:
        rr=[r['slope'] for r in data['held'] if r['family']=='anisotropic lattice dispersion' and r['D']==D and r['p']==j]
        s1,s2=out[0][j],out[1][j]
        oracle.append({'D':D,'p':j,'qmc1':s1,'qmc2':s2,'observed_mean':float(np.mean(rr))})
def digest(f):return hashlib.sha256((here/f).read_bytes()).hexdigest()
for manifest in ['GEL.sha256','TRAIN.sha256']:
    for line in (here/manifest).read_text().splitlines():
        sha,name=line.split();ok(sha==digest(name))
ok(data['train_sha256']==digest('train.json'))
summary={'audit_assertions':checks,'all_gates_recomputed':True,'max_absolute_oracle_seed_difference':max(abs(o['qmc1']-o['qmc2']) for o in oracle),'mae_mean_slope_vs_oracle':float(np.mean([abs(o['observed_mean']-(o['qmc1']+o['qmc2'])/2) for o in oracle])),'qmc_oracle':oracle}
(here/'audit.json').write_text(json.dumps(summary,sort_keys=True,indent=2,allow_nan=False)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k!='qmc_oracle'},indent=2))
