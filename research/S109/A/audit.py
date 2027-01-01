#!/usr/bin/env python3
"""Reconstruction from the frozen protocol; independent enumeration oracle."""
import json
import hashlib
import random
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parent

def check():
    nchecks=0
    p=json.loads((ROOT/"protocol.json").read_text())
    data=json.loads((ROOT/"results.json").read_text())
    for name, g in p["groups"].items():
        rng=random.Random(g["seed"])
        d=data[name]; rows=d["rows"]
        assert len(rows)==g["n"]==d["n"]==d["envelope_checks_passed"]
        nchecks+=1
        states=Counter(); tighter=ident=0
        for r in rows:
            y=[rng.randint(-6,6) for _ in range(4)]
            v0=abs(y[0]-y[1])+abs(y[1]-y[2])+abs(y[2]-y[3])
            L=max(abs(y[0]-y[1])+1,abs(y[1]-y[2])+1,abs(y[2]-y[3])+1)//2+rng.randint(0,4)
            V=v0+2*rng.randint(0,6); j=rng.randrange(3)
            assert (r["knots"],r["cell"],r["L"],r["V"],r["Vmin"])==(y,j,L,V,v0)
            nchecks+=1
            a,b=y[j:j+2]
            paths={z: list(zip([*y[:j+1],z,*y[j+1:]], [*y[:j+1],z,*y[j+1:]][1:])) for z in range(-40,41)}
            length=[2]*4; length[j:j+2]=[1,1]
            valid=[z for z,edges in paths.items() if sum(abs(x-u) for x,u in edges)<=V]
            joint=[z for z in valid if all(abs(x-u)/l<=L for (x,u),l in zip(paths[z],length))]
            assert valid and joint
            assert r["variation_envelope"]==[valid[0],valid[-1]]
            assert r["joint_envelope"]==[joint[0],joint[-1]]
            nchecks+=3
            tighter+=valid!=joint; ident+=len(joint)==1
            for w,z in zip(r["extremizers"],[joint[0],joint[-1]]):
                assert w["midpoint"]==z
                assert w["path"]==y[:j+1]+[z]+y[j+1:]
                steps=[v-u for u,v in paths[z]]
                assert w["positive"]==sum(x for x in steps if x>0)
                assert w["negative"]==-sum(x for x in steps if x<0)
                nchecks+=4
            for h in [-2,0,2]:
                s="ABOVE" if all(z>h for z in joint) else "BELOW" if all(z<h for z in joint) else "AMBIGUOUS"
                assert r["statuses"][str(h)]==s
                states[s]+=1; nchecks+=1
            z=r["outside_witness"]
            assert abs(z-a)+abs(z-b)>V-v0+abs(b-a) and max(abs(z-a),abs(z-b))>L
            nchecks+=1
        assert dict(states)=={k:v for k,v in d["status_counts"].items() if v}
        assert (tighter,ident)==(d["strictly_tighter_joint"],d["point_identified_joint"])
        nchecks+=2
    for ln in (ROOT/"GEL.sha256").read_text().splitlines():
        expect,path=ln.split(maxsplit=1)
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==expect
        nchecks+=1
    out={"status":"PASS","assertions":nchecks,"exact_replay_sha256":hashlib.sha256((ROOT/"results.json").read_bytes()).hexdigest()}
    (ROOT/"audit.json").write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
    print(out)
if __name__=="__main__":
    check()
