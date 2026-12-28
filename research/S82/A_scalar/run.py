"""S82-A. Synthetic scalar-flow calibration; not a physical experiment."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import argparse
import hashlib
import json
import math
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares, minimize_scalar

R=Path(__file__).resolve().parent
TRUTH={'F4':(.82,4.,.40),'F335':(.77,3.35,.32)}
REFS=[2,3,4,5,8]
BOUNDS=(1.5,6.2)


def dump(obj, p):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,sort_keys=True,allow_nan=False,indent=2)+'\n')


def read(p): return json.loads(Path(p).read_text())


def verify_manifest(p):
    for ln in Path(p).read_text().splitlines():
        sha,name=ln.split(maxsplit=1)
        f=Path(p).parent/name.strip('* ')
        if hashlib.sha256(f.read_bytes()).hexdigest()!=sha:
            raise ValueError('invalid manifest entry '+name)


def closed(ell,u0,D,c,dc,a):
    k=c*(dc-D)
    ell=np.asarray(ell,dtype=float)
    z=k*ell
    if np.max(np.abs(z))>300: raise ValueError('numerical contract')
    q=np.zeros_like(z)
    np.divide(-np.expm1(-z),k,out=q,where=np.abs(k)>1e-12)
    q=np.where(np.abs(k)>1e-12,q,ell)
    return -np.log(np.exp(-z)/u0+a*q)


def generate(part):
    seeds={'DEV':830211,'CAL':830212,'HELD':830213}
    rng=np.random.default_rng(seeds[part]); out=[]
    if part=='DEV':
        dims=[2.4,3.2,4.4,5.2]; rep=12; u_range=[.08,.40]; ell=[.25,.52,.92,1.40,1.80,2.20]; fam=list(TRUTH)
    elif part=='CAL':
        dims=[2.7,3.6,4.6,4.9]; rep=12; u_range=[.09,.38]; ell=[.22,.49,.85,1.26,1.62,2.00]; fam=list(TRUTH)
    else:
        dims=[2.55,3.,3.8,4.1,4.7,5.05]; rep=16; u_range=[.07,.42]; ell=[.16,.39,.74,1.14,1.48,2.00]; fam=list(TRUTH)+['F_CUBIC','F_MULTI','F_NULL']
    specs=[(f,dims,rep,u_range,False) for f in fam]
    if part=='HELD': specs += [(f,[1.9,5.7],12,[.06,.45],True) for f in TRUTH]
    for family,ds,reps,urange,extra in specs:
        c,dc,a=TRUTH.get(family,TRUTH['F4'])
        for d in ds:
            for i in range(reps):
                u0=float(rng.uniform(*urange)); v0=float(rng.uniform(.08,.40))
                def rhs(t,z):
                    u,v=np.exp(np.clip(z,-100,100))
                    if family=='F_NULL': return [0.,0.]
                    beta=c*(dc-d)-a*u
                    if family=='F_CUBIC': beta-=.85*u**2
                    if family=='F_MULTI': beta-=1.1*v
                    return [beta,.58-.55*v-.42*u] if family=='F_MULTI' else [beta,0.]
                sol=solve_ivp(rhs,[0,ell[-1]],np.log([u0,v0]),t_eval=ell,method='DOP853',rtol=1e-11,atol=1e-12)
                if not sol.success: raise RuntimeError(sol.message)
                utrue=sol.y[0]
                anchor=np.log(u0)+rng.normal(0,.018,2)
                obs=utrue+rng.normal(0,.018,6)
                out.append(dict(group_id=f'{part}_{family}_{"EXTRA" if extra else "IN"}_{d:g}_{i:02d}',family=family,extra=extra,D=d,u0_true=u0,v0_true=v0,ell=ell,log_u_true=utrue.tolist(),log_u_obs=obs.tolist(),log_anchor=anchor.tolist(),u0_obs=float(np.exp(anchor.mean()))))
    return out


def validate(groups):
    D=np.asarray([g['D'] for g in groups],float)
    if len(groups)<6 or len(np.unique(D))<3:
        raise ValueError('NON_IDENTIFIABLE: at least three declared dimension levels')
    for g in groups:
        ell=np.asarray(g['ell'],float); y=np.asarray(g['log_u_obs'],float)
        if not (np.isfinite(g['D']) and np.isfinite(g['u0_obs']) and g['u0_obs']>0 and ell.ndim==1 and len(ell)>=3 and ell.shape==y.shape and np.all(np.isfinite(ell)) and np.all(ell>0) and np.all(np.diff(ell)>0) and np.all(np.isfinite(y))):
            raise ValueError('NON_ESTIMABLE: data or scale')


def fit(groups,ref=None,linear=False):
    validate(groups)
    d=np.asarray([g['D'] for g in groups],float)[:,None]; u0=np.asarray([g['u0_obs'] for g in groups])[:,None]
    x=np.asarray([g['ell'] for g in groups]); y=np.asarray([g['log_u_obs'] for g in groups]); norm=np.sqrt(x.shape[1])
    if linear:
        bounds=([.02,1.5],[3,7]); ini=[.8,3.7]
        unpack=lambda p:(float(p[0]),float(p[1]),0.)
    elif ref is None:
        bounds=([.02,1.5,0],[3,7,4]); ini=[.8,3.7,.3]
        unpack=lambda p:tuple(float(v) for v in p)
    else:
        bounds=([.02,0],[3,4]); ini=[.8,.3]
        unpack=lambda p:(float(p[0]),float(ref),float(p[1]))
    def residual(p): return ((closed(x,u0,d,*unpack(p))-y)/norm).ravel()
    opt=least_squares(residual,ini,bounds=bounds,ftol=1e-11,xtol=1e-11,gtol=1e-11)
    sv=np.linalg.svd(opt.jac,compute_uv=False)
    condition=float(sv[0]/sv[-1]) if sv[-1]>0 else None
    valid=bool(opt.success and not np.any(opt.active_mask) and condition is not None and condition<1e5)
    return dict(theta=list(unpack(opt.x)),success=bool(opt.success),valid=valid,active_bounds=opt.active_mask.tolist(),condition=condition,rss=float(np.sum(opt.fun**2)))


def forward(g,theta):
    y=np.asarray(g['log_u_obs']); return float(np.mean(np.abs(closed(g['ell'],g['u0_obs'],g['D'],*theta)-y)))


def inverse(g,theta):
    # D not read anywhere here. Fit prefix; evaluate future residual on the remaining scales.
    x=np.asarray(g['ell']); y=np.asarray(g['log_u_obs']); u0=g['u0_obs']
    def loss(D): return float(np.mean((closed(x[:4],u0,D,*theta)-y[:4])**2))
    opt=minimize_scalar(loss,bounds=BOUNDS,method='bounded',options={'xatol':1e-11})
    Dhat=float(opt.x)
    pred=closed(x,u0,Dhat,*theta)
    outlier=float(np.max(np.abs(pred[4:]-y[4:])))
    return dict(D_hat=Dhat,inverse_valid=bool(opt.success and min(Dhat-BOUNDS[0],BOUNDS[1]-Dhat)>1e-5),future_residual=outlier,future_mae=float(np.mean(np.abs(pred[4:]-y[4:]))),prediction=pred.tolist())


def q_conformal(v,p=.95):
    q=int(math.ceil(p*(len(v)+1)))
    if q>len(v): raise ValueError('insufficient groups')
    return float(np.sort(v)[q-1])


def get_models(groups):
    m={'free':fit(groups)}
    m.update({f'r{r}':fit(groups,r) for r in REFS})
    m['linear']=fit(groups,linear=True)
    return m


def calibration(out):
    dev=generate('DEV'); cal=generate('CAL'); dump(dev,out/'dev_groups.json'); dump(cal,out/'cal_groups.json')
    results={}
    for k,f in enumerate(TRUTH):
        g=[h for h in dev if h['family']==f]; tc=[h for h in cal if h['family']==f]
        models=get_models(g); theta=models['free']['theta']; rng=np.random.default_rng(830214+k)
        strata=[[v for v in g if v['D']==d] for d in sorted(set(v['D'] for v in g))]
        boots=[]; invalid=0
        for i in range(199):
            sample=[s[int(j)] for s in strata for j in rng.integers(len(s),size=len(s))]
            fitb=fit(sample)
            if fitb['valid']: boots.append(fitb['theta'])
            else: invalid+=1
        ci=np.quantile(boots,[.025,.975],axis=0).tolist() if boots else None
        v=[dict(group_id=h['group_id'],D=h['D'],**inverse(h,theta)) for h in tc]
        radii=[abs(t['D_hat']-t['D']) for t in v]; residuals=[t['future_residual'] for t in v]
        support=[min(x['D'] for x in g),max(x['D'] for x in g)]; u_range=[min(x['u0_obs'] for x in g)*.9,max(x['u0_obs'] for x in g)*1.1]
        dev_scores={m:float(np.mean([forward(h,model['theta']) for h in g])) for m,model in models.items()}
        incorrect=[f'r{r}' for r in REFS if abs(r-TRUTH[f][1])>1e-12]
        rival=min(incorrect,key=lambda name:dev_scores[name])
        results[f]=dict(models=models,bootstrap_valid=len(boots),bootstrap_invalid=invalid,bootstrap_samples=boots,ci95=ci,cal_predictions=v,radius_D=q_conformal(radii),radius_residual=q_conformal(residuals),support_D=support,support_u0=u_range,dev_scores=dev_scores,dev_rival_incorrect=rival)
    dump(results,out/'fit.json')
    print('DEV/CAL complete; awaiting frozen fit manifest and authorization')


def signed_compare(v,seed):
    v=np.asarray(v); rng=np.random.default_rng(seed); n=len(v)
    boot=v[rng.integers(n,size=(10000,n))].mean(axis=1)
    signs=rng.choice([-1.,1.],size=(19999,n)); vals=(signs*v).mean(axis=1)
    return dict(gain=float(v.mean()),CI95=np.quantile(boot,[.025,.975]).tolist(),p=float((1+np.sum(vals>=v.mean()))/20000))


def holm(p):
    order=np.argsort(p); adjusted=np.zeros(len(p)); prev=0.
    for i,j in enumerate(order):
        prev=max(prev,min(1.,(len(p)-i)*p[j])); adjusted[j]=prev
    return adjusted.tolist()


def collect_held(out,fitpath):
    fits=read(fitpath); held=generate('HELD'); dump(held,out/'held_groups.json'); rows=[]
    for g in held:
        f=g['family']; ff=f if f in TRUTH else 'F4'; co=fits[ff]; mod=co['models']; inv=inverse(g,mod['free']['theta']); d=inv['D_hat']; u=g['u0_obs']; r=co['radius_D']; low,high=co['support_D']; loU,hiU=co['support_u0']
        d_ok=low<=d<=high; u_ok=loU<=u<=hiU; pred_ok=inv['future_residual']<=co['radius_residual']; interval_in_support=low<=d-r and d+r<=high
        x=np.asarray(g['ell']); y=np.asarray(g['log_u_obs']); log0=np.log(u)
        # Per-group local slope estimates only from prefix for prospective comparator.
        k=float(np.dot(x[:4],y[:4]-log0)/np.dot(x[:4],x[:4])); slope_err=float(np.mean(np.abs(log0+k*x[4:]-y[4:])))
        constant_err=float(np.mean(np.abs(log0-y[4:])))
        scores={m:forward(g,model['theta']) for m,model in mod.items()}
        rows.append(dict(group_id=g['group_id'],family=f,D=g['D'],extra=g['extra'],fit_family=ff,**inv,interval_D=[d-r,d+r],covered=abs(d-g['D'])<=r,within_D=d_ok,within_u0=u_ok,prediction_qualified=pred_ok,interval_in_support=interval_in_support,admissible=bool(inv['inverse_valid'] and d_ok and u_ok and pred_ok),admissible_strict_D_interval=bool(inv['inverse_valid'] and interval_in_support),forward_scores=scores,future_mae_local_linear=slope_err,future_mae_constant=constant_err,known_contract=bool(f in TRUTH and not g['extra'])))
    dump(rows,out/'predictions.json')
    summaries={}; comparisons={}; g1=[];g2=[];g4=[];g5=[]
    def summarize(rs):
        return dict(n=len(rs),D_MAE=float(np.mean([abs(t['D_hat']-t['D']) for t in rs])),coverage=float(np.mean([t['covered'] for t in rs])),admissibility=float(np.mean([t['admissible'] for t in rs])),prediction_qualified=float(np.mean([t['prediction_qualified'] for t in rs])),within_D=float(np.mean([t['within_D'] for t in rs])),within_u0=float(np.mean([t['within_u0'] for t in rs])),within_strict_D_interval=float(np.mean([t['admissible_strict_D_interval'] for t in rs])),forward_MAE={m:float(np.mean([t['forward_scores'][m] for t in rs])) for m in rs[0]['forward_scores']},future_MAE={m:float(np.mean([t[m] for t in rs])) for m in ['future_mae','future_mae_local_linear','future_mae_constant']})
    for i,f in enumerate(TRUTH):
        rs=[t for t in rows if t['family']==f and not t['extra']]; es=[t for t in rows if t['family']==f and t['extra']]; co=fits[f]; c0=summarize(rs); ce=summarize(es); summaries[f]=c0;summaries[f+'_EXTRA']=ce
        ci=co['ci95']; dc=co['models']['free']['theta'][1]; truth=TRUTH[f][1]
        g1.append(bool(abs(dc-truth)<=.12 and ci[0][1]<=truth<=ci[1][1] and ci[1][1]-ci[0][1]<=.35 and co['bootstrap_valid']/199>=.95 and co['models']['free']['valid']))
        g2.append(bool(c0['D_MAE']<=.1 and c0['coverage']>=.90 and c0['admissibility']>=.8))
        rival=co['dev_rival_incorrect']; comparisons[f]=dict(rival=rival,**signed_compare([t['forward_scores'][rival]-t['forward_scores']['free'] for t in rs],830216+i))
        g5.append(not any(t['admissible_strict_D_interval'] for t in es))
    adj=holm([comparisons[f]['p'] for f in TRUTH]);g3=[]
    for f,p in zip(TRUTH,adj):
        v=comparisons[f];v['p_holm']=p; g3.append(v['gain']>=.02 and v['CI95'][0]>0 and p<=.05)
    for f in ['F_CUBIC','F_MULTI','F_NULL']:
        c=summarize([t for t in rows if t['family']==f]); summaries[f]=c;g4.append(1-c['admissibility']>=.8)
    checks=selftest(); gates=dict(G1=all(g1),G2=all(g2),G3=all(g3),G4=all(g4),G5=all(g5),G6=checks['all_passed'])
    dump(dict(groups=len(rows),summary=summaries,comparisons=comparisons,gates=gates,details=dict(G1=g1,G2=g2,G3=g3,G4=g4,G5=g5,G6=checks)),out/'summary.json'); print(json.dumps(gates))


def selftest():
    x=np.log([1.13,1.4,2.3,4.8]); th=.77,3.35,.32; D=3.; u0=.19
    checks={}
    checks['alias_shift']=bool(np.max(np.abs(closed(x,u0,D,*th)-closed(x,u0,D+5,th[0],th[1]+5,th[2])))<1e-13)
    # c(dc-D) fixed at same one D.
    c2=1.55; r2=D+th[0]*(th[1]-D)/c2
    checks['alias_fixed_D']=bool(np.max(np.abs(closed(x,u0,D,*th)-closed(x,u0,D,c2,r2,th[2])))<1e-13)
    z=closed(x,u0,th[1],*th); checks['marginal']=bool(np.max(np.abs(z-(-np.log(1/u0+th[2]*x))))<1e-13 and z[-1]<np.log(u0))
    checks['units']=bool(np.max(np.abs(closed(x,u0*23,D,th[0],th[1],th[2]/23)-closed(x,u0,D,*th)-np.log(23)))<1e-12)
    checks['fixed_D_refused']=False
    g=dict(D=D,u0_obs=u0,ell=x.tolist(),log_u_obs=closed(x,u0,D,*th).tolist())
    try: fit([g]*10)
    except ValueError: checks['fixed_D_refused']=True
    checks['invalid_refused']=False
    try: fit([{**g,'D':d,'u0_obs':-1.} for d in range(2,8)])
    except ValueError: checks['invalid_refused']=True
    checks['inverse_units_and_truth']=False
    x6=np.log([1.13,1.4,1.8,2.3,3.2,4.8]); y=closed(x6,u0,D,*th)
    g1=dict(u0_obs=u0,ell=x6.tolist(),log_u_obs=y.tolist());g2=dict(u0_obs=u0*23,ell=x6.tolist(),log_u_obs=(y+np.log(23)).tolist())
    d1=inverse(g1,th)['D_hat'];d2=inverse(g2,(th[0],th[1],th[2]/23))['D_hat']
    checks['inverse_units_and_truth']=abs(d1-d2)<1e-7 and abs(d1-D)<1e-7
    maxerr=0.
    for d in [1.9,3.35,5.8]:
        for u in [.04,.3,.8]:
            sol=solve_ivp(lambda t,z:th[0]*(th[1]-d)-th[2]*np.exp(z),[0,x[-1]],[np.log(u)],rtol=1e-11,atol=1e-12,t_eval=x,method='DOP853')
            maxerr=max(maxerr,float(np.max(np.abs(sol.y[0]-closed(x,u,d,*th)))))
    checks['ode']=maxerr<1e-9
    return {'all_passed':all(checks.values()), 'checks':checks, 'max_ODE_discrepancy':maxerr}


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('phase',choices=['selftest','dev','held']); p.add_argument('--out',type=Path); p.add_argument('--fit',type=Path); p.add_argument('--permit'); args=p.parse_args()
    verify_manifest(R/'PRE_DEV.sha256')
    if args.phase=='selftest': print(json.dumps(selftest())); return
    if not args.out: p.error('--out required')
    if args.out.exists(): p.error('output exists; use a fresh directory')
    if args.phase=='dev': calibration(args.out)
    else:
        if args.permit!='REMOTE_PREHELD_EXACT_READBACK_GO': p.error('HELD authorization required')
        verify_manifest(R/'PRE_HELD.sha256')
        chosen=args.fit or R/'dev/fit.json'
        if hashlib.sha256(chosen.read_bytes()).hexdigest()!=hashlib.sha256((R/'dev/fit.json').read_bytes()).hexdigest(): p.error('fit differs from sealed fit')
        collect_held(args.out,chosen)

if __name__=='__main__': main()
