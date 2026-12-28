import os
for k in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):os.environ[k]="1"
import argparse,hashlib,json,math,pathlib,sys,platform,time
import numpy as np
from scipy.special import expit,logsumexp
from scipy.stats import norm
from sklearn.linear_model import LogisticRegression
HERE=pathlib.Path(__file__).resolve().parent
P=json.loads((HERE/"protocol.json").read_text())
POL=P["policies"]; N=96; SIG=.12; WIDTH=.18; ACTS=list(range(4))
def dump(n,x):
    p=HERE/n;p.write_text(json.dumps(x,indent=None,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n")
def load(n):return json.loads((HERE/n).read_text())
def sha(n):return hashlib.sha256((HERE/n).read_bytes()).hexdigest()
def finite(v):
    return bool(isinstance(v,(float,int,np.number)) and np.isfinite(v))
def mat(f,y,rng,held):
    # Independent physical mechanism; binary target defined by spectral radius, not estimated dimension.
    dominant=rng.uniform(*((.935,.991) if held else (.92,.985))) if y==0 else rng.uniform(*((1.002,1.024) if held else (1.008,1.029)))
    other=rng.uniform(.70,.90)
    if f=="diagonal":
        eig=[dominant,other] if rng.integers(2)==0 else [other,dominant];A=np.diag(eig)
    elif f=="symmetric":
        theta=rng.uniform(-np.pi,np.pi);Q=np.array([[np.cos(theta),-np.sin(theta)],[np.sin(theta),np.cos(theta)]])
        A=Q@np.diag([dominant,other])@Q.T
    elif f in ("upper","lower"):
        eig=[dominant,other] if rng.integers(2)==0 else [other,dominant]
        A=np.diag(eig);A[0,1]=rng.uniform(-.20,.20)
        if f=="lower":A=A.T
    elif f=="spiral":
        theta=rng.uniform(.015,.15)*rng.choice([-1,1]);A=dominant*np.array([[np.cos(theta),-np.sin(theta)],[np.sin(theta),np.cos(theta)]])
    elif f=="oblique":
        theta=rng.uniform(-np.pi,np.pi);Q=np.array([[np.cos(theta),-np.sin(theta)],[np.sin(theta),np.cos(theta)]])
        V=Q@np.array([[1,rng.uniform(-1.5,1.5)],[0,1]])
        A=V@np.diag([dominant,other])@np.linalg.inv(V)
    else:raise ValueError(f)
    assert (max(abs(np.linalg.eigvals(A)))>1)==bool(y)
    return A
def response(A):
    R=np.empty((4,N));powA=np.eye(2)
    for t in range(N):
        R[:,t]=powA.T.reshape(-1);powA=A@powA
    return R
def blocks(x):return np.asarray(x).reshape(-1,8,12).mean(axis=-1).reshape((*np.asarray(x).shape[:-1],8))
def groups(split):
    c=P["splits"][split];rng=np.random.default_rng(c["seed"]);m=c["groups"]//(2*len(c["families"]))
    for f in c["families"]:
        for y in (0,1):
            for _ in range(m):
                A=mat(f,y,rng,split=="HELD");seed=int(rng.integers(2**32));yield f,y,A,seed
def env(A,seed,alias=False):
    # Potential arrays internal to the observational instrument; selector never receives them.
    rr=response(A); rr=rr[[0,0,2,2]] if alias else rr
    return rr[None,:,:]+np.random.default_rng(seed).normal(0,SIG,(4,4,N))
def ref_bank():
    templates=[];classes=[];info=[]
    for f,y,A,seed in groups("REF"):
        g=env(A,seed);templates.append(blocks(g[:3]).mean(axis=0));classes.append(y);info.append([f,y,A.tolist(),seed])
    return np.array(templates),np.array(classes),info
def nominal_bank():
    # Coarse analytic model set fixed by protocol; templates are not held-specific.
    T=[];ylist=[]
    for y in (0,1):
        for f in ("diagonal","symmetric","upper"):
            for dom in ((.94,.98) if y==0 else (1.012,1.025)):
                for h in range(4):
                    ev=[dom,.82] if h%2==0 else [.82,dom]
                    if f=="diagonal":A=np.diag(ev)
                    elif f=="symmetric":
                        th=[0,np.pi/4,np.pi/2,3*np.pi/4][h];Q=np.array([[np.cos(th),-np.sin(th)],[np.sin(th),np.cos(th)]]);A=Q@np.diag(ev)@Q.T
                    else:
                        A=np.diag(ev);A[0,1]=[-.15,-.05,.05,.15][h]
                    T.append(blocks(response(A)));ylist.append(y)
    return np.array(T),np.array(ylist)
def posterior(history,T):
    lp=np.zeros(len(T))
    for a,z in history:lp-=np.sum((T[:,a,:]-blocks(z))**2,axis=-1)/(2*WIDTH**2)
    return np.exp(lp-logsumexp(lp))
def logodds(history,T,y):
    q=posterior(history,T);p=float(q[y==1].sum());return float(np.log(np.clip(p,1e-8,1-1e-8)/np.clip(1-p,1e-8,1-1e-8)))
def utility(history,T,y,allowed):
    q=posterior(history,T);p=float(q[y==1].sum());sel=[]
    used={a for a,_ in history}
    # Stable class-conditional weighting even if unconditional posterior underflows.
    for a in allowed:
        ms=[];vs=[]
        for c in (0,1):
            w=q[y==c];z=T[y==c,a,:]
            if w.sum()<1e-250:w=np.ones(len(z))
            w=w/w.sum();mean=w@z;var=w@((z-mean)**2);ms.append(mean);vs.append(var)
        val=float(p*(1-p)*np.sum((ms[0]-ms[1])**2/(vs[0]+vs[1]+WIDTH**2)))+.03*(a not in used)
        sel.append([a,val])
    return min(sel,key=lambda av:(-av[1],av[0]))[0],sel
def choose(policy,history,T,y,NT,Ny,seed):
    j=len(history)
    if j==0:return 0, []
    if policy=="REPEAT":return 0,[]
    if policy=="FIXED_FACTORIAL":return j,[]
    if policy=="RANDOM_BALANCED":return int(np.random.default_rng(seed^0x1738B).permutation([1,2,3])[j-1]),[]
    if policy=="SENSOR_ONLY":return utility(history,T,y,[0,1])
    if policy=="EXCITATION_ONLY":return utility(history,T,y,[0,2])
    if policy=="JOINT":return utility(history,T,y,ACTS)
    if policy=="CLASSICAL":return utility(history,NT,Ny,ACTS)
    raise ValueError(policy)
def episode(policy,potential,T,y,NT,Ny,seed,K=4):
    history=[];scores=[]
    for j in range(K):
        a,s=choose(policy,history,T,y,NT,Ny,seed);history.append((a,np.array(potential[j,a],copy=True)));scores.append(s)
    return history,scores
def basic(hist,T,y,NT,Ny,policy):
    out=[]
    for a,z in hist:
        out.extend([int(a==j) for j in ACTS]);out.extend(blocks(z).tolist())
    out.append(logodds(hist,T,y))
    if policy=="CLASSICAL":out.append(logodds(hist,NT,Ny))
    return out
MONO=None
def est(z):
    global MONO
    if MONO is None:
        assert sha("monolith.py")==P["monolith_sha256"];import monolith as MONO
    b=MONO.f3_compute_29_estimators(z)
    assert len(b)==29
    return {k:v if isinstance(v,str) else float(v) if finite(v) else None for k,v in b.items()}
# Exact stable field order, categorical separately (fixed typed categories).
FIELDS=["Higuchi","Katz","Petrosian","Sevcik","BoxCounting","DFA_Dim","PermutationEntropy","CorrelationD2","InformationD1","TwoNN","VisibilityGraph","FisherInfo","LevinaBickel","PCAIntrinsic95","LocalPCA","GraphDimension","MFA_Dim","LZ76_Witness","SpectralBeta","SpectralR2","SpectralDimension","SpectralDimensionBruteInfo","SpectralRegime","Hurst","HurstRS_Raw","SampleEn","MaxLyapunov","MultifractalDeltaAlpha","SingularityFmax"]
def encode(b):
    o=[]
    for k in FIELDS:
        z=b[k]
        if k=="SpectralRegime":o.extend([int(z=="powerlaw_fbm"),int(z=="nonqualified_spectrum"),int(z is None)])
        else:o.extend([float(z) if finite(z) else None,int(not finite(z))])
    return o
def make_row(f,y,A,seed,alias,T,ty,NT,Ny,allprefix=False):
    potential=env(A,seed,alias)
    data={};fd={}
    for p in POL:
        hist,selection=episode(p,potential,T,ty,NT,Ny,seed)
        # access invariance test: replace all later instrument outcomes at each cutoff and rerun to cutoff
        for k in (1,2,3):
            changed=potential.copy();changed[k:]=np.random.default_rng(seed^0x3452).normal(0,100,changed[k:].shape)
            q,_=episode(p,changed,T,ty,NT,Ny,seed,K=k)
            assert all(a==b and np.array_equal(x,z) for (a,x),(b,z) in zip(hist[:k],q))
        acts=[a for a,_ in hist]
        actual=[a-a%2 if alias else a for a in acts]
        # C7 Bonferroni over all possible ordered probes and block slots, valid under sequential fresh noise if offdiagonal zero.
        ps=[float(2*norm.sf(abs(b)/(SIG/np.sqrt(12)))) for a,z in hist if a in (1,2) for b in blocks(z)]
        p7=min(1.,32*min(ps)) if ps else None
        data[p]={"actions":acts,"actual_actions":actual,"declared_rank":len(set(acts)),"actual_rank":len(set(actual)),
                 "p7":p7,"selection":selection,"traces":[z.tolist() for _,z in hist],
                 "x":{str(k):basic(hist[:k],T,ty,NT,Ny,p) for k in (1,2,4)}}
        if p=="JOINT":
            for n in ((48,64,96) if allprefix else (96,)):
                fd[str(n)]=[est(z[:n]) for _,z in hist]
    x=data["JOINT"]["x"]["4"]+sum((encode(b) for b in fd["96"]),[])
    return {"family":f,"truth":y,"A":A.tolist(),"rho":float(max(abs(np.linalg.eigvals(A)))),"seed":seed,
            "alias":alias,"policy":data,"joint_29":x,"fields":fd}
def rows(split,T,ty,NT,Ny):
    out=[]
    for i,(f,y,A,seed) in enumerate(groups(split)):
        for alias in ([False,True] if split=="HELD" else [False]):
            out.append(make_row(f,y,A,seed,alias,T,ty,NT,Ny,split=="HELD"))
        if (i+1)%12==0:print(split,i+1,flush=True)
    return out
def fit_one(x,y):
    a=np.array(x,float);present=np.isfinite(a)
    m=np.array([np.median(a[present[:,i],i]) if present[:,i].any() else 0 for i in range(a.shape[1])])
    mfull=np.where(present,a,m);mu=mfull.mean(axis=0);sd=mfull.std(axis=0)
    qualified=sd>1e-10*np.maximum(1,np.abs(mu));sd=np.where(qualified,sd,1.)
    z=np.where(qualified,(mfull-mu)/sd,0.)
    assert np.isfinite(z).all()
    clf=LogisticRegression(C=.2,max_iter=3000,solver="lbfgs",random_state=0,tol=1e-10).fit(z,y)
    return {"median":m.tolist(),"mean":mu.tolist(),"sd":sd.tolist(),"qualified":qualified.tolist(),"coef":clf.coef_[0].tolist(),"intercept":float(clf.intercept_[0])}
def predict(r,p,k,F):
    x=r["joint_29"] if p=="JOINT_29" else r["policy"][p]["x"][str(k)]
    f=F[p][str(k)];a=np.array(x,float);a=np.where(np.isfinite(a),a,np.array(f["median"]))
    z=np.where(f["qualified"],(a-np.array(f["mean"]))/np.array(f["sd"]),0)
    return float(expit(z@np.array(f["coef"])+f["intercept"]))
def fits(dev):
    ys=[r["truth"] for r in dev];F={}
    for p in POL:
        F[p]={str(k):fit_one([r["policy"][p]["x"][str(k)] for r in dev],ys) for k in (1,2,4)}
    F["JOINT_29"]={"4":fit_one([r["joint_29"] for r in dev],ys)}
    return F
def probs(rows,F):
    return [{p:{str(k):predict(r,p,k,F) for k in ((4,) if p=="JOINT_29" else (1,2,4))} for p in F} for r in rows]
def confidence(p):return abs(p-.5)
def stats(rs,ps,F,threshold):
    ys=np.array([r["truth"] for r in rs]);out={}
    for p in F:
        out[p]={}
        for k in F[p]:
            pp=np.array([v[p][k] for v in ps]);valid=confidence(pp)>=threshold[p][k]
            br=(pp-ys)**2;er=(pp>=.5)!=ys
            base={"n":len(rs),"brier":float(br.mean()),"logloss":float(-np.mean(ys*np.log(np.clip(pp,1e-15,1))+(1-ys)*np.log(np.clip(1-pp,1e-15,1)))),"errors":int(er.sum()),"coverage_CAL_rule":float(valid.mean()),"risk_CAL_rule":float(er[valid].mean()) if valid.any() else None,
                  "auc":None,"positive_n":int(ys.sum())}
            if 0<ys.sum()<len(ys):
                from sklearn.metrics import roc_auc_score
                base["auc"]=float(roc_auc_score(ys,pp))
            if k=="4":
                usep="JOINT" if p=="JOINT_29" else p
                rank=np.array([r["policy"][usep]["declared_rank"] for r in rs]);ar=np.array([r["policy"][usep]["actual_rank"] for r in rs]);rankk=len(rs)//2
                confidx=np.lexsort((np.arange(len(rs)),-confidence(pp)))[:rankk];rankidx=np.lexsort((np.arange(len(rs)),-confidence(pp),-rank))[:rankk]
                base.update({"rank_declared_hist":[int(np.sum(rank==j)) for j in range(1,5)],"rank_actual_hist":[int(np.sum(ar==j)) for j in range(1,5)],"rank_misdeclared":int(np.sum(rank!=ar)),
                "coverage_matched_n":rankk,"risk_confidence50":float(er[confidx].mean()) if rankk else None,"risk_rank_confidence50":float(er[rankidx].mean()) if rankk else None,
                "C7_tested_n":sum(r["policy"][usep]["p7"] is not None for r in rs),"C7_reject_n":sum(r["policy"][usep]["p7"] is not None and r["policy"][usep]["p7"]<=.05 for r in rs)})
            out[p][k]=base
    return out
def gate_rows(rr,pp):
    gates=[]
    for i,(l,r,sub) in enumerate(P["primary"]):
        idx=[j for j,row in enumerate(rr) if not row["alias"] and (sub!="clean_OOD" or row["family"] in ("lower","spiral","oblique"))]
        yy=np.array([rr[j]["truth"] for j in idx]);a=np.array([pp[j][l]["4"] for j in idx]);b=np.array([pp[j][r]["4"] for j in idx]);d=(a-yy)**2-(b-yy)**2
        rg=np.random.default_rng(781899+i);boot=d[rg.integers(len(d),size=(4000,len(d)))].mean(axis=1)
        perm=(rg.choice([-1,1],size=(19999,len(d)))*d).mean(axis=1);obs=float(d.mean())
        gates.append({"left":l,"right":r,"subset":sub,"n":len(d),"gain":obs,"ci95":np.quantile(boot,[.025,.975]).tolist(),"p":float((1+np.sum(perm>=obs))/20000)})
    prev=0
    for rank,i in enumerate(sorted(range(len(gates)),key=lambda i:gates[i]["p"])):
        g=gates[i];prev=max(prev,min(1,(len(gates)-rank)*g["p"]));g["holm_p"]=prev
        g["pass"]=bool(g["gain"]>=.01 and g["ci95"][0]>0 and prev<=.05)
    return gates
def main():
    ac=argparse.ArgumentParser();ac.add_argument("mode",choices=["dev","held","replay"]);a=ac.parse_args()
    assert sha("monolith.py")==P["monolith_sha256"]
    if a.mode=="dev":
        assert not (HERE/"HELD.json").exists()
        T,ty,info=ref_bank();NT,Ny=nominal_bank();dump("REF.json",{"templates":T.tolist(),"labels":ty.tolist(),"groups":info,"nominal":NT.tolist(),"nominal_labels":Ny.tolist()})
        dev=rows("DEV",T,ty,NT,Ny);dump("DEV.json",dev);F=fits(dev)
        ca=rows("CAL",T,ty,NT,Ny);dump("CAL.json",ca);CP=probs(ca,F)
        threshold={p:{k:float(np.quantile([confidence(v[p][k]) for v in CP],.25,method="lower")) for k in F[p]} for p in F}
        dump("fit.json",{"protocol_sha":sha("protocol.json"),"script_sha":sha("s78b.py"),"source_sha":sha("monolith.py"),"REF_sha":sha("REF.json"),"DEV_sha":sha("DEV.json"),"CAL_sha":sha("CAL.json"),
                "fits":F,"confidence_threshold":threshold,"CAL_predictions":CP,"CAL_scores":stats(ca,CP,F,threshold)})
        dump("environment.json",{"platform":platform.platform(),"python":sys.version,"numpy":np.__version__})
        print("DEV/CAL complete",sha("fit.json"),flush=True)
    else:
        fit=load("fit.json");assert fit["script_sha"]==sha("s78b.py") and fit["protocol_sha"]==sha("protocol.json") and fit["REF_sha"]==sha("REF.json") and fit["DEV_sha"]==sha("DEV.json") and fit["CAL_sha"]==sha("CAL.json")
        R=load("REF.json");T=np.array(R["templates"]);ty=np.array(R["labels"]);NT=np.array(R["nominal"]);Ny=np.array(R["nominal_labels"]);F=fit["fits"]
        if a.mode=="held":
            assert not (HERE/"HELD.json").exists()
            rr=rows("HELD",T,ty,NT,Ny);dump("HELD.json",rr);pp=probs(rr,F);dump("predictions.json",pp)
            sub={"clean_all":lambda q:not q["alias"],"clean_OOD":lambda q:not q["alias"] and q["family"] in ("lower","spiral","oblique"),"clean_seen":lambda q:not q["alias"] and q["family"] in ("diagonal","symmetric","upper"),"alias_all":lambda q:q["alias"],"clean_diagonal":lambda q:not q["alias"] and q["family"]=="diagonal","alias_diagonal":lambda q:q["alias"] and q["family"]=="diagonal"}
            for f in P["splits"]["HELD"]["families"]:
                sub["clean_"+f]=lambda q,f=f:not q["alias"] and q["family"]==f
            score={};availability={}
            for s,fun in sub.items():
                idx=[i for i,r in enumerate(rr) if fun(r)];score[s]=stats([rr[i] for i in idx],[pp[i] for i in idx],F,fit["confidence_threshold"])
            for alias in (False,True):
                availability[str(alias)]={}
                for n in ("48","64","96"):
                    bs=[b for r in rr if r["alias"]==alias for b in r["fields"][n]]
                    availability[str(alias)][n]={k:sum(b[k] is not None for b in bs) for k in FIELDS}
            dump("results.json",{"fit_sha":sha("fit.json"),"held_sha":sha("HELD.json"),"prediction_sha":sha("predictions.json"),"scores":score,"gates":gate_rows(rr,pp),"availability":availability,"policy_episodes":len(rr)*len(POL),"recordings":len(rr)*len(POL)*4,"prefix_invariance_checks":len(rr)*len(POL)*3,"independent_groups":len(rr)//2})
            print("HELD complete",sha("results.json"),flush=True)
        else:
            rr=load("HELD.json");pp=load("predictions.json");idx=[0,1,22,23,84,85,142,143,200,201,286,287];out=[]
            for i in idx:
                old=rr[i];new=make_row(old["family"],old["truth"],np.array(old["A"]),old["seed"],old["alias"],T,ty,NT,Ny,True)
                assert json.dumps(old,sort_keys=True)==json.dumps(new,sort_keys=True);assert probs([new],F)[0]==pp[i];out.append(i)
            dump("replay.json",{"replayed_rows":out,"exact":True,"fit_sha":sha("fit.json"),"held_sha":sha("HELD.json")});print("replay exact",len(out))
if __name__=="__main__":main()
