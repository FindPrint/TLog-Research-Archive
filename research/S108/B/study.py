#!/usr/bin/env python3
"""S108-B exact rational examples; no external deps, no physical validation."""
import argparse
import json
import random
from fractions import Fraction as F
from pathlib import Path

def run(cfg):
    eps=F(cfg["epsilon_log"])
    out={}
    for split,seed in cfg["seeds"].items():
        rng=random.Random(seed)
        N=cfg["groups"][split]
        counts=dict(ac=0,orientation=0,additivity=0,alias=0,alternative_wrong_local=0,
                    nominal_cover=0,nominal_definite=0,nominal_wrong=0,
                    naive_wrong=0,hidden_cover=0,hidden_definite=0,hidden_wrong=0)
        rows=[]
        for i in range(N):
            # positive slopes for both M and Mref, varying reference supplied independently
            base=F(rng.randint(2,6))
            ds=[base+F(rng.randint(-6,6),8) for _ in range(4)]
            rs=[base+F(rng.randint(-6,6),8) for _ in range(4)]
            t=[F(x) for x in cfg["knots"]]
            mm=[F(rng.randint(-10,10),4)]
            rr=[F(rng.randint(-10,10),4)]
            for j in range(4):
                mm.append(mm[-1]+ds[j]*(t[j+1]-t[j]))
                rr.append(rr[-1]+rs[j]*(t[j+1]-t[j]))
            x=[m-r for m,r in zip(mm,rr)]
            diff=[d-r for d,r in zip(ds,rs)]
            integral=sum((t[j+1]-t[j])*diff[j] for j in range(4))
            true=x[-1]-x[0]
            counts["ac"]+=integral==true
            counts["orientation"]+=sum((t[j]-t[j+1])*diff[j] for j in reversed(range(4)))==-true
            counts["additivity"]+=(x[2]-x[0])+(x[-1]-x[2])==true
            # Different unsampled paths, exact same 3 sampled levels (0, .5, 1).
            alt=x.copy(); alt[1]+=F(3); alt[3]-=F(3)
            ad=[(alt[j+1]-alt[j])/(t[j+1]-t[j]) for j in range(4)]
            counts["alias"]+=all(alt[j]==x[j] for j in (0,2,4)) and ad!=diff
            counts["alternative_wrong_local"]+=any((a>0)!=(d>0) for a,d in zip(ad,diff))
            err=[F(rng.randint(-8,8),8)*eps for _ in range(4)]
            center=(mm[-1]+err[0])-(mm[0]+err[1])-(rr[-1]+err[2])+(rr[0]+err[3])
            lo,hi=center-4*eps,center+4*eps
            counts["nominal_cover"]+=lo<=true<=hi
            nominal=1 if lo>0 else -1 if hi<0 else 0
            sign=(true>0)-(true<0)
            counts["nominal_definite"]+=nominal!=0
            counts["nominal_wrong"]+=nominal!=0 and nominal!=sign
            counts["naive_wrong"]+=((center>0)-(center<0))!=sign
            # An unreported scale-dependent instrument gain (not on declared support).
            gain=-F(3,2) if sign>0 else F(3,2)
            hh=(lo+gain,hi+gain)
            hidden=1 if hh[0]>0 else -1 if hh[1]<0 else 0
            counts["hidden_cover"]+=hh[0]<=true<=hh[1]
            counts["hidden_definite"]+=hidden!=0
            counts["hidden_wrong"]+=hidden!=0 and hidden!=sign
            rows.append({"id":i,"d":list(map(str,ds)),"r":list(map(str,rs)),
                         "log_M":list(map(str,mm)),"log_ref":list(map(str,rr)),
                         "alternate_relative_log":list(map(str,alt)),
                         "four_errors":list(map(str,err)),"hidden_gain_delta":str(gain),
                         "T_endpoint":str(true),"interval":list(map(str,(lo,hi)))})
        out[split]={"counts":counts,"groups":N,"rows":rows}
    # finite approximants to Cantor singular distribution: derivative integral 1,
    # derivative zero a.e. of limit is analytic theorem, not established by finite run.
    cantor=[]
    for k in range(1,13):
        support=F(2,3)**k; slope=F(3,2)**k
        cantor.append({"k":k,"support_length":str(support),"slope":str(slope),"integral":str(support*slope)})
    return {"splits":out,"cantor_finite":cantor,
            "jump":{"left":"0","right":"1","ae_derivative_integral":"0","measure_increment":"1"},
            "aliases":{"gain":{"true_profiles":["d=3,r=4; log gain=t","d=4,r=4; log gain=0"],"observed_relative_log":"0"},
                       "reference":{"relative_profile":"-t","pairs":["d=3,r=4","d=5,r=6"]}},
            "physical_claim":"NOT_ESTABLISHED"}

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",required=True);a=p.parse_args()
    cfg=json.loads(Path(__file__).with_name("protocol.json").read_text())
    Path(a.out).write_text(json.dumps(run(cfg),sort_keys=True,indent=2)+"\n")
