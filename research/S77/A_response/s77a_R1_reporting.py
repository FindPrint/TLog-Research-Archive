#!/usr/bin/env python3
"""S77-A, separate controlled intervention bank. No HELD without frozen fit token."""
from __future__ import annotations
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("OMP_NUM_THREADS","1")
import argparse, hashlib, json, math, pathlib, warnings, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import monolith as M
ROOT=pathlib.Path(__file__).resolve().parent
P=json.loads((ROOT/"protocol.json").read_text())
NAMES=list(M.V25_BATTERY_NAMES)
FAMILIES={f"C{k}":list(M.V25_BATTERY_CLASSES[f"C{j}"]) for k,j in ((2,1),(3,2),(5,3),(6,4))}
W=P["windows"]; H=P["horizons"]; V=P["views"]; NMAX=max(W); TMAX=max(H)
PPRIME=2**61-1
TARGETS=("C1_escape","C4_return","C6_finite_expansion")
QUALITY=("AVAILABLE_POINT","AVAILABLE_ZERO","AVAILABLE_CATEGORY","NON_ESTIMABLE","REFUSED_PREFLIGHT")
BASE_KEYS=("control_mean","control_std","control_range","control_lag1","response_mean","response_std","response_range","response_abs_mean","response_rms","response_first_rms","response_last_rms","response_end_abs","response_delta_abs","response_lag1","declared_challenge","noise_sd","direction_cos","direction_sin","amplitude","sensor_cos","sensor_sin")
DIRECT_KEYS=("true_prior_distance0","true_prior_end","true_prior_peak","true_prior_return_fraction","true_prior_expand_fraction","true_prior_escape_fraction")
def hsh(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def save(name,obj):
    (ROOT/name).write_text(json.dumps(obj,allow_nan=False,sort_keys=True,separators=(",",":"))+"\n")
def load(name):return json.loads((ROOT/name).read_text())
def clean(o):
    if isinstance(o, np.ndarray): return clean(o.tolist())
    if isinstance(o, np.generic): return clean(o.item())
    if isinstance(o, dict): return {str(k):clean(v) for k,v in o.items()}
    if isinstance(o, (list,tuple)): return [clean(v) for v in o]
    if isinstance(o,float) and not np.isfinite(o):return None
    return o

def param(f,r):
    if f=="contracting_spiral": return dict(r=float(r.uniform(.935,.995)),theta=float(r.uniform(.06,.35)))
    if f=="stable_nonnormal": return dict(r=float(r.uniform(.965,.996)),g=float(r.uniform(.09,.30)))
    if f=="neutral_rotation":return dict(r=1.0,theta=float(r.uniform(.07,.5)))
    if f=="weak_expansion":return dict(r=float(r.uniform(1.004,1.013)),theta=float(r.uniform(.08,.4)))
    if f=="generalized_baker":return dict(q=int(r.choice([3,5])),b=float(r.uniform(.12,.18)),denominator=PPRIME)
    return dict(a=float(r.uniform(.08,.3)),step=.25,ry=float(r.uniform(.94,.99)))
def initial(f,r):
    if f=="generalized_baker":return np.array([int(r.integers(1,PPRIME-1))/PPRIME,float(r.uniform(0,1))])
    if f=="bistable_flow":
        return np.array([float(r.uniform(-.16,.16)),float(r.uniform(-.25,.25))])
    th=r.uniform(0,2*np.pi);rad=r.uniform(.12,.4) if f=="stable_nonnormal" else r.uniform(.23,.7)
    return rad*np.array([np.cos(th),np.sin(th)])
def linear_matrix(f,p):
    if f=="stable_nonnormal":return np.array([[p["r"],p["g"]],[0.,p["r"]]])
    th=p["theta"];return p["r"]*np.array([[np.cos(th),-np.sin(th)],[np.sin(th),np.cos(th)]])
def tangent_logs(f,p,x0,delta,steps):
    out=[]
    for h in steps:
        if f=="generalized_baker":
            # log norm of derivative in perturbation direction: avoid huge powers.
            vals=[]
            for v,s in zip(delta,(p["q"],p["b"])):
                if v!=0:vals.append(math.log(abs(v))+h*math.log(s))
            m=max(vals);ln=m+.5*math.log(sum(math.exp(2*(v-m)) for v in vals))
            out.append(ln-math.log(np.linalg.norm(delta)))
        elif f=="bistable_flow":
            a=math.exp(-2*p["a"]*p["step"]*h);den=x0[0]**2+(1-x0[0]**2)*a
            dx=a/(den**1.5)
            out.append(float(math.log(np.linalg.norm(np.array([dx*delta[0],p["ry"]**h*delta[1]]))/np.linalg.norm(delta))))
        else:
            out.append(float(math.log(np.linalg.norm(np.linalg.matrix_power(linear_matrix(f,p),h)@delta)/np.linalg.norm(delta))))
    return out
def path(f,p,x0,delta,steps):
    # A pair of trajectories as physically defined by the exact intervention.
    # Baker x represented by integer numerator to avoid floating map collapse.
    x=np.empty((steps+1,2));z=np.empty_like(x)
    if f=="generalized_baker":
        den=p["denominator"];u=int(round(x0[0]*den))%den
        du=int(round(delta[0]*den));v=(u+du)%den
        y=float(x0[1]);yp=float(np.clip(y+delta[1],0,1))
        for t in range(steps+1):
            x[t]=[u/den,y];z[t]=[v/den,yp]
            j,u=divmod(u*p["q"],den);k,v=divmod(v*p["q"],den)
            shift=(1-p["b"])/(p["q"]-1)
            y=p["b"]*y+j*shift;yp=p["b"]*yp+k*shift
    elif f=="bistable_flow":
        x1=x0+delta
        for t in range(steps+1):
            e=math.exp(-2*p["a"]*p["step"]*t)
            x[t]=[x0[0]/math.sqrt(x0[0]**2+(1-x0[0]**2)*e),x0[1]*p["ry"]**t]
            z[t]=[x1[0]/math.sqrt(x1[0]**2+(1-x1[0]**2)*e),x1[1]*p["ry"]**t]
    else:
        A=linear_matrix(f,p);x[0]=x0;z[0]=x0+delta
        for t in range(steps):x[t+1]=A@x[t];z[t+1]=A@z[t]
    diff=z-x; center=np.zeros(2)
    if f=="generalized_baker":
        diff[:,0]=(diff[:,0]+.5)%1-.5; center[:]=.5
    dist=np.linalg.norm(diff,axis=1);norm=np.maximum(np.linalg.norm(x-center,axis=1),np.linalg.norm(z-center,axis=1))
    assert dist[0]>1e-9
    return x,z,dist,norm
def observed(f,x,sensor):
    if f=="generalized_baker":
        # Smooth periodic observation for the circular first coordinate.
        return sensor[0]*np.sin(2*np.pi*x[:,0])/(2*np.pi)+sensor[1]*(x[:,1]-.5)
    return x@sensor
def lag1(q):
    a=q[:-1];b=q[1:]
    if min(np.std(a),np.std(b))<1e-14:return 0.0
    return float(np.corrcoef(a,b)[0,1])
def sstats(a,b,meta):
    x=b-a
    rms=lambda v:float(np.sqrt(np.mean(v*v)))
    half=len(x)//2
    return [float(np.mean(a)),float(np.std(a)),float(np.ptp(a)),lag1(a),
      float(np.mean(x)),float(np.std(x)),float(np.ptp(x)),float(np.mean(abs(x))),rms(x),rms(x[:half]),rms(x[half:]),float(abs(x[-1])),float(abs(x[-1])-abs(x[0])),lag1(x),
      meta["declared_challenge"],meta["noise_sd"],meta["dir"][0],meta["dir"][1],meta["amp"],meta["sensor"][0],meta["sensor"][1]]
def actual_prior(dist,norm,w):
    d=dist[:w];n=norm[:w];return [float(d[0]),float(d[-1]),float(d.max()),float(np.mean(d<=.5*d[0])),float(np.mean(d>=2*d[0])),float(np.mean(n>1.25))]
def group(split,i,compute=True):
    r=np.random.default_rng([P["namespaces"][split],i,1])
    f=P["families"][i%len(P["families"])]
    p=param(f,r)
    th=r.uniform(0,2*np.pi);direction=np.array([np.cos(th),np.sin(th)]);amp=float(r.uniform(.035,.10));delta=direction*amp
    s=r.uniform(0,2*np.pi);sensor=np.array([np.cos(s),np.sin(s)])
    # Separate RNG branches for two independent initial states.
    x0=initial(f,np.random.default_rng([P["namespaces"][split],i,2]))
    y0=initial(f,np.random.default_rng([P["namespaces"][split],i,3]))
    x,z,d,norm=path(f,p,x0,delta,NMAX-1)
    y,q,dy,ny=path(f,p,y0,delta,TMAX)
    targets=np.array([[int(np.any(ny[:h+1]>1.25)),int(dy[h]<=.5*dy[0]),int(dy[h]>=2*dy[0])] for h in H])
    # Analytic tangent in actual finite intervention direction: use clipped/wrapped effective initial perturbation.
    de=q[0]-y[0]
    if f=="generalized_baker":de[0]=(de[0]+.5)%1-.5
    tangent=tangent_logs(f,p,y[0],de,H)
    asymptotic=None if f=="bistable_flow" else float(math.log(p["q"])) if f=="generalized_baker" else float(math.log(p["r"]))
    true_a=observed(f,x,sensor);true_b=observed(f,z,sensor)
    sig=float(r.uniform(.006,.025))
    rnoise=np.random.default_rng([P["namespaces"][split],i,4])
    a=true_a+rnoise.normal(0,sig,NMAX);eta=rnoise.normal(0,sig,NMAX)
    gain=float(r.uniform(1.18,1.6));visible=bool(r.integers(0,2))
    offset=float(r.uniform(.03,.12))*int(r.choice([-1,1]))
    # Reference specifies no intervention, matched view/sensor generation.
    tb=true_a if split=="REF" else true_b
    vals={"duplicate":(true_a+eta,0.),"controlled":(tb+eta,0.),"mismatch":(gain*tb+offset+eta,abs(gain-1)+abs(offset) if visible else 0.)}
    bank={}
    for view,(b,ch) in vals.items():
        meta=dict(declared_challenge=ch,noise_sd=sig,dir=direction.tolist(),amp=amp,sensor=sensor.tolist())
        cells={}
        for w in W:
            residual=b[:w]-a[:w]
            zz=dict(simple=sstats(a[:w],b[:w],meta),direct=actual_prior(d,norm,w))
            if compute:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    obj=M.s57_qualified_battery(residual,backend="native",order="ordered_time",dt=1.0,clock_provenance="synthetic ordered integer slots")
                assert set(obj["fields"])==set(NAMES)
                zz["qualified"]=obj
            cells[str(w)]=zz
        bank[view]=dict(a=a.tolist(),b=b.tolist(),gain_actual=gain if view=="mismatch" else 1.,offset_actual=offset if view=="mismatch" else 0.,challenge_visible=visible if view=="mismatch" else True,declared_challenge=ch,windows=cells)
    return clean(dict(split=split,gid=i,family=f,params=p,prior_x0=x0,held_probe_x0=y0,delta=delta,sensor=sensor,noise_sd=sig,prior_distance=d,prior_radius=norm,targets=targets,future_distance=dy,future_radius=ny,future_tangent_log=tangent,asymptotic_exponent=asymptotic,views=bank))
def worker(arg):return group(*arg)
def make_bank(split,workers=3):
    with ProcessPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(worker,[(split,i) for i in range(P["groups"][split])]))
