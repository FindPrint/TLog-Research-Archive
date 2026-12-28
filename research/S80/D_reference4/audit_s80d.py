#!/usr/bin/env python3
"""Independent reconstruction/audit of S80-D files: no monolith/pipeline imports."""
import argparse,hashlib,json,math
from pathlib import Path
from collections import defaultdict
import numpy as np
from scipy.integrate import quad,solve_ivp
from scipy.special import roots_hermite
from scipy.optimize import minimize_scalar
from scipy.stats import norm
P=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def dump(p,d):p.write_text(json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+'\n')
def audit(directory,devdir):
    groups=read(directory/'groups.json');pred=read(directory/'predictions.json')
    fit=read(devdir/'fit.json');dev=read(devdir/'groups.json');loss=read(directory/'losses.json');summ=read(directory/'summary.json')
    assert sha(devdir/'groups.json')==fit['groups_sha256']
    assert sha(devdir/'fit.json')==summ['fit_sha256']
    assert len(groups)==320 and len(dev)==160
    assert not {g['seed'] for g in groups}&{g['seed'] for g in dev}
    proto=read(P/'PROTOCOL_D.json')
    ctr=0;max_truth=max_prob=max_variance=max_true_var=max_cubic=max_fluct_primary=0.
    gdict={g['seed']:g for g in groups}
    sdict={(g['seed'],s['b']):s for g in groups for s in g['scales']}
    assert all(set(s['b'] for s in g['scales'])==set(proto['split']['HELD']['ratios']) for g in groups)
    tvals={}
    for g in groups:
        d=g['D'];lam=(6-2*d) if g['family']=='sextic' else 4-d;u=g['true_initial_g']
        if g['family']=='cubic':
            # alternate algorithm on physical g, rather than log-g DOP853 generator
            c=g['c'];times=np.log([s['b'] for s in g['scales']])
            q=solve_ivp(lambda t,y:lam*y-y*y-c*y*y*y,(0,max(times)),[u],t_eval=times,method='RK45',rtol=2e-12,atol=1e-14)
            assert q.success
            vals=q.y[0]
        else:
            vals=[u/(1+u*math.log(s['b'])) if lam==0 else u*s['b']**lam/(1+u*(s['b']**lam-1)/lam) for s in g['scales']]
        # independent seed stream rebuild all raw local assay sample fingerprints
        _,assay,fluct=[np.random.default_rng(v) for v in np.random.SeedSequence(g['seed']).spawn(3)]
        initial=math.log(u)+assay.normal(0,.02)
        assert abs(initial-g['initial_log_assay'])<1e-14;ctr+=1
        ends=assay.normal(0,.02,size=4)
        for (s,v,enoise) in zip(g['scales'],vals,ends):
            e=abs(math.log(v)-s['true_log_g']);max_truth=max(max_truth,e)
            if g['family']=='cubic':max_cubic=max(max_cubic,e)
            assert e<1e-8
            # Reproduce assay random stream against exact archived numerical state.
            assert abs(s['true_log_g']+enoise-s['assay_log_g'])<1e-14
            assert abs(initial-s['assay_log_g']-s['measured_tension'])<1e-14
            assert abs(math.log(u)-s['true_log_g']-s['true_tension'])<1e-14
            exactg=math.exp(s['true_log_g']);p=g['p'];accepted=[];n=0;props=0
            while n<8192:
                k=2*max(8192-n,256);x=fluct.standard_normal(k);z=fluct.random(k)
                q=x[z<np.exp(-exactg*x**p/p)][:8192-n]
                if len(q):accepted.append(q);n+=len(q)
                props+=k
            w=np.concatenate(accepted);digest=hashlib.sha256(np.ascontiguousarray(w,dtype='<f8').tobytes()).hexdigest()
            assert digest==s['fluctuation']['sample_sha256']
            assert props==s['fluctuation']['generated_proposals']
            z=w*w
            assert abs(z.mean()-s['fluctuation']['mean'])<1e-14 and abs(z.std(ddof=1)/np.sqrt(8192)-s['fluctuation']['se'])<1e-14
            ctr+=7
    # OLS weak reference and independently minimized finite coefficients (tolerant).
    weak=[g for g in dev if g['family']=='weak'];nume=deno=0.
    for g in weak:
        for s in g['scales']:
            t=math.log(s['b']);nume+=t*(g['D']*t-s['measured_tension']);deno+=t*t
    assert abs(nume/deno-fit['canonical_free_r'])<1e-13;ctr+=1
    def scale(b,kind):
        return math.log(b) if kind=='log' else (b-1 if kind=='linear' else 2*(math.sqrt(b)-1))
    def tension(g,b,name):
        D=g['D'];t=math.log(b)
        if name=='zero':return 0.
        if name=='canonical_free_log':return (D-fit['canonical_free_r'])*t
        parts=name.split('_');r=int(parts[1][3:] if parts[1].startswith('ref') else parts[1][1:])
        s=scale(b,parts[2])
        if parts[0]=='sextic':return 2*(D-r)*s
        if parts[0]=='canonical':return (D-r)*s
        l=r-D
        x=math.exp(g['initial_log_assay'])
        a=fit['nonlinear'][f'r{r}_{parts[2]}']['a']
        fac=s if l==0 else math.expm1(l*s)/l
        return (D-r)*s+math.log1p(a*x*fac)
    def variance_exact(g,p):
        # All g >0 mapped to scaled quadrature; no Gauss–Hermite nodes assumed.
        q=min(1.,g**(-1/p))
        wg=g*q**p/p
        def f(z):return math.exp(-.5*q*q*z*z-wg*z**p)
        return q*q*quad(lambda z:z*z*f(z),0,np.inf,epsabs=1e-11,epsrel=1e-11)[0]/quad(f,0,np.inf,epsabs=1e-11,epsrel=1e-11)[0]
    # Independently audit all prediction values and stored approximated vs true observable.
    all_err=defaultdict(list);mset=set()
    for x in pred:
        g=gdict[x['seed']];s=sdict[x['seed'],x['b']];k=x['model'];mset.add(k)
        T=tension(g,x['b'],k)
        max_prob=max(max_prob,abs(T-x['pred_tension']))
        assert abs(T-x['pred_tension'])<1e-11
        assert x['true_tension']==s['true_tension'] and x['target_tension']==s['measured_tension'] and x['target_fluctuation']==s['fluctuation']['mean']
        v=math.exp(g['initial_log_assay']-T);exact=variance_exact(v,g['p']);e=abs(exact-x['pred_fluctuation'])
        max_variance=max(max_variance,e)
        if g['family']=='finite' and k in ('canonical_r4_log','nonlinear_r4_log'):max_fluct_primary=max(max_fluct_primary,e)
        assert e<.002 # explicit bound on approximation, not a tolerance of predictions
        if (g['seed'],x['b']) not in tvals:
            truth=variance_exact(math.exp(s['true_log_g']),g['p']);et=abs(truth-s['exact_local_variance']);max_true_var=max(max_true_var,et)
            assert et<.002
            tvals[g['seed'],x['b']]=truth
        terms=[abs(x['pred_tension']-x['target_tension']),abs(x['pred_tension']-x['true_tension']),abs(x['pred_fluctuation']-x['target_fluctuation']),abs(x['pred_fluctuation']-x['true_fluctuation'])]
        all_err[(g['seed'],k)].append(terms)
        ctr+=5
    assert len(pred)==len(groups)*4*len(mset)==summ['predictions'];ctr+=1
    losses={}
    for x in loss:
        a=np.mean(all_err[x['seed'],x['model']],axis=0)
        for expected,name in zip(a,['mae_tension','mae_true_tension','mae_fluct','mae_true_fluct']):
            assert abs(expected-x[name])<1e-13;ctr+=1
        losses[x['seed'],x['model']]=x
    for x in summ['scores']:
        a=[y for y in loss if y['family']==x['family'] and (x['D']=='all' or y['D']==x['D']) and y['model']==x['model']]
        assert len(a)==x['n_groups']
        for name in ['mae_tension','mae_true_tension','mae_fluct','mae_true_fluct']:
            assert abs(np.mean([y[name] for y in a])-x[name])<1e-13;ctr+=1
    ps=[]
    for i,t in enumerate(summ['tests']):
        a=[g for g in groups if g['family']==t['family'] and (t['D'] is None or g['D']==t['D'])]
        d=np.array([losses[g['seed'],t['comparator']][t['metric']]-losses[g['seed'],t['candidate']][t['metric']] for g in sorted(a,key=lambda g:g['seed'])])
        rng=np.random.default_rng(8057000+i)
        boot=rng.choice(d,(10000,len(d)),replace=True).mean(axis=1)
        perm=(rng.choice([-1,1],size=(19999,len(d)))*d).mean(axis=1)
        p=(1+np.count_nonzero(perm>=d.mean()))/20000
        assert np.allclose(np.quantile(boot,[.025,.975]),t['ci'],rtol=0,atol=1e-14)
        assert abs(d.mean()-t['gain'])<1e-14 and p==t['p'] and len(d)==t['n']
        ps.append(p);ctr+=4
    for i,t in enumerate(summ['tests']):
        # independent Holm step: maximum adjusted p of positions at or below observed p
        vals=sorted(ps);rank=vals.index(t['p']);adj=max(min(1,(len(ps)-j)*vals[j]) for j in range(rank+1))
        assert abs(adj-t['holm_p'])<1e-14
        assert bool(adj<=.05 and t['ci'][0]>t['margin'])==t['pass'];ctr+=2
    for g in range(1,8):
        assert summ['gates'][f'G{g}']==all(t['pass'] for t in summ['tests'] if t['gate']==f'G{g}');ctr+=1
    co=read(directory/'controls.json')
    nr=sum(x['reject'] for x in co['null']);cr=sum(x['clean_accept'] for x in co['cal']);ar=sum(x['alias_accept'] for x in co['cal'])
    assert (nr,cr,ar)==(summ['control_summary']['null_reject'],summ['control_summary']['clean_accept'],summ['control_summary']['alias_accept'])
    ctr+=3
    zz=norm.ppf(1-.05/8)
    for a in co['null']:
        expected=np.max(np.abs(np.subtract(a['log_assay_noise'][0],a['log_assay_noise'][1:])))/(.02*math.sqrt(2))
        assert abs(expected-a['max_abs_z'])<1e-13 and bool(expected>zz)==a['reject'];ctr+=2
    for a in co['cal']:
        assert abs(a['alias_error']-a['clean_error']-math.log(1.35))<1e-14
        assert (abs(a['clean_error'])<=1.96*.02)==a['clean_accept'] and (abs(a['alias_error'])<=1.96*.02)==a['alias_accept'];ctr+=3
    ident=read(directory/'identities.json')
    for a in ident['canonical']:
        assert abs((a['D']-4)*math.log(a['b'])-a['independent_numerical'])<1e-10;ctr+=1
    for a in ident['marginal']:
        assert abs(math.log1p(a['g']*math.log(a['b']))-a['numerical'])<1e-10 and a['numerical']>0;ctr+=1
    return dict(checks=ctr,independent_groups=len(groups),predictions=len(pred),max_independent_truth_log_delta=max_truth,max_cubic_log_delta=max_cubic,max_prediction_tension_delta=max_prob,maximum_local_variance_quadrature_approximation_error=max_variance,maximum_truth_variance_approximation_error=max_true_var,maximum_primary_fluctuation_approximation_error=max_fluct_primary,all_passed=True,scope='Includes every frozen coupling/response prediction, all 8192 accepted local assay draws regenerated per group-scale hash, OLS reference, numerical truth via alternate ODE/closed equation, all score and gate calculations. Scalar checks are not physical groups. Observable approximation error assessed independently, not used to alter gates.')
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--held',type=Path,default=P/'held');ap.add_argument('--dev',type=Path,default=P/'dev');ap.add_argument('--output',type=Path,default=P/'audit.json');args=ap.parse_args()
    a=audit(args.held,args.dev);dump(args.output,a);print(a)
