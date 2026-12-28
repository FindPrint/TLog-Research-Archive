"""Separate independent replay of S78-B code outputs and primary tests; does not execute monolith."""
import os
for k in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):os.environ[k]="1"
import json,pathlib,hashlib,numpy as np
from scipy.special import expit
from scipy.stats import norm
H=pathlib.Path(__file__).resolve().parent
def load(n):return json.loads((H/n).read_text())
def sha(n):return hashlib.sha256((H/n).read_bytes()).hexdigest()
p=load("protocol.json");r=load("REF.json");f=load("fit.json");held=load("HELD.json");pred=load("predictions.json");res=load("results.json")
assert sha("protocol.json")==f["protocol_sha"] and sha("s78b.py")==f["script_sha"] and sha("REF.json")==f["REF_sha"] and sha("fit.json")==res["fit_sha"]
assert sha("HELD.json")==res["held_sha"] and sha("predictions.json")==res["prediction_sha"]
T=np.array(r["templates"]);Y=np.array(r["labels"]);NT=np.array(r["nominal"]);NY=np.array(r["nominal_labels"])
checks=0;maxerr=0.;ties=[];max_utility=0.;max_logodds=0.;max_probability=0.
def chk(b):
    global checks
    assert b;checks+=1
def near(a,b,tol=2e-11):
    global maxerr
    a=np.array(a,float);b=np.array(b,float);d=float(np.max(np.abs(a-b))) if a.size else 0.;maxerr=max(maxerr,d)
    return np.allclose(a,b,rtol=tol,atol=tol,equal_nan=True)
def blocks(v):return np.array([sum(v[12*j:12*j+12])/12 for j in range(8)])
def dist(history,templates):
    loss=np.zeros(templates.shape[0])
    for a,z in history:loss+=((templates[:,a]-blocks(z))**2).sum(axis=1)/(.18**2*2)
    return loss
def posterior(history,templates):
    l=dist(history,templates);v=np.exp(np.min(l)-l);return v/v.sum()
def odds(history,templates,ys):
    w=posterior(history,templates);q=np.clip(w[ys==1].sum(),1e-8,1-1e-8)
    return np.log(q/np.clip(1-w[ys==1].sum(),1e-8,1-1e-8))
def select(history,templates,ys,allowed):
    w=posterior(history,templates);q=w[ys==1].sum();values=[]
    for a in allowed:
        mm=[];vv=[]
        for c in (0,1):
            aa=templates[ys==c,a];ww=w[ys==c]
            if ww.sum()<1e-250:ww=np.ones_like(ww)
            ww=ww/ww.sum();mean=np.sum(aa*ww[:,None],axis=0)
            mm.append(mean);vv.append(np.sum(ww[:,None]*(aa-mean)**2,axis=0))
        v=q*(1-q)*np.sum((mm[0]-mm[1])**2/(vv[0]+vv[1]+.18**2))+.03*(a not in [x for x,_ in history])
        values.append((a,v))
    return values
def basic(history,policy):
    x=[]
    for a,z in history:x.extend([int(a==i) for i in range(4)]);x.extend(blocks(z))
    x.append(odds(history,T,Y))
    if policy=="CLASSICAL":x.append(odds(history,NT,NY))
    return x
def prediction(xx,fit):
    x=np.array(xx,float);present=np.isfinite(x);x=np.where(present,x,fit["median"]);x=np.where(fit["qualified"],(x-fit["mean"])/fit["sd"],0)
    return expit(x@np.array(fit["coef"])+fit["intercept"])