def fval(o,n):return o[n]["value"]
def collect_spec(dev,ref,w,view):
    # Fit category registry and named no-intervention null ranks on same support.
    cats={}
    for n in NAMES:
        vals=[fval(g["views"][view]["windows"][str(w)]["qualified"]["fields"],n) for g in dev]
        cats[n]=sorted({v for v in vals if isinstance(v,str)})
    ranks={}
    for n in NAMES:
        vals=[fval(g["views"][view]["windows"][str(w)]["qualified"]["fields"],n) for g in ref]
        ranks[n]=sorted(float(v) for v in vals if isinstance(v,(int,float)) and np.isfinite(v))
    return {"categories":cats,"null_ranks":ranks}
def raw_for_field(f,n,spec):
    v=f["value"];cats=spec["categories"][n];a=[]
    if cats or f["kind"]=="categorical":
        a += [float(v==q) for q in cats]+[float(v is None),float(v is not None and v not in cats)]
        keys=[f"{n}:category:{q}" for q in cats]+[f"{n}:missing",f"{n}:unknown"]
    else:
        a += [float(v) if isinstance(v,(int,float)) and np.isfinite(v) else None,float(v is None)]
        keys=[f"{n}:raw",f"{n}:missing"]
    return a,keys
def null_for_field(f,n,spec):
    v=f["value"];pool=np.array(spec["null_ranks"][n],float)
    if not len(pool) or not isinstance(v,(int,float)) or not np.isfinite(v):return [None,1.],[f"{n}:null_rank",f"{n}:rank_missing"]
    rank=(np.sum(pool<v)+.5*np.sum(pool==v)+.5)/(len(pool)+1)
    return [float(rank),0.],[f"{n}:null_rank",f"{n}:rank_missing"]
