"""Post-HELD arithmetic correction only, same stored pre-HELD order fit and primary history."""
import s78b as b
from order_sensitivity import pred
import numpy as np
def raw_features(hist,T,Y):
    x=[]
    for a in range(4):
        z=[b.blocks(v) for a0,v in hist if a0==a]
        x.append(len(z));x.extend(np.mean(z,axis=0).tolist() if z else [None]*8)
    x.append(b.logodds(hist,T,Y))
    return x
def canonical(hist):return sorted(hist,key=lambda av:(av[0],tuple(av[1])))
def main():
    R=b.load("REF.json");T=np.array(R["templates"]);Y=np.array(R["labels"]);f=b.load("order_fit.json")
    assert f["script_sha"]==b.sha("order_sensitivity.py") and f["plan_sha"]==b.sha("ORDER_SENSITIVITY_PLAN.json") and f["primary_fit_sha"]==b.sha("fit.json") and f["dev_sha"]==b.sha("DEV.json") and f["ref_sha"]==b.sha("REF.json")
    out={};allstats={};old_fail=[];maxerr=0.;maxp=0.;nchecks=0
    for sp in ("DEV","CAL","HELD"):
        H=b.load(sp+".json");pp=[]
        for i,r in enumerate(H):
            row={}
            for p in b.POL:
                row[p]={}
                for k in (2,4):
                    q=r["policy"][p];h=[(a,np.array(z)) for a,z in zip(q["actions"][:k],q["traces"][:k])]
                    x=raw_features(h,T,Y);rev=raw_features(h[::-1],T,Y)
                    if not np.allclose(np.array(x,float),np.array(rev,float),rtol=1e-10,atol=1e-10,equal_nan=True):
                        old_fail.append({"split":sp,"row":i,"policy":p,"k":k,"logodds_original":x[-1],"logodds_reverse":rev[-1],"delta":abs(x[-1]-rev[-1])})
                    z=raw_features(canonical(h),T,Y);zr=raw_features(canonical(h[::-1]),T,Y)
                    assert z==zr
                    nchecks+=1
                    d=float(np.nanmax(abs(np.array(x,float)-np.array(z,float))))
                    maxerr=max(maxerr,d);y=pred(z,f["fits"][str(k)]);y0=pred(x,f["fits"][str(k)]);maxp=max(maxp,abs(y-y0))
                    row[p][str(k)]=y
            pp.append(row)
        if sp=="HELD":
            b.dump("order_predictions_R1.json",pp)
            subsets={"clean":lambda r:not r["alias"],"alias":lambda r:r["alias"],"clean_OOD":lambda r:not r["alias"] and r["family"] in ("lower","spiral","oblique"),"clean_common_factorial":lambda r:not r["alias"] and all(r["policy"][p]["declared_rank"]==4 for p in ("JOINT","CLASSICAL","RANDOM_BALANCED","FIXED_FACTORIAL"))}
            for s,fn in subsets.items():
                ii=[i for i,r in enumerate(H) if fn(r)];yy=np.array([H[i]["truth"] for i in ii]);allstats[s]={}
                for p in b.POL:
                    allstats[s][p]={}
                    for k in ("2","4"):
                        ps=np.array([pp[i][p][k] for i in ii]);allstats[s][p][k]={"n":len(ii),"brier":float(np.mean((ps-yy)**2)) if ii else None,"errors":int(np.sum((ps>=.5)!=yy))}
    b.dump("order_results_R1.json",{"fit_sha":b.sha("order_fit.json"),"held_sha":b.sha("HELD.json"),"scores":allstats,"prediction_sha":b.sha("order_predictions_R1.json"),"descriptive_only":True,"R0_supplement_failed":True,"R0_reversal_failures":old_fail,"max_natural_to_canonical_feature_change":maxerr,"max_natural_to_canonical_probability_change":maxp,"exact_order_invariance_checks":nchecks,"post_HELD_arithmetic_only":True})
    print("R1 complete",len(old_fail),maxerr,maxp,nchecks)
if __name__=="__main__":main()
