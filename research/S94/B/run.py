from pathlib import Path
import sys,argparse,math,json,pickle,hashlib
import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent))
import TLog_V3_4_0_Universel_Candidate as M
SHA="e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e"
KIND=["intact","physical_A","physical_B","instrument_A","instrument_B"]
SUP=[(9,"uniform"),(9,"irregular"),(17,"uniform"),(17,"irregular")]
TYPES=["NET","RAW","ORDER","UNORDER","RAW_DIFF"]
BUDGET=["COMPL","RED"]
S=math.log(16)
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,obj):p.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n")
def profile(x,f):
    return [lambda x:np.sin(np.pi*x),lambda x:1-np.abs(2*x-1),lambda x:4*x*(1-x),lambda x:np.sin(np.pi*x)*(.8+.35*np.sin(3*np.pi*x))][f](x)
def group(seed):
    rng=np.random.default_rng(seed);family=seed%2+(2 if seed>=941000 else 0)
    amp=float(rng.uniform(.25,1.1));bias=float(rng.normal(0,.45));drift=float(rng.normal(0,.1))
    views={}
    for n,grid in SUP:
        x=np.linspace(0,1,n)
        if grid=="irregular":x[1:-1]+=rng.uniform(-.25/(n-1),.25/(n-1),n-2)
        s=S*x;r=np.exp(s);ref=r**4
        pulse=amp*profile(x,family);pulse[0]=pulse[-1]=0
        common=bias+drift*x
        ep=rng.normal(0,.025,len(r));es=rng.normal(0,.025,len(r))
        p0=np.exp(common+ep)*ref;s0=np.exp(common+es)*ref
        pa=np.exp(common+ep+pulse)*ref;pb=np.exp(common+ep-pulse)*ref
        sa=np.exp(common+es+pulse)*ref;sb=np.exp(common+es-pulse)*ref
        times={"n":n,"r":r.tolist(),"ref":ref.tolist(),"grid":grid}
        views[f"{n}/{grid}"]=[dict(times,channels=[a.tolist(),b.tolist()],kind=k) for k,(a,b) in zip(KIND,[(p0,s0),(pa,sa),(pb,sb),(pa,s0),(pb,s0)])]
    return {"seed":seed,"family":family,"views":views}
def c8(r,q,ref,expected):
    r,q,ref,expected=map(lambda x:np.asarray(x,float),(r,q,ref,expected))
    if r.shape!=expected.shape or q.shape!=r.shape or ref.shape!=r.shape or not np.array_equal(r,expected):return False
    try:M.scale_tension(r,q,ref);return True
    except ValueError:return False
def feats(rows,n,grid,budget,form):
    y=[];X=[];orient=[]
    for g in rows:
        for z in g["views"][f"{n}/{grid}"]:
            r=np.array(z["r"]);ref=z["ref"];u=np.log(r);coords=u[1:-1].tolist();vec=[]
            channels=z["channels"] if budget=="COMPL" else [z["channels"][0]]*2
            for q in channels:
                t=M.scale_tension(r,q,ref);local=t["local"];logr=t["log_ratio"];net=t["cumulative"]
                if form=="NET":vec.extend([net])
                elif form=="RAW":vec.extend(logr+coords)
                elif form=="RAW_DIFF":vec.extend((np.array(logr)-logr[0])[1:].tolist()+coords)
                elif form=="ORDER":vec.extend(local+[net]+coords)
                elif form=="UNORDER":vec.extend(sorted(local)+[net]+coords)
            X.append(vec);y.append(int(z["kind"].startswith("physical")));orient.append(0 if z["kind"]=="physical_A" else 1 if z["kind"]=="physical_B" else -1)
    return np.array(X),np.array(y),np.array(orient)
def fit(dev):
    models={}
    for n,grid in SUP:
      for budget in BUDGET:
       for form in TYPES:
        x,y,orientation=feats(dev,n,grid,budget,form)
        for name in ["LR","ET"]:
            model=LogisticRegression(C=.3,max_iter=2000) if name=="LR" else ExtraTreesClassifier(n_estimators=96,min_samples_leaf=3,random_state=9403,n_jobs=1)
            p=make_pipeline(StandardScaler(),model).fit(x,y)
            models[(n,grid,budget,form,name)]=p
            model=LogisticRegression(C=.3,max_iter=2000) if name=="LR" else ExtraTreesClassifier(n_estimators=96,min_samples_leaf=3,random_state=9403,n_jobs=1)
            models[(n,grid,budget,form,name,"ORIENT")]=make_pipeline(StandardScaler(),model).fit(x[orientation>=0],orientation[orientation>=0])
    return models
def scores(g,n,grid,budget,stat):
    out=[]
    for z in g["views"][f"{n}/{grid}"]:
        ch=z["channels"] if budget=="COMPL" else [z["channels"][0]]*2
        vals=[max(abs(np.array(M.scale_tension(z["r"],q,z["ref"])["local"]))) for q in ch]
        out.append(min(vals) if stat=="min_both" else max(vals))
    return out
def quantile(x,alpha=.05):
    k=math.ceil((len(x)+1)*(1-alpha));return float(sorted(x)[k-1]) if k<=len(x) else None
def calibrate(cal):
    out={}
    for n,grid in SUP:
      for budget in BUDGET:
       for mode in ["min_both","max_either"]:
        a=np.array([scores(g,n,grid,budget,mode) for g in cal])
        for null in ["matched","intact_only"]:
            q=quantile(np.max(a[:,[0,3,4]],axis=1) if null=="matched" else a[:,0])
            out[f"{n}/{grid}/{budget}/{mode}/{null}"]=q
    return out