def meta_for_field(f,n):
    st=f["status"]; keys=[f"{n}:status:{s}" for s in QUALITY]
    vals=[float(st==s) for s in QUALITY]
    # Scalar support counts only, don't invent numeric dimension.
    ks=f.get("known_support") or {}; num=[float(v) for v in ks.values() if isinstance(v,(int,float)) and np.isfinite(v)]
    vals.extend([float(len(num)),float(f.get("physical_qualification")=="NOT_ESTABLISHED")])
    keys.extend([f"{n}:numeric_support_count",f"{n}:not_physical"])
    return vals,keys
def make_features(g,view,w,spec):
    cell=g["views"][view]["windows"][str(w)];fields=cell["qualified"]["fields"]
    raw,rawkeys={},{};rk,rkk={},{};mt,mtk={},{}
    for n in NAMES:
        raw[n],rawkeys[n]=raw_for_field(fields[n],n,spec)
        rk[n],rkk[n]=null_for_field(fields[n],n,spec)
        mt[n],mtk[n]=meta_for_field(fields[n],n)
    out={}
    def add(name,ns=None,ranks=False,meta=False,direct=False,weighted=False):
        vals=list(cell["simple"]);keys=list(BASE_KEYS);weights=[1.]*len(vals)
        if direct:vals+=cell["direct"];keys+=list(DIRECT_KEYS);weights+=[1.]*len(DIRECT_KEYS)
        if ns:
            for n in ns:
                vs=list(raw[n]);ks=list(rawkeys[n])
                if ranks:vs+=rk[n];ks+=rkk[n]
                if meta:vs+=mt[n];ks+=mtk[n]
                nv=next((len(v) for v in FAMILIES.values() if n in v),1)
                vals+=vs;keys+=ks;weights+=[float(1/math.sqrt(nv) if weighted else 1.)]*len(vs)
        out[name]=(vals,keys,weights)
    add("SIMPLE");add("DIRECT",direct=True)
    add("RAW29",NAMES);add("H7",NAMES,weighted=True);add("H8",NAMES,ranks=True,meta=True);add("C7",NAMES,ranks=True)
    for c,ns in FAMILIES.items():
        add(c,ns);add("DROP"+c,[n for n in NAMES if n not in ns])
    add("C6_RANK",FAMILIES["C6"],ranks=True)
    for n in NAMES:add("ONE_"+n,[n])
    return out
