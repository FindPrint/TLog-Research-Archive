"""Independent quadrature of comparable-time crossing densities."""
import json, math, sys
from pathlib import Path
import numpy as np
from numpy.polynomial.legendre import leggauss
def integrate(D,k,m,T,order):
    x,w=leggauss(order)
    tt = 1.5 + .5*x
    ww = .5*w
    grid=np.stack(np.meshgrid(*([tt]*m),indexing="ij"),-1)
    weights=np.prod(np.stack(np.meshgrid(*([ww]*m),indexing="ij"),-1),axis=-1)
    time=grid[...,np.arange(k)%m]*T
    # Closed spatial integral using Gaussian densities, (diffusivity 1).
    logvalue=-D/2*((k-1)*math.log(4*math.pi)+np.sum(np.log(time),axis=-1)+np.log(np.sum(1/time,axis=-1)))
    # The Jacobian for m independently scaled time variables is included.
    return float(np.sum(weights*np.exp(logvalue))*T**m)
def main():
    rows=[]; checks=0; maxerr=0; maxq=0; marginal=[]
    for D in range(1,11):
      for k in range(2,5):
       for m in range(1,k+1):
        exponent=m-D*(k-1)/2
        T=[2**i for i in range(8)]
        v=[integrate(D,k,m,t,16) for t in T]
        v12=[integrate(D,k,m,t,24) for t in T]
        # Order 16 vs 24 estimates numerical quadrature error separately; scale identity
        # holds within each order without estimating the coefficient.
        err=max(abs(a/b-1) for a,b in zip(v,v12)); maxq=max(maxq,err)
        assert err<1e-7
        pred=[v[0]*t**exponent for t in T]
        err=max(abs(a/b-1) for a,b in zip(v,pred)); maxerr=max(maxerr,err)
        assert err<2e-12;checks+=len(T)
        ratios=[b/a for a,b in zip(v,v[1:])]
        assert max(abs(q/(2**exponent)-1) for q in ratios)<2e-12;checks+=len(ratios)
        cumulative=np.cumsum(v)
        exact = v[0]*np.arange(1,9) if exponent==0 else v[0]*np.array([(1-2**(exponent*i))/(1-2**exponent) for i in range(1,9)])
        assert np.max(np.abs(cumulative/exact-1))<2e-12;checks+=len(T)
        if exponent==0:marginal.append(dict(D=D,k=k,m=m,spectral_reference=2*m/(k-1)))
        rows.append(dict(D=D,k=k,m=m,exponent=exponent,reference_spectral=2*m/(k-1),T=T,contributions=v,cumulative=cumulative.tolist(),quadrature_relative_discrepancy=max(abs(a/b-1) for a,b in zip(v,v12)),max_scaling_error=err))
    return dict(rows=rows,checks=checks,max_scaling_error=maxerr,max_quadrature_discrepancy=maxq,marginal_cases=marginal,scope="comparable positive times; Gaussian crossing-density integral; general self-similar kernel identity conditional")
if __name__=="__main__":
    Path(sys.argv[1]).write_text(json.dumps(main(),sort_keys=True,indent=2,allow_nan=False)+"\n")
