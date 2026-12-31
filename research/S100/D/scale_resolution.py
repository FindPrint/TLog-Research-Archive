"""S100-D: deterministic diagnostic of log-scale curvature; no model selection."""
import argparse
import csv
import itertools
import json
import math
from pathlib import Path

def gap(y, t):
    return (1-t)*y[0]+t*y[2]-y[1]

def harmonic_gap(a, b, t):
    # a,b are log end points; evaluate log(sum weights exp(-logs))
    m=max(-a,-b)
    return (1-t)*a+t*b+m+math.log((1-t)*math.exp(-a-m)+t*math.exp(-b-m))

def bound(intervals,t):
    (a,A),(b,B),(c,C)=intervals
    return [(1-t)*a+t*c-B,(1-t)*A+t*C-b]

def audits():
    n=0
    def check(value):
        nonlocal n
        assert value
        n+=1
    for t,a,b in itertools.product([.1,.25,.5,.75,.9],[-6,-2,0,2,6],[-6,-2,0,2,6]):
        p=(1-t)*a+t*b
        hm=-math.log((1-t)*math.exp(-a)+t*math.exp(-b))
        j=harmonic_gap(a,b,t)
        check(abs(gap([a,p,b],t))<1e-12)
        check(abs(gap([a,hm,b],t)-j)<1e-12)
        check(j>=-1e-12)
        check(abs(j)<1e-12 if a==b else j>0)
        if t==.5: check(abs(j-math.log(math.cosh((a-b)/2)))<1e-12)
        for eps in [.001,.02,.1]:
            intervals=[(v-eps,v+eps) for v in (a,hm,b)]
            lo,hi=bound(intervals,t)
            for q in itertools.product(*intervals):
                check(lo-1e-12<=gap(q,t)<=hi+1e-12)
                check(abs(gap(q,t)-j)<=2*eps+1e-12)
    for d,t in itertools.product(range(1,11),[.1,.5,.9]):
        u=[math.log(q) for q in [.4,.5,.6]]
        x=[math.log(q) for q in [.7,.8,1.1]]
        g=[math.log(3)+v-d*w for v,w in zip(u,x)]
        check(abs(gap(g,t)-(gap(u,t)-d*gap(x,t)))<1e-12)
    return n

def read_rows(path):
    with open(path,newline="") as f:
        return list(csv.DictReader(f))

def value(row,key):
    try:
        v=float(row[key])
        return v if math.isfinite(v) and v>0 else None
    except (KeyError,TypeError,ValueError):
        return None

def evaluate(rows):
    out=[]
    groups={}
    for r in rows:
        if r.get("regime","critical")!="critical": continue
        groups.setdefault(int(r["D"]),[]).append(r)
    for d,group in sorted(groups.items()):
        for triplet in itertools.combinations(sorted(group,key=lambda r:int(r["L"])),3):
            L=[int(r["L"]) for r in triplet]
            rec={"D":d,"L":L,"splits":[r.get("split") for r in triplet],
                 "status":"QUALIFIED","fields":{}}
            if any(r.get("qualified") not in ("1","True","true") for r in triplet) or not L[0]<L[1]<L[2]:
                rec["status"]="REFUSED_UNQUALIFIED_OR_DUPLICATE";out.append(rec);continue
            t=math.log(L[1]/L[0])/math.log(L[2]/L[0])
            rec["t"]=t
            for key in ["g4","binder","xi_over_L"]:
                v=[value(r,key) for r in triplet]
                if None in v:
                    rec["fields"][key]={"status":"REFUSED_INVALID"};continue
                y=[math.log(q) for q in v]
                j=gap(y,t)
                j_marg=harmonic_gap(y[0],y[2],t)
                field={"status":"POINT_ONLY","J":j,"endpoint_marginal_J":j_marg,
                       "ratio_extremes":v[0]/v[2],
                       "power_pred_middle":math.exp((1-t)*y[0]+t*y[2]),
                       "marginal_pred_middle":1/((1-t)/v[0]+t/v[2]),
                       "uniform_log_error_threshold_sufficient":j_marg/4}
                intervals=[(value(r,key+"_ci_lo"),value(r,key+"_ci_hi")) for r in triplet]
                if all(a is not None and b is not None and a<=b for a,b in intervals):
                    bb=bound([(math.log(a),math.log(b)) for a,b in intervals],t)
                    field.update(status="MARGINAL_ENVELOPE_NOT_JOINT_CI",J_envelope=bb,
                                 envelope_includes_zero=bb[0]<=0<=bb[1])
                rec["fields"][key]=field
            f=rec["fields"]
            if all("J" in f[k] for k in ["g4","binder","xi_over_L"]):
                rec["decomposition_residual"]=f["g4"]["J"]-f["binder"]["J"]+d*f["xi_over_L"]["J"]
                if abs(rec["decomposition_residual"])>1e-10:
                    rec["status"]="REFUSED_INCONSISTENT_DEFINITION"
            out.append(rec)
    return out

def main():
    p=argparse.ArgumentParser()
    p.add_argument("inputs",nargs="*")
    p.add_argument("--output",required=True)
    args=p.parse_args()
    result={"assertions":audits(),"design":[{"end_ratio":r,"J_mid":math.log(math.cosh(math.log(r)/2)),
        "log_epsilon_for_uniform_separation":math.log(math.cosh(math.log(r)/2))/4}
        for r in [1.1,1.2,1.5,2,3,4,8,16]],
        "results":{Path(x).name+f":{i}":evaluate(read_rows(x)) for i,x in enumerate(args.inputs)}}
    Path(args.output).write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
if __name__=="__main__":main()