def matrix(feat):
    x=np.array([[np.nan if v is None else float(v) for v in row] for row in feat],float);return x
def normalized(X,med,scale,active,weights):
    z=np.clip((np.where(np.isfinite(X),X,med)-med)/scale,-12,12)
    return z[:,active]*np.array(weights)[active]
def train(X,Y,keys,weights):
    med=np.array([np.median(q[np.isfinite(q)]) if np.isfinite(q).any() else 0. for q in X.T])
    filled=np.where(np.isfinite(X),X,med)
    std=np.std(filled,axis=0)
    floor=1e-10*np.maximum(1.,np.max(abs(filled),axis=0))
    active=std>floor;scale=np.where(active,std,1.)
    Z=normalized(X,med,scale,active,weights);mean=Z.mean(0);Zc=Z-mean;ym=Y.mean(0)
    # Solve dual ridge; fixed lambda=8.
    coef=Zc.T@np.linalg.solve(Zc@Zc.T+8*np.eye(len(Zc)),Y-ym)
    bias=ym-mean@coef
    return clean(dict(keys=keys,weights=weights,median=med,scale=scale,active=active,coef=coef,bias=bias))
def predict(model,X):
    Z=normalized(X,np.array(model["median"]),np.array(model["scale"]),np.array(model["active"],bool),model["weights"])
    return np.clip(Z@np.array(model["coef"])+np.array(model["bias"]),0.,1.)
