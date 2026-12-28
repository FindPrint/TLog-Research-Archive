#!/usr/bin/env python3
"""S80-D controlled, prospective RG-inspired numerical model; not real field-theory data."""
import argparse, hashlib, json, math
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.special import roots_hermite
from scipy.optimize import minimize_scalar
from scipy.stats import norm
P=Path(__file__).resolve().parent
PROTOCOL=P/'PROTOCOL_D.json'
SIGMA=.02
N=8192
HERMX,HERMW=roots_hermite(80)
HERMX=HERMX*np.sqrt(2)
def dump(path,obj):
    path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def flow(D,family,g0,t,c):
    lam=6-2*D if family=='sextic' else 4-D
    def rhs(_,y):
        u=np.exp(y[0])
        return [lam-u-c*u*u]
    q=solve_ivp(rhs,(0,max(t)),[math.log(g0)],t_eval=t,method='DOP853',rtol=5e-12,atol=5e-13)
    assert q.success and len(q.t)==len(t)
    return q.y[0]
def sample_variance(rng,g,p):
    accepted=[]
    n=0;proposals=0
    while n<N:
        x=rng.standard_normal(2*max(N-n,256))
        u=rng.random(len(x))
        take=x[u<np.exp(-g*x**p/p)]
        if len(take):
            take=take[:N-n];accepted.append(take);n+=len(take)
        proposals+=len(x)
    z=np.concatenate(accepted)
    assert len(z)==N
    y=z*z
    return dict(mean=float(y.mean()),se=float(y.std(ddof=1)/np.sqrt(N)),sample_n=N,generated_proposals=proposals,sample_sha256=hashlib.sha256(np.ascontiguousarray(z,dtype='<f8').tobytes()).hexdigest())
def variance(g,p):
    assert np.isfinite(g) and g>=0
    if g <= 4.0:
        x=HERMX;w=HERMW*np.exp(-g*x**p/p)
        return float(np.dot(w,x*x)/w.sum())
    # For deliberately bad reference predictors g can become very large:
    # transform x=g**(-1/p)*z before independent adaptive quadrature.
    scale=g**(-1.0/p)
    def weight(z): return np.exp(-.5*(scale*z)**2-z**p/p)
    a=quad(weight,0,np.inf,epsabs=1e-12,epsrel=1e-12)[0]
    bb=quad(lambda z:z*z*weight(z),0,np.inf,epsabs=1e-12,epsrel=1e-12)[0]
    return float(scale*scale*bb/a)
def make_groups(part):
    proto=json.loads(PROTOCOL.read_text());spec=proto['split'][part]
    seed0=spec['first_seed'];rows=[];t=np.log(spec['ratios']);i=0
    for family in spec['families']:
        for D in proto['dimensions']:
            for j in range(spec['groups_per_D_family']):
                seed=seed0+i;i+=1
                # Separate RNG for mechanism, coupling measurement and local observable.
                rng,assay,fluct=[np.random.default_rng(z) for z in np.random.SeedSequence(seed).spawn(3)]
                limits=(2e-4,.001) if family=='weak' else ((2e-5,1e-4) if family=='sextic' else (.06,.3))
                g0=float(np.exp(rng.uniform(*np.log(limits))))
                c=float(rng.uniform(.4,1.2)) if family=='cubic' else 0.
                y0=math.log(g0);truth=flow(D,family,g0,t,c)
                measured0=y0+assay.normal(0,SIGMA)
                ends=truth+assay.normal(0,SIGMA,size=len(t))
                p=6 if family=='sextic' else 4
                scales=[]
                for b,ell,y,ym in zip(spec['ratios'],t,truth,ends):
                    row=dict(b=b,t=float(ell),true_log_g=float(y),assay_log_g=float(ym),true_tension=float(y0-y),measured_tension=float(measured0-ym),fluctuation=sample_variance(fluct,float(np.exp(y)),p),exact_local_variance=variance(float(np.exp(y)),p))
                    scales.append(row)
                rows.append(dict(seed=seed,group_id=f'{family}_{D}_{j:02d}',family=family,D=D,p=p,true_initial_g=g0,c=c,initial_log_assay=float(measured0),scales=scales))
    return rows