def wilson_upper(n,N):
    z=1.95996398454005;p=n/N
    return (p+z*z/(2*N)+z*math.sqrt(p*(1-p)/N+z*z/(4*N*N)))/(1+z*z/N)
def control(held,th):
    out={}
    for n,grid in SUP:
      for budget in BUDGET:
       for mode in ["min_both","max_either"]:
        a=np.array([scores(g,n,grid,budget,mode) for g in held])
        for null in ["matched","intact_only"]:
            k=f"{n}/{grid}/{budget}/{mode}/{null}";alert=a>th[k]
            F=int(np.any(alert[:,[0,3,4]],axis=1).sum());P=int(alert[:,[1,2]].sum())
            out[k]={"FP_groups":F,"N":len(a),"wilson95_upper":wilson_upper(F,len(a)),"TP_physical":P,"physical_total":2*len(a),"threshold":th[k]}
    return out
def compare(held,models):
    out={};loss={}
    for k,p in models.items():
        n,grid,budget,form,name=k[:5]
        X,y,ori=feats(held,n,grid,budget,form)
        if len(k)==6:y=ori[ori>=0];X=X[ori>=0]
        prob=p.predict_proba(X)[:,1];err=(prob-y)**2
        key="/".join(map(str,k));out[key]={"brier":float(err.mean()),"acc":float(np.mean((prob>=.5)==y))};loss[key]=err
    contrasts={}
    for n,grid in SUP:
      for name in ["LR","ET"]:
       for duel,a,b in [("ORDER_NET","COMPL/NET","COMPL/ORDER"),("ORDER_UNORDER","COMPL/UNORDER","COMPL/ORDER"),("ORDER_RAW_DIFF","COMPL/RAW_DIFF","COMPL/ORDER"),("COMPL_RED","RED/ORDER","COMPL/ORDER")]:
        ka=f"{n}/{grid}/{a}/{name}";kb=f"{n}/{grid}/{b}/{name}";diff=(loss[ka]-loss[kb]).reshape(-1,5).mean(axis=1);boot=np.random.default_rng(94).integers(0,len(diff),(10000,len(diff)))
        contrasts[f"{n}/{grid}/{name}/{duel}"]={"gain":float(diff.mean()),"relative_gain":float(diff.mean()/loss[ka].mean()),"ci99":np.quantile(diff[boot].mean(axis=1),[.005,.995]).tolist()}
    return out,contrasts
def audit(rows):
    c={x:0 for x in ["alias","endpoints","additivity","unit","clean","refused","hidden_pass"]}
    for g in rows:
      for zlist in g["views"].values():
        for i,j in [(1,3),(2,4)]:
            assert zlist[i]["channels"][0]==zlist[j]["channels"][0];c["alias"]+=1
        for i,z in enumerate(zlist):
            r,q,ref=map(np.array,(z["r"],z["channels"][0],z["ref"]));n=len(r);t=M.scale_tension(r,q,ref)
            assert abs(t["cumulative"]-M.scale_tension(r[:n//2+1],q[:n//2+1],ref[:n//2+1])["cumulative"]-M.scale_tension(r[n//2:],q[n//2:],ref[n//2:])["cumulative"])<1e-10;c["additivity"]+=1
            assert abs(t["cumulative"]-M.scale_tension(r*100,q,ref)["cumulative"])<1e-10;c["unit"]+=1
            assert abs(t["cumulative"]-M.scale_tension(r,zlist[0]["channels"][0],ref)["cumulative"])<1e-10;c["endpoints"]+=1
            assert c8(r,q,ref,r);c["clean"]+=1
            if i>=3:c["hidden_pass"]+=1
            for rr,qq,ff in [(r[1:],q[1:],ref[1:]),(np.r_[r[0],r[:-1]],q,ref),(r[::-1],q,ref),(r,np.r_[np.nan,q[1:]],ref),(r,np.r_[0,q[1:]],ref),(r*2,q,ref)]:
                assert not c8(rr,qq,ff,r);c["refused"]+=1
    return c
def main():
    p=argparse.ArgumentParser();p.add_argument("stage",choices=["pre","held","replay"]);a=p.parse_args()
    assert h(R.parent/"TLog_V3_4_0_Universel_Candidate.py")==SHA
    if a.stage=="pre":
        dev=[group(s) for s in range(940000,940032)];cal=[group(s) for s in range(940100,940148)];dump(R/"DEV.json",dev);dump(R/"CAL.json",cal)
        with (R/"models.pkl").open("wb") as f:pickle.dump(fit(dev),f)
        dump(R/"THRESHOLDS.json",calibrate(cal))
        dump(R/"PREHELD.json",{k:h(R/k) for k in ["PROTOCOL_FR.md","run.py","DEV.json","CAL.json","models.pkl","THRESHOLDS.json"]})
    else:
        for k,v in json.loads((R/"PREHELD.json").read_text()).items():assert h(R/k)==v
        held=[group(s) for s in range(941000,941064)];th=json.loads((R/"THRESHOLDS.json").read_text())
        with (R/"models.pkl").open("rb") as f:models=pickle.load(f)
        brier,contra=compare(held,models)
        result={"brier":brier,"contrasts":contra,"C7":control(held,th),"C8_audit":audit(held),"held_groups":64,"n_models":len(models)}
        if a.stage=="held":dump(R/"HELD.json",held);dump(R/"RESULTS.json",result)
        else:
            assert held==json.loads((R/"HELD.json").read_text())
            assert result==json.loads((R/"RESULTS.json").read_text())
            dump(R/"REPLAY.json",{"exact":True,"groups":64,"models":len(models)})
if __name__=="__main__":main()
