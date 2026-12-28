"""Supplementary algebraic example with arbitrary rational inputs. No held data."""
from fractions import Fraction as F
import json
import numpy as np
s=list(map(F,[1,2,3,4,5,6]))
q=list(map(F,[0,1,4,2,5,3]))
y=list(map(F,[0,3,2,6,1,7]))
def solve(a,b):
    aa=[list(row)+[v] for row,v in zip(a,b)]
    p=len(aa)
    for j in range(p):
        i=next(i for i in range(j,p) if aa[i][j])
        aa[j],aa[i]=aa[i],aa[j]
        d=aa[j][j]
        aa[j]=[x/d for x in aa[j]]
        for i in range(p):
            if i!=j:
                d=aa[i][j]
                aa[i]=[x-d*z for x,z in zip(aa[i],aa[j])]
    return [r[-1] for r in aa]
def fit(cols):
    x=list(zip(*cols))
    xtx=[[sum(i*j for i,j in zip(a,b)) for b in cols] for a in cols]
    xty=[sum(i*j for i,j in zip(a,y)) for a in cols]
    beta=solve(xtx,xty)
    pred=[sum(i*j for i,j in zip(row,beta)) for row in x]
    ar=np.asarray(x,dtype=float)
    v=np.asarray(y,dtype=float)
    rp=ar@np.linalg.solve(ar.T@ar+np.eye(len(beta)),ar.T@v)
    return beta,pred,sum((a-b)**2 for a,b in zip(pred,y)),float(np.sum((rp-v)**2))
rows={}
for case in ("free_scale","fixed_scale_free_intercept"):
    results={}
    for r in [2,4,8]:
        z=s if case=="free_scale" else [F(2)]*len(s)
        t=[a-r*b for a,b in zip(q,z)]
        cols=[t,z] if case=="free_scale" else [t,[F(1)]*len(s)]
        beta,pred,sse,ridge=fit(cols)
        results[r]={"beta":list(map(str,beta)),"pred":list(map(str,pred)),"sse":str(sse),"ridge_penalized_example_sse":ridge}
    assert len({tuple(res["pred"]) for res in results.values()})==1
    rows[case]=results
print(json.dumps(rows,indent=2))