def qmap(b,kind):
    if kind=='log': return np.log(b)
    if kind=='linear': return b-1.
    if kind=='sqrt': return 2*(np.sqrt(b)-1.)
    raise ValueError(kind)
def logistic_tension(y0,D,b,r,a,kind='log'):
    # Assumed flow model, exact solution separate from solve_ivp data generator.
    lam=r-D;t=qmap(b,kind);g0=np.exp(y0)
    integral=t if lam==0 else np.expm1(lam*t)/lam
    return (D-r)*t+np.log1p(a*g0*integral)
def fit_model(dev):
    weak=[g for g in dev if g['family']=='weak'];fin=[g for g in dev if g['family']=='finite']
    # OLS reference, no independent compensating ln(b) term.
    y=np.array([s['measured_tension'] for g in weak for s in g['scales']])
    D=np.array([g['D'] for g in weak for s in g['scales']]);t=np.array([s['t'] for g in weak for s in g['scales']])
    r=float(np.dot(t,D*t-y)/np.dot(t,t))
    models={'canonical_free_r':r,'nonlinear':{}}
    for rr,kind in [(2,'log'),(4,'log'),(8,'log'),(4,'linear'),(4,'sqrt')]:
        def objective(a):
            return float(np.mean([(logistic_tension(g['initial_log_assay'],g['D'],s['b'],rr,a,kind)-s['measured_tension'])**2 for g in fin for s in g['scales']]))
        q=minimize_scalar(objective,bounds=(0,4),method='bounded',options={'xatol':1e-11})
        vals=[(q.x,q.fun),(0.,objective(0.)),(4.,objective(4.))]
        a,loss=min(vals,key=lambda z:z[1])
        models['nonlinear'][f'r{rr}_{kind}']={'a':float(a),'dev_mse':float(loss),'optimizer_success':bool(q.success),'boundary':a in (0.,4.)}
    return models
def predict(groups,fit):
    rows=[]
    for g in groups:
        for s in g['scales']:
            b=s['b'];D=g['D'];p=g['p'];y0=g['initial_log_assay']
            models={'zero':0.,'canonical_free_log':(D-fit['canonical_free_r'])*qmap(b,'log')}
            for r in (2,4,8):
                models[f'canonical_r{r}_log']=(D-r)*qmap(b,'log')
            for kind in ('linear','sqrt'):
                models[f'canonical_r4_{kind}']=(D-4)*qmap(b,kind)
            for name,par in fit['nonlinear'].items():
                ref,kind=name.split('_');r=int(ref[1:])
                models[f'nonlinear_{name}']=logistic_tension(y0,D,b,r,par['a'],kind)
            for r in (2,3,4,8):models[f'sextic_ref{r}_log']=2*(D-r)*qmap(b,'log')
            for name,T in models.items():
                gg=float(np.exp(y0-T)); assert gg>=0 and np.isfinite(gg)
                pred=variance(gg,p)
                rows.append(dict(seed=g['seed'],family=g['family'],D=D,b=b,model=name,pred_tension=float(T),target_tension=s['measured_tension'],true_tension=s['true_tension'],pred_fluctuation=pred,target_fluctuation=s['fluctuation']['mean'],true_fluctuation=s['exact_local_variance']))
    return rows
def group_losses(pred):
    acc={}
    for r in pred:
        k=(r['family'],r['D'],r['seed'],r['model'])
        a=acc.setdefault(k,[[],[],[],[]])
        a[0].append(abs(r['pred_tension']-r['target_tension']))
        a[1].append(abs(r['pred_tension']-r['true_tension']))
        a[2].append(abs(r['pred_fluctuation']-r['target_fluctuation']))
        a[3].append(abs(r['pred_fluctuation']-r['true_fluctuation']))
    return [dict(family=k[0],D=k[1],seed=k[2],model=k[3],mae_tension=float(np.mean(a[0])),mae_true_tension=float(np.mean(a[1])),mae_fluct=float(np.mean(a[2])),mae_true_fluct=float(np.mean(a[3]))) for k,a in sorted(acc.items())]
