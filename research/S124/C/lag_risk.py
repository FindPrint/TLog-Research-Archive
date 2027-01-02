#!/usr/bin/env python3
"""Exact synthetic covariance witnesses; no learned models or data."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import argparse,json
def main():
    cases=[]
    for i,x,a,r in product(map(F,(0,1,4,16)),map(F,(1,2)),map(F,(1,2)),[F(-1),F(-1,2),F(0),F(1,2),F(1)]):
        # stationary equal-variance instrument at two dates with lag correlation r.
        repeat=i+x/2
        sync=x+a
        lagged=x+a+2*i*(1-r)
        assert lagged>=sync
        # from covariance of (X−A−P), with independent localization noise and reference errors.
        v=[i,x,i,a]
        cov=[[v[k] if k==l else (i*r if {k,l}=={0,2} else F(0)) for l in range(4)] for k in range(4)]
        w=(1,1,-1,-1)
        explicit=sum(w[k]*w[l]*cov[k][l] for k in range(4) for l in range(4))
        assert lagged==explicit
        threshold=(1+((x/2+a)/i-1))/2 if i else None # algebra: r > (1+(x/2+a)/i)/2
        if i:threshold=(1+(x/2+a)/i)/2
        assert (lagged<repeat)==(i>0 and r>threshold)
        cases.append({'i':str(i),'x':str(x),'a':str(a),'correlation':str(r),'MSE_repeating':str(repeat),'MSE_synchronous':str(sync),'MSE_lagged':str(lagged),'lagged_beats_repeating':lagged<repeat})
    return {'scope':'exact equal-variance stationary instrument covariance; model-specific, no distributional estimate','grid_cases':len(cases),'assertions':3*len(cases),'lagged_win':sum(z['lagged_beats_repeating'] for z in cases),'cases':cases}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args();z=main();a.out.write_text(json.dumps(z,indent=2,sort_keys=True)+'\n');print(z['assertions'])
