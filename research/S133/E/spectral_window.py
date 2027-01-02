"""S133-E: deterministic ideal spectra, not an estimator of a physical dimension."""
import csv, json, math
from pathlib import Path
from itertools import product
from functools import lru_cache
import numpy as np
from scipy.special import gammainc, gammaincc, gammaln
from scipy.integrate import quad
from numpy.polynomial.legendre import leggauss

H=(.5,1.,1.5,2.,2.5,3.,4.)
Q=(0.,.5,1.,2.)
T=(.125,.25,.5,1.,2.,4.,8.,16.,32.)
LO=(0.,1/128,1/32,1/8)
HI=(.5,2.,8.,32.,math.inf)
TOL=.02
# For x>0, the regularized gamma fraction is evaluated in a tail-stable way.
def fraction(h,t,lo,hi):
    a=lo*t;b=hi*t
    l=gammainc(h,a);u=gammainc(h,b)
    use=l>.5
    return np.where(use,gammaincc(h,a)-gammaincc(h,b),u-l)

def power(t,h,lo,hi):
    return np.exp(gammaln(h)-h*np.log(t))*fraction(h,t,lo,hi)

@lru_cache(None)
def gauss(n):
    return leggauss(n)

def band(h,q,t,lo,hi,n=48):
    z,w=gauss(n); tt=t*(1.5+.5*z)
    return float(.5*t*np.dot(w,np.exp(q*np.log(tt))*power(tt,h,lo,hi)))

def sgn(s,threshold=TOL):
    return 1 if s>threshold else -1 if s<-threshold else 0

def main(out):
    out.mkdir(exist_ok=True,parents=True)
    rows=[]; counts={}; audit=0; maxerr=0.
    for h,q,t,lo,hi in product(H,Q,T,LO,HI):
        if lo>=hi: continue
        a=band(h,q,t,lo,hi);b=band(h,q,2*t,lo,hi)
        assert a>0 and b>0
        assert a<=band(h,q,t,0.,math.inf)*(1+1e-13)
        assert b<=band(h,q,2*t,0.,math.inf)*(1+1e-13)
        s=math.log2(b/a); truth=q+1-h
        # A kernel ratio for rate x is between e^(−2Tx) and
        # e^(−Tx) multiplied by 2^(q+1).
        assert s<=q+1-lo*t/math.log(2)+1e-10
        if math.isfinite(hi): assert s>=q+1-2*hi*t/math.log(2)-1e-10
        audit+=4
        if lo==0 and math.isinf(hi):
            assert abs(s-truth)<1e-12;audit+=1
        rows.append(dict(h=h,q=q,T=t,lo=lo,hi=('inf' if math.isinf(hi) else hi),band=a,next_band=b,slope=s,truth=truth,observed=sgn(s),expected=sgn(truth)))
        key='full' if lo==0 and math.isinf(hi) else 'low_only' if math.isinf(hi) else 'high_only' if lo==0 else 'both'
        c=counts.setdefault(key,dict(n=0,opposite=0,masked_marginal=0,false_marginal=0,concordant=0));c['n']+=1
        ss,st=sgn(s),sgn(truth)
        c['opposite']+=ss*st<0;c['masked_marginal']+=st==0 and ss!=0;c['false_marginal']+=st!=0 and ss==0;c['concordant']+=ss==st
    # Independent integration: external adaptive quadrature over log t, direct
    # quadrature of the spectral density with no incomplete-gamma function.
    for h,q,t,lo,hi in product((.5,1.5,2.,4.),(.5,1.),(.25,4.),(0.,.125),(.5,8.,math.inf)):
        def p_direct(tt):
            return quad(lambda x: x**(h-1)*math.exp(-tt*x),lo,hi,epsabs=1e-12,epsrel=5e-10,limit=200)[0]
        ref=quad(lambda ell: math.exp((q+1)*ell)*p_direct(math.exp(ell)),math.log(t),math.log(2*t),epsabs=1e-11,epsrel=1e-9)[0]
        got=band(h,q,t,lo,hi)
        err=abs(got-ref)/max(abs(ref),1e-300)
        maxerr=max(maxerr,err)
        assert err<2e-7,(got,ref)
        audit+=1
    # Ratio strictly decreases as a lower cutoff rises or upper cutoff rises.
    # Band kernel ratios monotone in rate because disjoint ordered time bands.
    by={(r['h'],r['q'],r['T'],r['lo'],r['hi']):r['slope'] for r in rows}
    for h,q,t,lo in product(H,Q,T,LO):
        vals=[by[h,q,t,lo,'inf' if math.isinf(hi) else hi] for hi in HI]
        for a,b in zip(vals,vals[1:]): assert a>=b-1e-10; audit+=1
    for h,q,t,hi in product(H,Q,T,HI):
        vals=[by[h,q,t,lo,'inf' if math.isinf(hi) else hi] for lo in LO]
        for a,b in zip(vals,vals[1:]): assert a>=b-1e-10; audit+=1
    with (out/'grid.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    result=dict(cases=len(rows),counts=counts,audit=audit,max_independent_quadrature_relerr=maxerr,
      threshold_log2=TOL,examples=[r for r in rows if r['h']==1.5 and r['q']==.5 and r['T'] in (1.,16.) and r['lo'] in (0.,.125) and r['hi'] in (.5,'inf')])
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':
    import sys
    main(Path(sys.argv[1] if len(sys.argv)>1 else '.'))