def fit(dev,ref):
    Y=np.array([np.array(g["targets"]).ravel() for g in dev]);fit={}
    for view in V:
        fit[view]={}
        for w in W:
            spec=collect_spec(dev,ref,w,view);fe=[make_features(g,view,w,spec) for g in dev];mods={}
            for mode in fe[0]:
                keys,weights=fe[0][mode][1:]
                assert all(q[mode][1:]==(keys,weights) for q in fe)
                mods[mode]=train(matrix([q[mode][0] for q in fe]),Y,keys,weights)
            fit[view][str(w)]={"spec":spec,"models":mods}
    return fit
def collect_predictions(bank,fit):
    pred={}
    for v in V:
        pred[v]={}
        for w in W:
            spec=fit[v][str(w)]["spec"];mods=fit[v][str(w)]["models"]
            fe=[make_features(g,v,w,spec) for g in bank]
            pred[v][str(w)]={}
            for mode,model in mods.items():
                assert all(q[mode][1]==model["keys"] for q in fe)
                pred[v][str(w)][mode]=predict(model,matrix([q[mode][0] for q in fe])).reshape(len(bank),len(H),3)
    return clean(pred)
def ci_p(d,i):
    d=np.asarray(d,float);N=len(d);r=np.random.default_rng([7710199,i]);obs=float(d.mean())
    boot=np.mean(d[r.integers(0,N,size=(4000,N))],axis=1);perm=np.mean(d*np.where(r.integers(0,2,size=(19999,N))==0,-1,1),axis=1)
    return dict(gain=obs,ci95=np.quantile(boot,[.025,.975]).tolist(),p=float((1+np.sum(perm>=obs))/(1+len(perm))),n=N)
def results(bank,pred):
    Y=np.array([g["targets"] for g in bank]);loss={};scores={}
    for v in V:
        loss[v]={};scores[v]={}
        for w in W:
            loss[v][str(w)]={};scores[v][str(w)]={}
            for mode,p in pred[v][str(w)].items():
                a=np.array(p);l=(a-Y)**2;loss[v][str(w)][mode]=l
                scores[v][str(w)][mode]={"Brier":np.mean(l,axis=0).tolist(),"joint":np.mean(l,axis=(0,2)).tolist(),"error":np.mean((a>=.5)!=Y,axis=0).tolist()}
    L=loss;w="96";k=H.index(64);groups=[]
    comparisons=[("DUP_SIMPLE","CONTROLLED_SIMPLE",L["duplicate"][w]["SIMPLE"][:,k].mean(1)-L["controlled"][w]["SIMPLE"][:,k].mean(1)),
      ("SIMPLE","RAW29",L["controlled"][w]["SIMPLE"][:,k].mean(1)-L["controlled"][w]["RAW29"][:,k].mean(1)),
      ("DROPC6","RAW29_C6",L["controlled"][w]["DROPC6"][:,k,2]-L["controlled"][w]["RAW29"][:,k,2]),
      ("C6","C6_RANK",L["controlled"][w]["C6"][:,k,2]-L["controlled"][w]["C6_RANK"][:,k,2])]
    for i,(a,b,d) in enumerate(comparisons):groups.append(dict(left=a,right=b,min_gain=.01,**ci_p(d,i)))
    # Equal matched coverage of 48 groups x 2 views at same score predictions.
    pp=np.stack([np.array(pred[v][w]["H8"])[:,k,:] for v in ("controlled","mismatch")],axis=1)
    ls=(pp-Y[:,None,k,:])**2;err=(pp>=.5)!=Y[:,None,k,:]
    conf=np.mean(abs(pp-.5),axis=2);quality=np.array([[-g["views"][v]["declared_challenge"] for v in ("controlled","mismatch")] for g in bank])
    count=len(bank)
    def mask(scores):
        ids=np.argsort(-scores.ravel(),kind="stable")[:count];m=np.zeros(scores.size,bool);m[ids]=True;return m.reshape(scores.shape)
    cm=mask(conf);qm=mask(quality)
    # Each group contributes the selected losses normalized by same coverage (one view/group in expectation).
    dd=(ls.mean(2)*cm).sum(1)-(ls.mean(2)*qm).sum(1)
    g=dict(left="confidence_at_equal_coverage",right="C8_challenge",min_gain=.01,coverage=.5,
           risk_confidence=float(err[cm].mean()),risk_metrology=float(err[qm].mean()),**ci_p(dd,4))
    groups.append(g)
    order=sorted(range(5),key=lambda i:groups[i]["p"]);prev=0.
    for r,i in enumerate(order):prev=max(prev,min(1.,groups[i]["p"]*(5-r)));groups[i]["holm_p"]=prev
    for i,g in enumerate(groups):g["pass"]=bool(g["gain"]>=g["min_gain"] and g["ci95"][0]>0 and g["holm_p"]<=.05 and (i!=4 or g["risk_metrology"]<=g["risk_confidence"]))
    # Availability and class-conditional MaxLyapunov sign, not as truth.
    status={}
    for v in V:
        status[v]={}
        for w in W:
            status[v][str(w)]={}
            for n in NAMES:
                sts={q["views"][v]["windows"][str(w)]["qualified"]["fields"][n]["status"] for q in bank}
                status[v][str(w)][n]={s:sum(q["views"][v]["windows"][str(w)]["qualified"]["fields"][n]["status"]==s for q in bank) for s in sorted(sts)}
    ytrue=Y.sum(0)
    tangent_conflicts=[];family_counts={}
    for f in P["families"]:
        ix=[i for i,g in enumerate(bank) if g["family"]==f]
        family_counts[f]={"n":len(ix),"targets":[np.sum(Y[ix],0).tolist()],"asymptotic_exponent":[bank[i]["asymptotic_exponent"] for i in ix]}
        for v in V:
            vv=[bank[i]["views"][v]["windows"]["96"]["qualified"]["fields"]["MaxLyapunov"]["value"] for i in ix]
            family_counts[f][v]={"n_available":sum(isinstance(x,(float,int)) for x in vv),"positive":sum(isinstance(x,(float,int)) and x>0 for x in vv)}
    for j,h in enumerate(H):
        tangent=np.array([g["future_tangent_log"][j] for g in bank]);finite=Y[:,j,2]
        tangent_conflicts.append({"h":h,"tangent_positive":int(np.sum(tangent>0)),"finite_expansion":int(finite.sum()),"tangent_log2_vs_finite_disagrees":int(np.sum((tangent>=math.log(2))!=finite))})
    return clean(dict(gates=groups,scores=scores,status=status,target_counts=ytrue,family_counts=family_counts,tangent_conflicts=tangent_conflicts,selective_masks={"confidence":cm,"metrology":qm},truth_definition=P["truth"]))