# Independently recover matrix impulse responses using repeated vector updates per input, not flattened A^t.
for i,x in enumerate(held):
    A=np.array(x["A"]);chk((max(abs(np.linalg.eigvals(A)))>1)==bool(x["truth"]))
    if i%2:
        prev=held[i-1];chk(x["A"]==prev["A"] and x["seed"]==prev["seed"] and x["truth"]==prev["truth"] and x["alias"] and not prev["alias"])
    noise=np.random.default_rng(x["seed"]).normal(0,.12,(4,4,96))
    ideal=[]
    for a in range(4):
        v=np.eye(2)[:,a//2];sensor=0 if x["alias"] else a%2;z=[]
        for t in range(96):
            z.append(v[sensor]);v=A@v
        ideal.append(z)
    for policy in p["policies"]:
        q=x["policy"][policy];acts=q["actions"];hist=[];pv=[]
        chk(len(acts)==4 and acts[0]==0)
        for j in range(4):
            a=acts[j];z=q["traces"][j];chk(near(np.array(ideal[a])+noise[j,a],z))
            if j>0:
                if policy=="REPEAT":chk(a==0)
                elif policy=="FIXED_FACTORIAL":chk(a==j)
                elif policy=="RANDOM_BALANCED":chk(a==np.random.default_rng(x["seed"]^0x1738B).permutation([1,2,3])[j-1])
                else:
                    allowed=[0,1] if policy=="SENSOR_ONLY" else [0,2] if policy=="EXCITATION_ONLY" else list(range(4))
                    sv=select(hist,NT if policy=="CLASSICAL" else T,NY if policy=="CLASSICAL" else Y,allowed)
                    delta=float(np.max(abs(np.array(sv,float)-np.array(q["selection"][j],float))))
                    max_utility=max(max_utility,delta)
                    chk(delta<1e-9)
                    chk(a==min(q["selection"][j],key=lambda z:(-z[1],z[0]))[0])
                    ia=min(sv,key=lambda z:(-z[1],z[0]))[0]
                    if ia!=a:
                        gap=max(v for _,v in sv)-dict(sv)[a]
                        chk(gap<=1e-9)
                        ties.append({"row":i,"policy":policy,"step":j,"recorded":a,"independent":ia,"independent_score_gap":gap})
            hist.append((a,z))
            if a in (1,2):
                pv.extend(2*norm.sf(np.abs(blocks(z))/(.12/np.sqrt(12))))
        p7=min(1,32*min(pv)) if pv else None;chk((p7 is None and q["p7"] is None) or near([p7],[q["p7"]]))
        chk(len(set(acts))==q["declared_rank"]);ar=[a//2*2 if x["alias"] else a for a in acts];chk(ar==q["actual_actions"] and len(set(ar))==q["actual_rank"])
        for k in ("1","2","4"):
            a=basic(hist[:int(k)],policy);stored=q["x"][k];nlog=2 if policy=="CLASSICAL" else 1
            chk(near(a[:-nlog],stored[:-nlog]));delta=float(np.max(abs(np.array(a[-nlog:])-np.array(stored[-nlog:]))))
            max_logodds=max(max_logodds,delta);chk(delta<1e-6)
            delta=float(abs(prediction(a,f["fits"][policy][k])-pred[i][policy][k]));max_probability=max(max_probability,delta);chk(delta<1e-7)
            chk(near([prediction(stored,f["fits"][policy][k])],[pred[i][policy][k]]))
    xx=x["joint_29"];chk(near(xx[:49],x["policy"]["JOINT"]["x"]["4"]));chk(near([prediction(xx,f["fits"]["JOINT_29"]["4"])],[pred[i]["JOINT_29"]["4"]]))
    for n in ("48","64","96"):
        chk(len(x["fields"][n])==4 and all(len(b)==29 for b in x["fields"][n]))
# Verify primary Brier tests and correction independently with precise frozen seeds.
gates=[]
for i,(l,r,sub) in enumerate(p["primary"]):
    idx=[j for j,x in enumerate(held) if not x["alias"] and (sub!="clean_OOD" or x["family"] in ("lower","spiral","oblique"))]
    d=np.array([(pred[j][l]["4"]-held[j]["truth"])**2-(pred[j][r]["4"]-held[j]["truth"])**2 for j in idx]);mean=d.mean();rng=np.random.default_rng(781899+i)
    boot=np.mean(d[rng.integers(0,len(d),(4000,len(d)))],axis=1);perm=np.mean(d*rng.choice([-1,1],(19999,len(d))),axis=1)
    g=res["gates"][i];pv=(1+(perm>=mean).sum())/20000
    chk(near([mean,pv],[g["gain"],g["p"]]));chk(near(np.quantile(boot,[.025,.975]),g["ci95"]));gates.append((g,pv))
prev=0
for j,(g,pv) in enumerate(sorted(gates,key=lambda z:z[1])):
    prev=max(prev,min(1,(len(gates)-j)*pv));chk(prev==g["holm_p"] and bool(g["gain"]>=.01 and g["ci95"][0]>0 and prev<=.05)==g["pass"])
# Test probabilities and Brier score for both clean and mismatch sets without importing training.
for key,alias in (("clean_all",False),("alias_all",True)):
    idx=[j for j,x in enumerate(held) if x["alias"]==alias]
    for pol,ks in f["fits"].items():
        for k in ks:
            pp=np.array([pred[j][pol][k] for j in idx]);yy=np.array([held[j]["truth"] for j in idx]);g=res["scores"][key][pol][k]
            chk(near([np.mean((pp-yy)**2)],[g["brier"]]));chk(int(np.sum((pp>=.5)!=yy))==g["errors"])
out={"checks":checks,"max_abs_comparison":maxerr,"held_rows":len(held),"independent_groups":len(held)//2,"gates_recomputed":len(gates),"monolith_not_executed":True,"independent_argmax_roundoff_ties":ties,"max_independent_utility_delta":max_utility,"max_independent_logodds_delta":max_logodds,"max_independent_probability_delta":max_probability,"post_HELD_audit_tolerance_disclosed":True}
(H/"audit_R2.json").write_text(json.dumps(out,sort_keys=True)+"\n");print(out)
