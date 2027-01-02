"""Return-law identical under reversal, sign of stationary current reversed."""
from itertools import product
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import json, sys
from markov_return_identity import stationary_weighted_graph,directed_cycle,mul,serial
def main():
    count=Counter(); cases=[]
    for n,kind in product([4,5,7],["cycle","path","star","weighted","directed"]):
        p,pi=directed_cycle(n) if kind=="directed" else stationary_weighted_graph(n,kind)
        rev=[[pi[j]*p[j][i]/pi[i] for j in range(n)] for i in range(n)]
        a=[[F(int(i==j)) for j in range(n)] for i in range(n)];b=[r[:] for r in a]
        for t in range(17):
            assert all(a[x][x]==b[x][x] for x in range(n))
            count["return_diagonal_equal"]+=n
            a=mul(a,p);b=mul(b,rev)
        currents=[]
        for i,j in product(range(n),repeat=2):
            direct=pi[i]*p[i][j]-pi[j]*p[j][i]
            reverse=pi[i]*rev[i][j]-pi[j]*rev[j][i]
            assert direct==-reverse
            count["current_sign_reversal"]+=1
            if direct:
                count["nonzero_signed_current"]+=1
                currents.append(dict(i=i,j=j,forward=serial(direct),reverse=serial(reverse)))
        assert bool(currents)==(kind=="directed")
        cases.append(dict(n=n,kind=kind,nonzero_currents=currents))
    assert count["nonzero_signed_current"]>0
    return dict(counts=dict(count),configs=cases,scope="same returns under time reversal; cannot identify stationary current sign from scalar return; no causal claim")
if __name__=="__main__":
    Path(sys.argv[1]).write_text(json.dumps(main(),indent=2,sort_keys=True)+"\n")
