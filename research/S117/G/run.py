#!/usr/bin/env python3
"""Synthetic exact structural alias witnesses and randomized finite-sample checks."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
import argparse,hashlib,json,math
from pathlib import Path
from collections import defaultdict
import numpy as np
from scipy.stats import beta,t
SEED=1170701
R=256
RHOS=(.2,.5,.8)
NS=(64,256,1024)
def ci_freq(k,n):
    return [0. if k==0 else float(beta.ppf(.025,k,n-k+1)),1. if k==n else float(beta.ppf(.975,k+1,n-k))]
def ols(y,*xs):
    n=len(y);A=np.column_stack([np.ones(n),*xs]);p=A.shape[1];b=np.linalg.lstsq(A,y,rcond=None)[0]; e=y-A@b
    se=np.sqrt(np.linalg.inv(A.T@A)[1,1]*(e@e)/(n-p));h=float(t.ppf(.975,n-p)*se)
    return float(b[1]),h
def rand(y,z):
    a=y[z];b=y[~z]
    if min(len(a),len(b))<2: raise ValueError('randomization support insufficient')
    v1=a.var(ddof=1)/len(a);v0=b.var(ddof=1)/len(b)
    df=(v1+v0)**2/(v1*v1/(len(a)-1)+v0*v0/(len(b)-1))
    h=float(t.ppf(.975,df)*np.sqrt(v1+v0)/2)
    return float((a.mean()-b.mean())/2),h
def record(out,name,est,half,true):
    out[name].append((est,half,true))
def aggregate(a):
    est,rad,true=np.asarray(a).T
    e=est-true;covered=np.abs(e)<=rad;zero=np.abs(est)>rad
    k=int(covered.sum());b=int(zero.sum());n=len(a)
    return dict(n=n,truth=float(true[0]),mean_estimate=float(est.mean()),bias=float(e.mean()),rmse=float(np.sqrt(np.mean(e*e))),
                coverage_count=k,coverage95=k/n,coverage_MC_exact95=ci_freq(k,n),
                excludes_zero_count=b,excludes_zero=b/n,excludes_zero_MC_exact95=ci_freq(b,n))
def main():
    rng=np.random.default_rng(SEED);result={};maxerr=defaultdict(float);checks=Counter()
    for rho,n in itertools.product(RHOS,NS):
        out=defaultdict(list)
        for rep in range(R):
            X,V,W,E,Z,Q = rng.standard_normal((6,n))
            s=np.sqrt(1-rho**2);Y=rho*X+s*V
            # reverse: independent residual U' and Y
            Ur=(X-rho*Y)/s;Xr=rho*Y+s*Ur
            # common-cause residual construction via Gaussian conditional law.
            L=np.sqrt(rho)/(1+rho)*(X+Y)+np.sqrt((1-rho)/(1+rho))*W
            Ex=(X-np.sqrt(rho)*L)/np.sqrt(1-rho)
            Ey=(Y-np.sqrt(rho)*L)/np.sqrt(1-rho)
            Xh=np.sqrt(rho)*L+np.sqrt(1-rho)*Ex
            Yh=np.sqrt(rho)*L+np.sqrt(1-rho)*Ey
            er=max(np.max(abs(Xr-X)),np.max(abs(Xh-X)),np.max(abs(Yh-Y)))
            assert er<1e-12;maxerr['gaussian_observational_alias']=max(maxerr['gaussian_observational_alias'],float(er));checks['gaussian_arrays']+=1
            b,h=ols(Y,X)
            for name,true in [('direct',rho),('reverse',0.),('hidden',0.)]:record(out,'obs_as_causal_'+name,b,h,true)
            assign=rng.random(n)<.5; a=np.where(assign,1.,-1.)
            # Independent assignment and unchanged structural disturbances.
            yd=rho*a+s*V;yr=Y;yh=Yh
            for name,yy,true in [('direct',yd,rho),('reverse',yr,0.),('hidden',yh,0.)]:
                b,h=rand(yy,assign);record(out,'randomized_'+name,b,h,true)
            paird=((rho+s*V)-(-rho+s*V))/2
            assert np.max(abs(paird-rho))<1e-12
            assert np.array_equal(yr,Y) and np.array_equal(yh,Yh)
            checks['paired_direct_reverse_hidden']+=1
            maxerr['paired_effect']=max(maxerr['paired_effect'],float(np.max(abs(paird-rho))))
            # Physical vs measurement-only response. Identical observations, and even identical observed do(X).
            Op=rho*X+V;Oi=V+rho*X
            assert np.array_equal(Op,Oi);checks['measurement_observational_alias']+=1
            yp=rho*a+V;yi=V;op=yp;oi=yi+rho*a
            assert np.array_equal(op,oi);checks['measurement_intervention_observed_alias']+=1
            for name,yy,true in [('physical_observed',op,rho),('instrument_observed',oi,rho),('physical_latent',yp,rho),('instrument_latent',yi,0.)]:
                b,h=rand(yy,assign);record(out,'randomized_'+name,b,h,true)
            # Recalibration gain -> 0: measurement model loses X slope; physical model unaffected.
            dp=Op-Op;di=Oi-V
            assert np.max(abs(di-rho*X))<1e-12 and np.count_nonzero(dp)==0;checks['sensor_pair']+=1
            b,h=ols(di,X);record(out,'sensor_recalibration_removed_slope_instrument',b,h,rho)
            b,h=ols(dp,X);record(out,'sensor_recalibration_removed_slope_physical',b,h,0.)
            # Collider and negative control. M is a common effect, not confounder.
            M=X+Z+E
            b,h=ols(Z,X);record(out,'negative_control_unconditional',b,h,0.)
            b,h=ols(Z,X,M);record(out,'collider_conditional_as_causal',b,h,0.)
            b,h=rand(Z,assign);record(out,'collider_randomized',b,h,0.)
            # Mediation: total effect differs from controlled direct effect.
            Med=rho*X+E;Ym=.75*Med+.2*X+Q
            b,h=ols(Ym,X);record(out,'mediation_observational_total',b,h,.2+.75*rho)
            b,h=ols(Ym,X,Med);record(out,'mediation_conditioned_direct',b,h,.2)
            record(out,'mediation_conditioned_misread_as_total',b,h,.2+.75*rho)
            ytotal=.75*(rho*a+E)+.2*a+Q
            ycontrolled=.75*.5+.2*a+Q
            for name,yy,true in [('mediation_total',ytotal,.2+.75*rho),('mediation_controlled_direct',ycontrolled,.2)]:
                b,h=rand(yy,assign);record(out,'randomized_'+name,b,h,true)
        result[f'rho={rho},n={n}']={k:aggregate(v) for k,v in sorted(out.items())}
    return {'seed':SEED,'repetitions_per_cell':R,'cells':len(result),'world_repetitions':len(result)*R,
            'observational_alias_exact_checks':dict(checks),'max_absolute_identity_error':dict(maxerr),
            'collider_population_coefficient_given_M':-.5,
            'results':result,'scope':'synthetic conditional SCM causal effects only; no real-data causality or instrument identification'}
from collections import Counter
import itertools
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args()
    Path(a.output).write_text(json.dumps(main(),sort_keys=True,indent=2,allow_nan=False)+'\n')
