"""Conditional algebra witness, independent of any Ising samples."""
import math,json
from fractions import Fraction
# Synthetic exact laws U(L)=U0, Z(L)=Z0 [ln L/ln L0]^(1/4).
# For any formal exponent r, 3U Z^(-r) has logpower exponent -r/4.
L0=16.; U=.36; Z0=.65; grids=[16.,20.,24.,32.,64.]
out={}
for r in [0,2,3,4,5]:
    p=Fraction(-r,4)
    u0=3*U*Z0**(-r)
    rows=[]
    for L in grids:
        Z=Z0*(math.log(L)/math.log(L0))**.25
        actual=3*U*Z**(-r)
        pred=u0*(math.log(L)/math.log(L0))**float(p)
        assert abs(actual-pred)<1e-12
        if r==4:
            # 1/u = 1/u0 + a ln(L/L0); a=1/(u0 ln L0)
            marginal=u0/(1+math.log(L/L0)/math.log(L0))
            assert abs(actual-marginal)<1e-12
        rows.append(dict(L=L,transformed=actual,pred_logpower=pred))
    out[str(r)]=dict(logpower_exact_exponent=str(p),rows=rows)
print(json.dumps(dict(conditional="U constant and Z(L)∝(ln L)^(1/4); not Ising data or evidence that these premises hold",result=out),indent=2,sort_keys=True))
