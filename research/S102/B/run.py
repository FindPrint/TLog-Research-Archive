import argparse, hashlib, itertools, json, math, random, sys
from pathlib import Path
from decimal import Decimal as D,localcontext
from collections import Counter
from contract import compare, design, qualify, pred, t_of

def bank():
    rows=[]
    for r,(lo,hi),eps,form in itertools.product([1,1.015,1.4,3,12,.7,.08],[(6,17),(8,48),(16,96)],[.0002,.003,.03,.12],["POWER","MARGINAL","THIRD"]):
        des=design(r,lo,hi,range(lo+1,hi))
        assert float(des["J_continuous"])>=float(des["J_midpoint"])-1e-13
        assert float(des["J_continuous"])>=float(des["J_discrete"])-1e-13
        seed=int.from_bytes(hashlib.sha256(f"S102-B|{r}|{lo}|{hi}|{eps}|{form}".encode()).digest()[:8],"little")
        rng=random.Random(seed)
        draws=[(rng.uniform(-3,3),*[rng.uniform(-eps,eps) for _ in range(3)]) for _ in range(32)]
        for place in ["continuous","midpoint","discrete","discrete_midpoint"]:
            L=float(des[place]);t=math.log(L/lo)/math.log(hi/lo)
            J=math.log1p(t*(r-1))-t*math.log(r)
            for hidden in [False,True]:
                counts=Counter();excluded=0;wrong=0;cover=0
                for i,(a,e0,e1,e2) in enumerate(draws):
                    c=a-math.log(r)
                    p=(1-t)*a+t*c; h=a-math.log1p(t*(r-1))
                    b=p if form=="POWER" else h if form=="MARGINAL" else (p+h)/2+(2.5*eps if i%2 else .15*J)
                    shift=(h-b if form=="POWER" else p-b if form=="MARGINAL" else 0) if hidden else 0
                    y=[a+e0,b+e1+shift,c+e2]
                    iv=[(math.exp(v-eps),math.exp(v+eps)) for v in y]
                    cover+=int(all(x<=math.exp(v)<=z for (x,z),v in zip(iv,[a,b,c])))
                    res=compare([lo,L,hi],iv);counts[res["status"]]+=1
                    if form!="THIRD":
                        excluded+=not res["models"][form]["compatible"]
                        wrong+=res["status"]==("POWER_ONLY" if form=="MARGINAL" else "MARGINAL_ONLY")
                if not hidden and form!="THIRD":assert excluded==0 and cover==32
                rows.append(dict(r=r,L=[lo,L,hi],eps=eps,form=form,placement=place,hidden=hidden,J=J,counts=counts,excluded=excluded,wrong_only=wrong,covered=cover))
    return rows

def audit():
    checks=0
    for r in ["1","1.000000000000001","1.1","100",".01","1e-100","1e100"]:
        for scales in [["1","1.000000000001","2"],["1e-299","1e-10","1e299"],["1","1.99999999999","2"]]:
            with localcontext() as ctx:
                ctx.prec=150
                a=D("2").ln(); c=(D("2")/D(r)).ln();t=t_of(scales)
                for mode in ("POWER","MARGINAL"):
                    b=pred(a,c,t,mode)
                    iv=[(v.exp()*(1-D("1e-12")),v.exp()*(1+D("1e-12"))) for v in [a,b,c]]
                    # Decimal numbers are passed directly for the oracle comparison.
                    low=compare(scales,iv); high=compare(scales,iv,precision=180)
                    assert low["models"][mode]["compatible"] and low["status"]==high["status"];checks+=1
                    for scale in [D("1e-1"),D("1e1")]:
                        # Keep scaling inside exponent envelope.
                        ss=[D(s)*scale for s in scales]
                        for qscale in [D("1e-50"),D("1e50")]:
                            trans=[(x*qscale,y*qscale) for x,y in iv]
                            assert compare(ss,trans)["status"]==low["status"];checks+=1
    return checks

def main():
    p=argparse.ArgumentParser();p.add_argument("--output",required=True);p.add_argument("--audit-only",action="store_true");args=p.parse_args()
    data={"audit":audit(),"physical_certified":False}
    if not args.audit_only:
        rows=bank();data["rows"]=rows
        summary={}
        for row in rows:
            key="|".join(map(str,[row["placement"],row["form"],row["hidden"]]))
            val=summary.setdefault(key,Counter())
            val.update(row["counts"]);val.update({"excluded":row["excluded"],"wrong_only":row["wrong_only"],"covered":row["covered"]})
        data["summary"]=summary
    Path(args.output).write_text(json.dumps(data,indent=2,sort_keys=True)+"\n")
if __name__=="__main__":main()