def summaries(loss):
    out=[]
    for f in sorted(set(x['family'] for x in loss)):
        for d in ['all',2,3,4,5,6]:
            for m in sorted(set(x['model'] for x in loss)):
                a=[x for x in loss if x['family']==f and (d=='all' or x['D']==d) and x['model']==m]
                out.append(dict(family=f,D=d,model=m,n_groups=len(a),**{k:float(np.mean([x[k] for x in a])) for k in ['mae_tension','mae_true_tension','mae_fluct','mae_true_fluct']}))
    return out
def paired(loss,f,left,right,metric,seed,D=None):
    a={x['seed']:x[metric] for x in loss if x['family']==f and x['model']==left and (D is None or x['D']==D)}
    b={x['seed']:x[metric] for x in loss if x['family']==f and x['model']==right and (D is None or x['D']==D)}
    assert a.keys()==b.keys()
    delta=np.array([a[k]-b[k] for k in sorted(a)])
    rng=np.random.default_rng(seed)
    boot=rng.choice(delta,(10000,len(delta)),replace=True).mean(axis=1)
    perm=(rng.choice([-1,1],size=(19999,len(delta)))*delta).mean(axis=1)
    return dict(family=f,D=D,comparator=left,candidate=right,metric=metric,n=len(delta),gain=float(delta.mean()),ci=np.quantile(boot,[.025,.975]).tolist(),p=float((1+np.count_nonzero(perm>=delta.mean()))/(len(perm)+1)),groups_gain=int(np.count_nonzero(delta>0)))
def wilson(x,n):
    z=norm.ppf(.975);p=x/n;den=1+z*z/n;c=(p+z*z/(2*n))/den;w=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return [float(c-w),float(c+w)]
def controls():
    null=[];cal=[]
    lim=norm.ppf(1-.05/8)
    for seed in range(8004000,8004200):
        rng=np.random.default_rng(seed);noise=rng.normal(0,SIGMA,size=5);z=(noise[0]-noise[1:])/(SIGMA*np.sqrt(2));null.append(dict(seed=seed,log_assay_noise=noise.tolist(),max_abs_z=float(max(abs(z))),reject=bool(max(abs(z))>lim)))
    for seed in range(8005000,8005200):
        e=float(np.random.default_rng(seed).normal(0,SIGMA))
        cal.append(dict(seed=seed,clean_error=e,alias_error=e+math.log(1.35),clean_accept=abs(e)<=1.96*SIGMA,alias_accept=abs(e+math.log(1.35))<=1.96*SIGMA))
    n=sum(x['reject'] for x in null);c=sum(x['clean_accept'] for x in cal);a=sum(x['alias_accept'] for x in cal)
    return null,cal,dict(null_reject=n,null_n=len(null),null_wilson=wilson(n,len(null)),threshold=float(lim),clean_accept=c,alias_accept=a,cal_n=len(cal))
def identities():
    ans=[]
    for D in range(2,7):
        for b in (1.125,2.5,4,8):
            t=math.log(b)
            q=solve_ivp(lambda t,y:[4-D],(0,t),[math.log(.03)],t_eval=[t],rtol=1e-12,atol=1e-13)
            lhs=math.log(.03)-float(q.y[0,0]);rhs=(D-4)*t
            ans.append(dict(D=D,b=b,independent_numerical=lhs,canonical=rhs,error=abs(lhs-rhs)))
    marginal=[]
    for g in (.03,.1,.3):
        for b in (1.125,2.5,4,8):
            t=math.log(b);y=flow(4,'finite',g,np.array([t]),0)[0]
            target=math.log1p(g*t);actual=math.log(g)-y
            marginal.append(dict(g=g,b=b,numerical=float(actual),closed=target,error=abs(actual-target)))
    return dict(canonical=ans,marginal=marginal,max_canonical_error=max(x['error'] for x in ans),max_marginal_error=max(x['error'] for x in marginal),marginal_min=min(x['numerical'] for x in marginal))
