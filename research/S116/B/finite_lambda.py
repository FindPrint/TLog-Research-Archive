#!/usr/bin/env python3
"""S116-B2 explicit finite-volume λ→0 limit test."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
from pathlib import Path
import argparse,itertools,json,math
import numpy as np
from scipy.special import gammaincc,gammaln,logsumexp
from scipy.integrate import quad
from numpy.polynomial.legendre import leggauss

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=Path(__file__).resolve().parent/'finite_lambda.json');args=ap.parse_args()
    checks=0;rows=[];maxerror=0.;maxrel_tail=0.
    for L,a in itertools.product((16,64,256),(.5,1.,1.5,2.)):
        x=np.arange(1,L,dtype=float);om=(4*np.sin(np.pi*x/L)**2)**(a/2);gamma=float(min(om))
        Y=math.log(64/gamma);y_edges=np.linspace(0.,Y,math.ceil(Y)+1)
        mesh={}
        for n in (96,192):
            u,v=leggauss(n); y=(y_edges[:-1,None]+(u+1)/2*np.diff(y_edges)[:,None]).ravel()
            w=(v*np.diff(y_edges)[:,None]/2).ravel()
            t=np.exp(y);q=np.exp(-t[:,None]*om).sum(axis=1);mesh[n]=(y,w,t,np.log1p(q))
        for d,p,ratio in itertools.product((1,4,10),(0,1,2),(1.,.01,.0001,1e-6,1e-8)):
            lam=gamma*ratio;c=p+1;logfac=c*math.log(lam)-gammaln(c)
            base=float(gammaincc(c,lam))
            # Bound analytic correction and its tail by binomial expansion.
            upper=base;tail=0.
            for j in range(1,d+1):
                rr=lam+j*gamma
                amp=math.comb(d,j)*(L-1)**j*(lam/rr)**c
                upper+=amp*float(gammaincc(c,rr));tail+=amp*float(gammaincc(c,rr*64/gamma))
            vals=[]
            def logexpm1(v):
                return float(v+math.log(-math.expm1(-v))) if v>0 else -math.inf
            for n in (96,192):
                y,w,t,qlog=mesh[n]
                # log of correction to plateau. expm1 ensures tiny differences resolved.
                v=d*qlog
                lg=v+np.log(-np.expm1(-v))
                vv=base+math.exp(logsumexp(c*y-lam*t+lg,b=w)+logfac)
                vals.append(float(vv))
            # Independent adaptive quadrature with locally generated spectral sums.
            # Factor out uniform bound in log domain: (qL)^D−1 ≤ L^D−1.
            s=c*Y+d*math.log(L)
            def fun(y):
                t=math.exp(y);v=d*math.log1p(float(np.exp(-t*om).sum()))
                return math.exp(c*y-lam*t+logexpm1(v)-s)
            integral=sum(quad(fun,float(lo),float(hi),epsabs=1e-16,epsrel=1e-10,limit=100)[0] for lo,hi in zip(y_edges[:-1],y_edges[1:]))
            adapt=base+(math.exp(math.log(integral)+s+logfac) if integral>0 else 0.)
            err=max(abs(vals[0]-vals[1]),abs(adapt-vals[1]))/max(1,vals[1])
            maxerror=max(maxerror,err);maxrel_tail=max(maxrel_tail,tail/max(1,vals[1]))
            assert err<1e-8,('quadrature',L,a,d,p,ratio,err,adapt,vals);checks+=1
            assert base-1e-8*max(1,vals[1])<=vals[1]<=upper+1e-8*max(1,vals[1]),('bounds',L,a,d,p,ratio,vals,base,upper);checks+=1
            assert tail<=1e-10*max(1,vals[1]),('tail',L,a,d,p,ratio,tail,vals);checks+=1
            rows.append((L,a,d,p,ratio,vals[1],base,upper,tail))
    by=[]
    for r in (1.,.01,.0001,1e-6,1e-8):
        a=[x for x in rows if x[4]==r]
        by.append({'lambda_over_gap':r,'cells':len(a),'within_10_percent':sum(abs(x[5]-1)<=.1 for x in a),'median_abs_deviation':float(np.median([abs(x[5]-1) for x in a])),'max_A':max(x[5] for x in a)})
    o={'cells':len(rows),'checks':checks,'max_relative_quadrature_difference':maxerror,'max_relative_tail_bound':maxrel_tail,'by_ratio':by,'worst':max(rows,key=lambda x:x[5]),'rows':rows}
    args.output.write_text(json.dumps(o,sort_keys=True,allow_nan=False,separators=(',',':'))+'\n')
    print(json.dumps({k:v for k,v in o.items() if k!='rows'},indent=2))
if __name__=='__main__':main()