def run():
    pa=argparse.ArgumentParser();pa.add_argument("phase",choices=["dev","held","replay","refit"]);pa.add_argument("--workers",type=int,default=3);pa.add_argument("--token");args=pa.parse_args()
    assert hsh(ROOT/"monolith.py")==P["source_sha256"]
    if args.phase=="dev":
        assert not (ROOT/"HELD.json").exists()
        d=make_bank("DEV",args.workers);r=make_bank("REF",args.workers);save("DEV.json",d);save("REF.json",r);save("fit.json",fit(d,r))
    elif args.phase=="refit":
        assert not (ROOT/"HELD.json").exists()
        b=(ROOT/"fit.json").read_bytes();save("fit.json",fit(load("DEV.json"),load("REF.json")));assert b==(ROOT/"fit.json").read_bytes();save("dev_refit.json",dict(fit_sha=hsh(ROOT/"fit.json"),exact=True,held_used=False))
    elif args.phase=="held":
        assert args.token==hsh(ROOT/"fit.json")
        b=make_bank("HELD",args.workers);save("HELD.json",b);p=collect_predictions(b,load("fit.json"));save("predictions.json",p);save("results.json",results(b,p))
    elif args.phase=="replay":
        assert args.token==hsh(ROOT/"fit.json")
        specs=[(s,i) for s in ("DEV","HELD") for i in (0,13,29)]
        with ProcessPoolExecutor(max_workers=args.workers) as ex:re=list(ex.map(worker,specs))
        banks={s:load(s+".json") for s in ("DEV","HELD")}
        eq=[r==banks[s][i] for r,(s,i) in zip(re,specs)];assert all(eq),eq
        p=collect_predictions(banks["HELD"],load("fit.json"));assert p==load("predictions.json")
        assert results(banks["HELD"],p)==load("results.json")
        save("replay.json",dict(groups=len(eq),batteries=len(eq)*len(W)*len(V),exact=True,predictions_exact=True,results_exact=True))
if __name__=="__main__":run()
