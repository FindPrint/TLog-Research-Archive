#!/usr/bin/env python3
"""Independent ledger checks using Fraction and interval corners, never imports study."""
import json
import itertools
import hashlib
from fractions import Fraction as Q
from pathlib import Path
root=Path(__file__).resolve().parent
cfg=json.loads((root/"protocol.json").read_text())
results=json.loads((root/"results.json").read_text())
checks=0
def ck(x):
    global checks
    assert x
    checks+=1
for line in (root/"GEL.sha256").read_text().splitlines():
    digest,name=line.split()
    ck(hashlib.sha256((root/name).read_bytes()).hexdigest()==digest)
ticks=list(map(Q,cfg["knots"]))
eps=Q(cfg["epsilon_log"])
for split, part in results["splits"].items():
    c={name:0 for name in part["counts"]}
    ck(len(part["rows"])==cfg["groups"][split])
    for index,row in enumerate(part["rows"]):
        ck(row["id"]==index)
        m,r,alt,d,rr,err=[list(map(Q,row[key])) for key in
             ("log_M","log_ref","alternate_relative_log","d","r","four_errors")]
        x=list(map(lambda a,b:a-b,m,r))
        true=Q(row["T_endpoint"])
        ck(true==m[-1]-r[-1]-m[0]+r[0])
        slopes=[(x[j+1]-x[j])/(ticks[j+1]-ticks[j]) for j in range(4)]
        for j in range(4):
            ck(d[j]==(m[j+1]-m[j])/(ticks[j+1]-ticks[j]))
            ck(rr[j]==(r[j+1]-r[j])/(ticks[j+1]-ticks[j]))
        c["ac"]+=sum(slopes[j]*(ticks[j+1]-ticks[j]) for j in range(4))==true
        c["orientation"]+=sum(x[j]-x[j+1] for j in range(4))==-true
        c["additivity"]+=(m[2]-m[0])-(r[2]-r[0])+(m[4]-m[2])-(r[4]-r[2])==true
        a=[4*(alt[j+1]-alt[j]) for j in range(4)]
        c["alias"]+=alt[::2]==x[::2] and a!=slopes
        c["alternative_wrong_local"]+=any((b>0)!=(a0>0) for b,a0 in zip(a,slopes))
        ck(all(abs(e)<=eps for e in err))
        z=[m[-1]+err[0],m[0]+err[1],r[-1]+err[2],r[0]+err[3]]
        center=z[0]-z[1]-z[2]+z[3]
        candidates=[(z[0]+e[0])-(z[1]+e[1])-(z[2]+e[2])+(z[3]+e[3]) for e in itertools.product((-eps,eps),repeat=4)]
        lo,hi=min(candidates),max(candidates)
        ck([lo,hi]==list(map(Q,row["interval"])))
        sign=lambda y:(y>0)-(y<0)
        c["nominal_cover"]+=lo<=true<=hi
        c["nominal_definite"]+=not lo<=0<=hi
        c["nominal_wrong"]+=(lo>0 and true<=0) or (hi<0 and true>=0)
        c["naive_wrong"]+=sign(center)!=sign(true)
        gain=Q(row["hidden_gain_delta"]); lo+=gain;hi+=gain
        c["hidden_cover"]+=lo<=true<=hi
        c["hidden_definite"]+=not lo<=0<=hi
        c["hidden_wrong"]+=(lo>0 and true<=0) or (hi<0 and true>=0)
    ck(c==part["counts"])
for row in results["cantor_finite"]:
    k=row["k"]
    n=2**k; interval=Q(1,3**k)
    ck(Q(row["support_length"])==n*interval)
    ck(Q(row["slope"])==Q(1,n)/interval)
    ck(Q(row["integral"])==Q(1))
(root/"audit.json").write_text(json.dumps({"checks":checks,"status":"PASS","scope":"Exact independent ledger, not physical validation"},sort_keys=True,indent=2)+"\n")
print(checks)
