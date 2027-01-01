#!/usr/bin/env python3
"""S116-B conditional moment comparison. No empirical dimensional certification."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
import argparse,itertools,json,math,platform
from functools import lru_cache
from pathlib import Path
import numpy as np
import scipy
from scipy.integrate import quad
from scipy.linalg import expm
from scipy.special import logsumexp
from numpy.polynomial.legendre import leggauss

DIMS=range(1,11)
A=(.5,1.,1.5,2.)
PS=(0,1,2)
TS=(1.,4.,16.,64.,256.,1024.)
LAM=(.0001,.01,.1)
WS=(2.,16.,256.,4096.)
LS=(16,64,256)
LTS=TS+(4096.,16384.,65536.)
LN2=math.log(2)
checks=0
def verify(cond, desc):
    global checks
    checks+=1
    if not cond:
        raise AssertionError(desc)
@lru_cache(maxsize=256)
def nodes(lo,hi,n):
    x,w=leggauss(n)
    return lo+(hi-lo)*(x+1)/2, w*(hi-lo)/2
def log_integral(B,r,lo,hi,n=128,extra=None):
    # logarithmic x=ln t: moment = ∫ exp(B*x-r*exp(x)) dx
    x,w=nodes(math.log(lo),math.log(hi),n)
    y=B*x-r*np.exp(x)
    if extra is not None:
        y=y+extra(x)
    return float(logsumexp(y,b=w))
def analytic_J(B,W):
    return math.log(W) if B==0 else math.expm1(B*math.log(W))/B
def horizon():
    rows=[]
    maxerr=0.
    near=0
    n=0
    for d,a,p,W,r in itertools.product(DIMS,A,PS,WS,(0.,.0001,.01,.1)):
        B=p+1-d/a
        j=analytic_J(B,W)
        # adaptive reference, rescaled by maximum exponent on the interval.
        upper=math.log(W)
        peak=max(0.,min(upper,math.log(B/r))) if B>0 and r>0 else (upper if B>0 else 0.)
        s=B*peak-r*math.exp(peak)
        iref=quad(lambda x:math.exp(B*x-r*math.exp(x)-s),0,upper,epsabs=3e-12,epsrel=3e-12,limit=200)[0]
        lref=math.log(iref)+s
        actual=log_integral(B,r,1.,W)
        err=abs(actual-lref)
        maxerr=max(maxerr,err)
        verify(err<1e-8,('horizon',d,a,p,W,r,err))
        log_j=math.log(j)
        verify(log_j-r*W-1e-10<=actual<=log_j-r+1e-10,('horizon bounds',B,W,r))
        if r==0:
            verify(abs(actual-log_j)<1e-8,('finite horizon',B,W))
        elif r*W<=.1:
            n+=1
            near+=int(abs(math.expm1(actual-log_j))<=.1)
        rows.append((d,a,p,W,r,actual,log_j))
    return {'horizon_cases':len(rows),'max_log_quadrature_error':maxerr,'small_rW_count':n,'small_rW_within_10pct':near,'rows':rows}

def log_band(B,r,T,n=64):
    # Factor out a large r*T to keep adaptive comparators stable.
    return log_integral(B,r,T,2*T,n=n)
def band_slope(B,lambda_,T):
    # At very large λT the integrand sharply concentrates near left bound;
    # adaptive rescaled quadrature avoids inaccurate fixed-node quadrature.
    def one(t):
        rt=lambda_*t
        hi=LN2
        # y=ln(t'/t)
        cand=[0.,hi]
        if rt>0 and B>0: cand.append(max(0.,min(hi,math.log(B/rt))))
        s=max(cand,key=lambda y:B*y-rt*math.exp(y))
        offset=B*s-rt*math.exp(s)
        val=quad(lambda y:math.exp(B*y-rt*math.exp(y)-offset),0,hi,epsabs=1e-13,epsrel=1e-12,limit=300)[0]
        return B*math.log(t)+offset+math.log(val)
    return (one(2*T)-one(T))/LN2

def bands():
    rows=[]; raw_wrong=0; raw_false_finite=0; raw_corrected_maxerr=0.; cover=0; uncertain=0; decis=0; worst_bound_gap=0.
    marginal_raw_wrong=0; false_certain=0; all_count=0
    for d,a,p,T,lam in itertools.product(DIMS,A,PS,TS,LAM):
        B=p+1-d/a
        bruto=band_slope(B,lam,T)
        lo=B-2*lam*T/LN2
        hi=B-lam*T/LN2
        verify(lo-1e-9<=bruto<=hi+1e-9,('raw bounds',d,a,p,T,lam,bruto,lo,hi))
        Bc=(log_band(B,0.,2*T)-log_band(B,0.,T))/LN2
        er=abs(Bc-B)
        raw_corrected_maxerr=max(raw_corrected_maxerr,er)
        verify(er<1e-9,('exact-corrected',B,T,er))
        raw_wrong+=int(np.sign(bruto)!=np.sign(B))
        raw_false_finite+=int(B>0 and bruto<0)
        marginal_raw_wrong+=int(B==0 and bruto<0)
        # Declared uncertainty, not estimated from same moment ratio.
        delta=.1*lam
        for sign in (-1,1):
            ehat=band_slope(B,-sign*delta,T)
            for eps in (.01,.05):
                sensor=math.log((1+eps)/(1-eps))
                half=(2*delta*T+sensor)/LN2
                for bias in (-1,1):
                    obs=ehat+bias*sensor/LN2
                    all_count+=1
                    low,high=obs-half,obs+half
                    inside=low-1e-10<=B<=high+1e-10
                    cover+=int(inside);verify(inside,('declared bound',d,a,p,lam,T,low,B,high))
                    prediction=1 if low>0 else (-1 if high<0 else 0)
                    uncertain+=int(prediction==0)
                    decis+=int(prediction!=0)
                    false_certain+=int(prediction!=0 and prediction!=np.sign(B))
                    worst_bound_gap=max(worst_bound_gap,abs(obs-B)/half)
        rows.append((d,a,p,T,lam,B,bruto,Bc))
    # exact alias across all moments: D/a equal
    aliases=[]
    for p,T,lam in itertools.product(PS,TS,LAM):
        x=band_slope(p+1-2./1.,lam,T)
        y=band_slope(p+1-4./2.,lam,T)
        verify(x==y,('alias',p,T,lam,x,y));aliases.append((p,T,lam,x))
    return {'band_cells':len(rows),'max_corrected_slope_error':raw_corrected_maxerr,'raw_sign_mismatch':raw_wrong,'raw_false_finite_positive_B':raw_false_finite,'marginal_raw_negative':marginal_raw_wrong,'interval_cases':all_count,'interval_covered':cover,'interval_indeterminate':uncertain,'interval_decisive':decis,'interval_false_certain':false_certain,'worst_observed_error_over_bound':worst_bound_gap,'exact_alias_cells':len(aliases),'rows':rows}

def lattice():
    count=0; M=0.; M_exp=0.; rows=[]
    # Per-axis spectral sum used only in 1D; product derives exactly from separability.
    nodes_by_Tn={(T,n):nodes(math.log(T),math.log(2*T),n) for T,n in itertools.product(sorted(set(LTS+tuple(2*T for T in LTS))),(64,128))}
    for L,a in itertools.product(LS,A):
        js=np.arange(L,dtype=float);omega=(4*np.sin(np.pi*js/L)**2)**(a/2)
        gap=float(np.min(omega[1:]))
        lq={}
        for (T,n),(x,w) in nodes_by_Tn.items():
            q=np.exp(-np.outer(np.exp(x),omega)).mean(axis=1)
            lq[T,n]=np.log(q)
        def m(d,p,T,n):
            x,w=nodes_by_Tn[T,n]
            return float(logsumexp((p+1)*x+d*lq[T,n],b=w))
        for d,p,T in itertools.product(DIMS,PS,LTS):
            B=p+1-d/a
            b64=(m(d,p,2*T,64)-m(d,p,T,64))/LN2
            b128=(m(d,p,2*T,128)-m(d,p,T,128))/LN2
            err=abs(b64-b128)
            M=max(M,err)
            verify(err<=1e-8,('Gauss orders lattice',L,a,d,p,T,err))
            bound=p+1-d*math.log1p((L-1)*math.exp(-gap*T))/LN2
            verify(bound-1e-10<=b128<=p+1+1e-10,('spectral-gap bound',L,a,d,p,T,bound,b128))
            if L==16 and a==2 and d in (1,4,10) and p in PS and T in (1.,64.,1024.):
                # 1D nearest-neighbor periodic generator independently formed.
                Q=np.zeros((L,L))
                for j in range(L):
                    Q[j,j]=-2.; Q[j,(j-1)%L]=1.;Q[j,(j+1)%L]=1.
                def mm(t1):
                    # scale in unit dyadic band, log-transform to avoid huge powers.
                    def func(y):
                        tt=t1*math.exp(y)
                        v=float(expm(tt*Q)[0,0])
                        return math.exp((p+1)*y)*v**d
                    return (p+1)*math.log(t1)+math.log(quad(func,0,LN2,epsabs=1e-18,epsrel=1e-9,limit=200)[0])
                ref=(mm(2*T)-mm(T))/LN2
                ee=abs(ref-b128);M_exp=max(M_exp,ee)
                verify(ee<1e-8,('matrix exp',L,a,d,p,T,ee))
                count+=1
            rows.append((L,a,d,p,T,B,b128,bound))
    byT=[]
    for T in LTS:
        rr=[r for r in rows if r[4]==T]
        byT.append({'T':T,'cells':len(rr),'continuum_within_point1':sum(abs(r[5]-r[6])<=.1 for r in rr),'plateau_within_point1':sum(abs(r[3]+1-r[6])<=.1 for r in rr),'negative_B_positive_observed':sum(r[5]<0<r[6] for r in rr),'median_absolute_continuum_error':float(np.median([abs(r[5]-r[6]) for r in rr]))})
    negatives=[r for r in rows if r[5]<0 and r[6]>0.1]
    witnesses=[r for r in rows if r[:4]==(64,2.,4,1)]
    worst=max(rows,key=lambda r:abs(r[5]-r[6]))
    return {'cells':len(rows),'max_gauss_order_slope_delta':M,'matrix_expm_independent_cases':count,'max_matrix_expm_slope_delta':M_exp,'by_T':byT,'false_positive_B_cases':len(negatives),'example_D4_p1_L64':witnesses,'worst_continuum_mismatch':worst,'rows':rows}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=Path(__file__).resolve().parent/'results.json');args=parser.parse_args()
    h=horizon();b=bands();l=lattice()
    output={'method':'conditional synthetic finite-horizon and finite-periodic-lattice','empirical_validation':False,'reference4_universal':False,'software_changed':False,'checks':checks,'versions':{'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__},'horizon':h,'bands':b,'lattice':l}
    args.output.write_text(json.dumps(output,sort_keys=True,allow_nan=False,separators=(',',':'))+'\n')
    print(json.dumps({k:{n:x for n,x in v.items() if n!='rows'} if isinstance(v,dict) else v for k,v in output.items()},indent=2))
if __name__=='__main__':main()
