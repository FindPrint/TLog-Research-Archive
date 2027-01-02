"""Exact finite Markov meeting and return identities (all arithmetic Fraction)."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json,sys
from collections import Counter

def mul(a,b):
    n=len(a)
    return [[sum(a[i][k]*b[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
def stationary_weighted_graph(n,kind):
    w=[[0]*n for _ in range(n)]
    def edge(i,j,c):w[i][j]=w[j][i]=c
    if kind=="cycle":
        for i in range(n):edge(i,(i+1)%n,2)
    elif kind=="path":
        for i in range(n-1):edge(i,i+1,1)
    elif kind=="star":
        for j in range(1,n):edge(0,j,1)
    elif kind=="weighted":
        for i in range(n-1):edge(i,i+1,2**i)
        edge(0,n-1,3)
    deg=list(map(sum,w))
    p=[[F(w[i][j],2*deg[i])+F(int(i==j),2) for j in range(n)] for i in range(n)]
    pi=[F(d,sum(deg)) for d in deg]
    return p,pi
def directed_cycle(n):
    p=[[F(0) for _ in range(n)] for _ in range(n)]
    for i in range(n):
        p[i][i]=F(1,5);p[i][(i+1)%n]=F(7,10);p[i][(i-1)%n]=F(1,10)
    return p,[F(1,n)]*n
def serial(x):
    return f"{x.numerator}/{x.denominator}"
def main():
    count=Counter(); failures=[]; configs=[];var_min=None;var_max=None; raw_witness={};var_witness={}
    for n,kind in product([4,5,7],["cycle","path","star","weighted","directed"]):
        P,pi=directed_cycle(n) if kind=="directed" else stationary_weighted_graph(n,kind)
        rev=[[pi[j]*P[j][i]/pi[i] for j in range(n)] for i in range(n)]
        assert all(sum(row)==1 for row in P+rev)
        assert sum(pi)==1 and min(pi)>0
        for j in range(n):
            assert sum(pi[i]*P[i][j] for i in range(n))==pi[j]
            assert sum(pi[i]*rev[i][j] for i in range(n))==pi[j]
            count["stationarity_checks"]+=2
        reversible=P==rev
        assert reversible == (kind!="directed")
        a=[[[F(int(i==j)) for j in range(n)] for i in range(n)]]
        b=a[:]
        for _ in range(16):
            a.append(mul(a[-1],P));b.append(mul(b[-1],rev))
        inner=Counter()
        for x,s,t in product(range(n),range(9),range(9)):
            actual=a[s+t][x][x];raw=sum(a[s][x][y]*a[t][x][y] for y in range(n))
            weighted=sum(pi[x]/pi[y]*a[s][x][y]*a[t][x][y] for y in range(n))
            reverse=sum(pi[x]/pi[y]*a[s][x][y]*b[t][x][y] for y in range(n))
            assert actual==reverse
            count["return_reverse_exact"]+=1;inner["cases"]+=1
            if reversible:
                assert actual==weighted
                count["reversible_weighted_exact"]+=1
            elif actual!=weighted:
                count["nonreversible_forward_weighted_mismatch"]+=1
                raw_witness.setdefault("directed",dict(n=n,kind=kind,x=x,s=s,t=t,ret=serial(actual),raw=serial(raw),weighted=serial(weighted),reverse=serial(reverse)))
            if len(set(pi))==1 and reversible:
                assert raw==actual
                count["uniform_reversible_raw_exact"]+=1
            if actual!=raw:
                inner["raw_mismatch"]+=1;count["raw_mismatch"]+=1
                if reversible:raw_witness.setdefault("nonuniform_reversible",dict(n=n,kind=kind,x=x,s=s,t=t,ret=serial(actual),raw=serial(raw),weighted=serial(weighted),reverse=serial(reverse)))
            # Paired independent trajectories: Y=(pi_x/pi_y) 1{X_s=Y_t}.
            second=sum((pi[x]/pi[y])**2*a[s][x][y]*b[t][x][y] for y in range(n))
            vpair=second-actual**2;vdirect=actual*(1-actual)
            assert vpair>=0 and vdirect>=0;count["variance_checks"]+=1
            if vdirect==0:
                count["variance_ratio_undefined"]+=1
                continue
            ratio=vpair/vdirect
            if ratio>1:count["paired_variance_larger"]+=1
            if ratio<1:count["paired_variance_smaller"]+=1
            if ratio==1:count["paired_variance_equal"]+=1
            info=dict(n=n,kind=kind,x=x,s=s,t=t,ret=serial(actual),ratio=serial(ratio),variance_pair=serial(vpair),variance_direct=serial(vdirect))
            if var_min is None or ratio<var_min:var_min=ratio;var_witness["min"]=info
            if var_max is None or ratio>var_max:var_max=ratio;var_witness["max"]=info
        configs.append(dict(n=n,kind=kind,reversible=reversible,stationary=[serial(i) for i in pi],**inner))
    assert set(raw_witness)=={"directed","nonuniform_reversible"}
    assert var_min<1<var_max
    return dict(counts=dict(count),configs=configs,raw_witness=raw_witness,variance_witness=var_witness,
                max_variance_ratio_float=float(var_max),min_variance_ratio_float=float(var_min),
                scope="finite rational chains; stationarity, start, symmetry/reversal and weight must be declared; no physical validation")
if __name__=="__main__":
    Path(sys.argv[1]).write_text(json.dumps(main(),indent=2,sort_keys=True)+"\n")
