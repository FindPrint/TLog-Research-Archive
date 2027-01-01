"""Exact deterministic finite-sample bounds (open L-infinity pair balls)."""
import json, math
from pathlib import Path
import numpy as np
from study import point_codes, F, H, K, dump
ROOT=Path(__file__).resolve().parent
out=[]
checks=0
for f in F:
    for d in range(1,11):
        for j in range(4):
            b,s,x,z=point_codes(f,d,128,311,j)
            q=b**(H+3-K)
            z=z*q
            i,h=np.triu_indices(len(x),1)
            # Strict open balls on pairs, exact nonnegative integer distances.
            a=np.max(np.abs(x[i]-x[h]),axis=1)*2
            c=np.max(np.abs(z[i]-z[h]),axis=1)*2
            assert np.all(np.abs(a-c)<=2*q)
            checks+=1
            rr=[]
            for mult in (1,2,4,8,16,32):
                r=mult*q
                lo=int(np.count_nonzero(c<r-2*q))
                hi=int(np.count_nonzero(c<r+2*q))
                mass=int(np.count_nonzero(a<r))
                nominal=int(np.count_nonzero(c<r))
                assert lo<=mass<=hi
                checks+=1
                rr.append(dict(r_over_q=mult/2,lower=lo,upper=hi,true=mass,observed=nominal))
            ratios=[]
            for u,v in zip(rr[:-1],rr[1:]):
                L1,U1,L2,U2=u['lower'],u['upper'],v['lower'],v['upper']
                truth=math.log2(v['true']/u['true']) if u['true'] else None
                # Conditional on true inner mass positive. Monotonic nesting implies >=0.
                lower=max(0.,math.log2(L2/U1)) if L2 and U1 else 0.
                upper=math.log2(U2/L1) if L1 and U2 else None
                status='POSITIVE_INNER_CERTIFIED' if L1 else ('ZERO_INNER_CERTIFIED' if not U1 else 'POSSIBLY_ZERO_INNER')
                if truth is not None:
                    assert truth>=lower-1e-14 and (upper is None or truth<=upper+1e-14)
                    checks+=1
                ratios.append(dict(low=lower,high=upper,status=status,true_slope=truth))
            out.append(dict(family=f,D=d,rep=j,rows=rr,ratios=ratios))
from collections import Counter
summary=Counter(t['status'] for a in out for t in a['ratios'])
dump(ROOT/'ball_results.json',dict(assertions=checks,summary=dict(summary),cases=out))