def assess(loss,ctrl,ident):
    specs=[('G1','weak','canonical_r2_log','canonical_r4_log','mae_tension',None,.02),
           ('G1','weak','canonical_r8_log','canonical_r4_log','mae_tension',None,.02),
           ('G2','weak','canonical_r4_linear','canonical_r4_log','mae_tension',None,.02),
           ('G2','weak','canonical_r4_sqrt','canonical_r4_log','mae_tension',None,.02),
           ('G3','finite','canonical_r4_log','nonlinear_r4_log','mae_tension',None,.02),
           ('G3','finite','nonlinear_r2_log','nonlinear_r4_log','mae_tension',None,.02),
           ('G3','finite','nonlinear_r8_log','nonlinear_r4_log','mae_tension',None,.02),
           ('G4','cubic','canonical_r4_log','nonlinear_r4_log','mae_tension',None,.02),
           ('G5','finite','canonical_r4_log','nonlinear_r4_log','mae_tension',4,.02),
           ('G6','sextic','sextic_ref4_log','sextic_ref3_log','mae_tension',None,.02),
           ('G7','finite','canonical_r4_log','nonlinear_r4_log','mae_fluct',None,.001)]
    tests=[]
    for i,(gate,f,l,r,m,D,margin) in enumerate(specs):
        a=paired(loss,f,l,r,m,8057000+i,D)
        a.update(gate=gate,margin=margin);tests.append(a)
    order=sorted(range(len(tests)),key=lambda i:tests[i]['p']);last=0.
    for j,i in enumerate(order):
        last=max(last,min(1.,tests[i]['p']*(len(tests)-j)))
        tests[i]['holm_p']=last
        tests[i]['pass']=bool(last<=.05 and tests[i]['ci'][0]>tests[i]['margin'])
    gates={g:all(a['pass'] for a in tests if a['gate']==g) for g in [f'G{i}' for i in range(1,8)]}
    gates['G8']=ctrl['null_reject']/ctrl['null_n']<=.05 and ctrl['null_wilson'][1]<=.1
    gates['G9']=ctrl['clean_accept']/ctrl['cal_n']>=.9 and (1-ctrl['alias_accept']/ctrl['cal_n'])>=.95
    gates['G10']=ident['max_canonical_error']<1e-10 and ident['max_marginal_error']<1e-10 and ident['marginal_min']>0
    return gates,tests
def dev(out):
    out.mkdir(parents=True,exist_ok=True)
    groups=make_groups('DEV');dump(out/'groups.json',groups)
    fit=fit_model(groups);fit['groups_sha256']=sha(out/'groups.json');fit['protocol_sha256']=sha(PROTOCOL);fit['code_sha256']=sha(Path(__file__))
    dump(out/'fit.json',fit)
    print('DEV',len(groups),'fit',fit,flush=True)
def held(out,fitfile):
    out.mkdir(parents=True,exist_ok=True)
    fit=json.loads(fitfile.read_text());assert fit['protocol_sha256']==sha(PROTOCOL) and fit['code_sha256']==sha(Path(__file__))
    groups=make_groups('HELD');dump(out/'groups.json',groups)
    pred=predict(groups,fit);dump(out/'predictions.json',pred)
    loss=group_losses(pred);dump(out/'losses.json',loss)
    null,cal,ctrl=controls();dump(out/'controls.json',dict(null=null,cal=cal))
    ident=identities();dump(out/'identities.json',ident)
    gates,tests=assess(loss,ctrl,ident)
    dump(out/'summary.json',dict(gates=gates,tests=tests,control_summary=ctrl,identities_summary={k:v for k,v in ident.items() if k not in ('canonical','marginal')},scores=summaries(loss),groups=len(groups),predictions=len(pred),held_scales=len(groups)*4,fit_sha256=sha(fitfile),models=len(set(r['model'] for r in pred)),description='Synthetic conditional model. G10 structural; G8/G9 specific known null/calibration. No universe conclusion.'))
    print('HELD',len(groups),'gates',gates,flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('part',choices=['dev','held']);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--fit',type=Path,default=P/'dev/fit.json');args=ap.parse_args()
    (dev(args.output) if args.part=='dev' else held(args.output,args.fit))
