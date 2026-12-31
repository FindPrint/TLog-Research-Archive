"""Predeclared two-model scale resolution in log coordinates. Not a physical classifier."""
from pathlib import Path
from decimal import Decimal, localcontext
import argparse,csv,hashlib,itertools,json,math
import numpy as np

def prediction(a,c,t,model):
    if model=="POWER":
        return math.fsum(((1-t)*a,t*c))
    if model!="MARGINAL": raise ValueError(model)
    m=min(a,c)
    return m-math.log((1-t)*math.exp(m-a)+t*math.exp(m-c))

def dec_predict(a,c,t,model):
    with localcontext() as ctx:
        ctx.prec=80
        a,c,t=map(lambda x:Decimal(str(x)),(a,c,t))
        if model=="POWER": z=(1-t)*a+t*c
        else:
            m=min(a,c)
            z=m-((1-t)*(m-a).exp()+t*(m-c).exp()).ln()
        return z

def qualification(intervals,t):
    if len(intervals)!=3 or not 0<t<1 or not math.isfinite(t) or any(len(v)!=2 or not all(math.isfinite(x) for x in v) or v[0]>v[1] for v in intervals):
        return {"status":"INVALID","physical_certified":False}
    a,b,c=intervals
    model_data={}
    for model in ("POWER","MARGINAL"):
        lo=prediction(a[0],c[0],t,model)
        hi=prediction(a[1],c[1],t,model)
        tol=16*math.ulp(max(1.,abs(lo),abs(hi),abs(b[0]),abs(b[1])))
        compatible=lo-tol<=b[1] and b[0]<=hi+tol
        model_data[model]={"log_interval":[lo,hi],"arithmetic_margin":tol,"compatible":compatible}
    both=[m for m,v in model_data.items() if v['compatible']]
    state="AMBIGUOUS" if len(both)==2 else ("NEITHER" if not both else both[0]+"_ONLY")
    return {"status":state,"models":model_data,"physical_certified":False}

def optimum(r):
    if r==1:return .5
    return 1/math.log(r)-1/(r-1)

def J(r,t):return math.log1p(t*(r-1))-t*math.log(r)
def audit():
    n=0
    def check(ok):
        nonlocal n
        assert ok
        n+=1
    for r in [1.05,1.1,1.25,1.5,2,4,8,16]:
        t=optimum(r)
        check(0<t<1)
        check(all(J(r,t)>=J(r,k/100)-1e-13 for k in range(1,100)))
        check(abs(J(r,.5)-math.log(math.cosh(math.log(r)/2)))<2e-14)
    for a,c,t,e in itertools.product([-1000,-100,-5,0,5,100,1000],[-1000,-100,-5,0,5,100,1000],[.1,.2,.5,.8,.9],[.0001,.01,.1]):
        for mod in ("POWER","MARGINAL"):
            p=prediction(a,c,t,mod)
            q=float(dec_predict(a,c,t,mod))
            check(abs(p-q)<=16*math.ulp(max(1.,abs(p),abs(q),abs(a),abs(c))))
            iv=[(a-e,a+e),(p-e,p+e),(c-e,c+e)]
            r=qualification(iv,t)
            check(r["models"][mod]["compatible"])
            lo,hi=r["models"][mod]["log_interval"]
            for x,z in itertools.product(iv[0],iv[2]):
                true=float(dec_predict(x,z,t,mod))
                check(lo-16*math.ulp(max(1.,abs(lo),abs(a),abs(c)))<=true<=hi+16*math.ulp(max(1.,abs(hi),abs(a),abs(c))))
    for bad,t in [([(0,1)]*3,0), ([(1,0)]*3,.5), ([(0,math.inf)]*3,.5), ([(0,1)]*2,.5)]:
        check(qualification(bad,t)["status"]=="INVALID")
    return n

def bank():
    rows=[]
    for r,t,e,model,hidden in itertools.product([1.08,1.2,1.6,2.5,6],[.2,.5,.8],[.0005,.002,.01,.05,.15],["POWER","MARGINAL","THIRD"],[False,True]):
        counts={k:0 for k in ["POWER_ONLY","MARGINAL_ONLY","AMBIGUOUS","NEITHER","INVALID"]}
        actual_excluded=0;wrong=0;physical=0;all_support=0
        rng=np.random.default_rng(int.from_bytes(hashlib.sha256(f"S101-E|{r}|{t}|{e}|{model}".encode()).digest()[:8],"little"))
        for i in range(64):
            a=float(rng.uniform(-10,10));c=a-math.log(r)
            p=prediction(a,c,t,"POWER");h=prediction(a,c,t,"MARGINAL")
            b=p if model=="POWER" else (h if model=="MARGINAL" else (p+h)/2)
            noise=rng.uniform(-e,e,3)
            measured=np.array([a,b,c])+noise
            if hidden:
                # Data shifted toward other model without declaring bias.
                measured[1]+=(h-b if model=="POWER" else p-b)
            iv=[(float(x-e),float(x+e)) for x in measured]
            all_support+=int(all(lo<=q<=hi for (lo,hi),q in zip(iv,[a,b,c])))
            res=qualification(iv,t);counts[res["status"]]+=1;physical+=int(res["physical_certified"])
            if model!="THIRD":
                exclude=not res["models"][model]["compatible"];actual_excluded+=int(exclude)
                wrong+=int(res["status"]==("MARGINAL_ONLY" if model=="POWER" else "POWER_ONLY"))
        if not hidden and model!="THIRD": assert actual_excluded==0 and all_support==64
        assert physical==0
        rows.append({"r":r,"t":t,"epsilon":e,"model":model,"hidden":hidden,"counts":counts,"true_form_excluded":actual_excluded,"wrong_only":wrong,"all_intervals_cover_truth":all_support,"sufficient_nominal_separation":J(r,t)>4*e})
    return rows

def historical(path):
    rows=list(csv.DictReader(open(path,newline=""))); out=[]
    groups={}
    for r in rows:
        if r["regime"]=="critical":groups.setdefault(int(r["D"]),[]).append(r)
    for d,g in sorted(groups.items()):
        for ra,rb,rc in itertools.combinations(sorted(g,key=lambda r:int(r["L"])),3):
            rr=[ra,rb,rc]; ls=[int(x["L"]) for x in rr]
            t=math.log(ls[1]/ls[0])/math.log(ls[2]/ls[0])
            for field in ["g4","binder","xi_over_L"]:
                res={"status":"INVALID","physical_certified":False}
                if all(x["qualified"]=="1" for x in rr):
                    try:
                        iv=[(math.log(float(x[field+"_ci_lo"])),math.log(float(x[field+"_ci_hi"]))) for x in rr]
                        res=qualification(iv,t)
                    except (ValueError,KeyError,TypeError):pass
                out.append({"D":d,"L":ls,"field":field,"t":t,"envelope_not_joint_CI":True,**res})
    return out

def main():
    parser=argparse.ArgumentParser();parser.add_argument("inputs",nargs="*");parser.add_argument("--output",required=True);args=parser.parse_args()
    result={"audit_assertions":audit(),"bank":bank(),"design":[{"r":r,"t_opt":optimum(r),"J_opt":J(r,optimum(r)),"J_mid":J(r,.5),"epsilon_sufficient_opt":J(r,optimum(r))/4} for r in [1.05,1.1,1.25,1.5,2,4,8,16]],"historical":{str(i):historical(p) for i,p in enumerate(args.inputs)},"physical_certified":False}
    Path(args.output).write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
if __name__=="__main__":main()
