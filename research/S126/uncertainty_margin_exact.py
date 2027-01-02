"""Exact box compatibility versus robust containment; not physical identification."""
from itertools import product
from fractions import Fraction as F
import json
CAT={"A":((F(-2),F(0)),(F(-1),F(1))),"B":((F(0),F(2)),(F(-1),F(1))),
     "C":((F(-1),F(1)),(F(0),F(2))),"D":((F(2),F(3)),(F(-2),F(-1)))}
def classify(x,rad):
    box=[None if v is None else (v-u,v+u) for v,u in zip(x,rad)]
    possible=[];robust=[]
    for h,b in CAT.items():
        if all(o is None or max(o[0],c[0])<=min(o[1],c[1]) for o,c in zip(box,b)): possible.append(h)
        if all(o is not None and c[0]<=o[0]<=o[1]<=c[1] for o,c in zip(box,b)):robust.append(h)
    return set(possible),set(robust)
def main():
    vals=[F(i,2) for i in range(-6,9)]+[None]
    widths=[F(0),F(1,4),F(1,2),F(1),F(2)]
    summaries={str(u):dict(groups=0,possible_single=0,robust_single=0,out_of_catalog=0,missing=0) for u in widths}
    checks=0
    for x in product(vals,repeat=2):
        p0=None;r0=None
        for u in widths:
            p,r=classify(x,(u,u))
            assert r<=p;checks+=1
            if p0 is not None:
                assert p0<=p and r<=r0;checks+=2
            p0,r0=p,r
            m=summaries[str(u)];m['groups']+=1;m['possible_single']+=len(p)==1;m['robust_single']+=len(r)==1;m['out_of_catalog']+=not p and None not in x;m['missing']+=None in x
            for h,b in CAT.items():
                # Construct witnesses independently: each coordinate intersection midpoint, if possible.
                inter=[];corners=[]
                for v,c in zip(x,b):
                    if v is None:inter.append((c[0]+c[1])/2);corners.append(None);continue
                    z=min(max(v,c[0]),c[1])
                    inter.append(z);corners.append((v-u,v+u))
                independent_possible=all((v is None or abs(v-z)<=u) for v,z in zip(x,inter))
                assert (h in p)==independent_possible;checks+=1
                if None not in x:
                    allgood=all(all(c[0]<=v<=c[1] for v,c in zip(corner,b)) for corner in product(*corners))
                    assert (h in r)==allgood;checks+=1
                else:assert not r;checks+=1
    # hidden error beyond declared bound can remove truth A and leave B.
    p,r=classify((F(3,2),F(0)),(F(1,4),F(1,4)))
    assert p=={'B'} and r=={'B'};checks+=1
    # same observed interval with independently measured broad uncertainty
    p2,r2=classify((F(3,2),F(0)),(F(2),F(1,4)))
    assert 'A' in p2 and not r2;checks+=2
    # A unique possible row may only intersect a boundary and not cover the box.
    t,rr=classify((F(3),F(-3,2)),(F(1,4),F(1,4)))
    assert t=={'D'} and rr==set();checks+=1
    return dict(scope="exact rational model, conditional on declared error and catalogue boxes",checks=checks,summaries=summaries,hidden_bias_example=dict(declared=list(sorted(p)),broader=list(sorted(p2)),truth='A, hidden outside initially declared measurement bound'),singleton_intersects_not_contains=dict(possible=sorted(t),robust=sorted(rr)))
if __name__=='__main__':print(json.dumps(main(),sort_keys=True,indent=2))
