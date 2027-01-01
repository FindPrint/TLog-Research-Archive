#!/usr/bin/env python3
"""Exact arithmetic check of S109-A envelopes. Standard library only."""
import json, random
from pathlib import Path
from fractions import Fraction as F

ROOT = Path(__file__).resolve().parent

def variation(y):
    return sum(abs(b-a) for a,b in zip(y,y[1:]))

def envelope(y, j, V, L=None):
    a,b = y[j:j+2]
    vmin = variation(y)
    k = F(V-vmin,2)
    lo,hi = min(a,b)-k, max(a,b)+k
    if L is not None:
        lo,hi = max(lo,a-L,b-L), min(hi,a+L,b+L)
    return lo,hi

def candidate(y,j,z):
    return y[:j+1]+[z]+y[j+1:]

def feasible(y,j,z,V,L=None):
    x = candidate(y,j,z)
    ts = [0,2,4,6]
    ts.insert(j+1,2*j+1)
    return variation(x)<=V and (L is None or all(abs(b-a)<=L*(v-u) for a,b,u,v in zip(x,x[1:],ts,ts[1:])))

def classify(lo,hi,h):
    return "ABOVE" if lo>h else "BELOW" if hi<h else "AMBIGUOUS"

def verify(y,j,V,L):
    lo0,hi0 = envelope(y,j,V)
    lo,hi = envelope(y,j,V,L)
    # By design these bounds are integers. Enumeration is over a finite lattice,
    # not a substitute for the analytical proof on R.
    lattice = range(-30,31)
    fv=[z for z in lattice if feasible(y,j,z,V)]
    fl=[z for z in lattice if feasible(y,j,z,V,L)]
    assert lo0.denominator==hi0.denominator==lo.denominator==hi.denominator==1
    assert fv==list(range(int(lo0),int(hi0)+1))
    assert fl==list(range(int(lo),int(hi)+1))
    for z in [lo0,hi0]:
        assert feasible(y,j,z,V)
    paths=[]
    for z in [lo,hi]:
        x=candidate(y,j,z)
        assert feasible(y,j,z,V,L)
        assert x[:j+1]+x[j+2:]==y
        dl=[b-a for a,b in zip(x,x[1:])]
        p=sum(max(F(0),d) for d in dl)
        q=sum(max(F(0),-d) for d in dl)
        assert p+q==variation(x)
        assert p-q==y[-1]-y[0]
        paths.append({"midpoint":int(z),"path":[int(a) for a in x],"positive":int(p),"negative":int(q)})
    statuses={str(h):classify(lo,hi,h) for h in (-2,0,2)}
    for h in (-2,0,2):
        states={1 if z>h else -1 if z<h else 0 for z in fl}
        expected="ABOVE" if states=={1} else "BELOW" if states=={-1} else "AMBIGUOUS"
        assert statuses[str(h)]==expected
    # Construct paths with same knots violating each assumption: no claims
    # that they remain within the other assumption.
    badz=hi0+L+abs(y[j])+abs(y[j+1])+10
    assert not feasible(y,j,badz,V)
    assert not feasible(y,j,badz,10**6,L)
    return {"knots":y,"cell":j,"L":L,"V":V,"Vmin":variation(y),"variation_envelope":[int(lo0),int(hi0)],"joint_envelope":[int(lo),int(hi)],"extremizers":paths,"statuses":statuses,"outside_witness":int(badz)}

def main():
    p=json.loads((ROOT/"protocol.json").read_text())
    ans={}
    for split,g in p["groups"].items():
        rng=random.Random(g["seed"])
        rows=[]
        for _ in range(g["n"]):
            y=[rng.randint(-6,6) for _ in range(4)]
            L=max((abs(b-a)+1)//2 for a,b in zip(y,y[1:]))+rng.randint(0,4)
            V=variation(y)+2*rng.randint(0,6)
            j=rng.randrange(3)
            rows.append(verify(y,j,V,L))
        counts={k:sum(v==k for r in rows for v in r["statuses"].values()) for k in ("ABOVE","BELOW","AMBIGUOUS")}
        ans[split]={"n":len(rows),"envelope_checks_passed":len(rows),"status_counts":counts,
                    "strictly_tighter_joint":sum(r["joint_envelope"]!=r["variation_envelope"] for r in rows),
                    "point_identified_joint":sum(r["joint_envelope"][0]==r["joint_envelope"][1] for r in rows),"rows":rows}
    (ROOT/"results.json").write_text(json.dumps(ans,indent=2,sort_keys=True)+"\n")
if __name__=="__main__":
    main()
