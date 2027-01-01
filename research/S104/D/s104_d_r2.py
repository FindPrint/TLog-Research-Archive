#!/usr/bin/env python3
from s104_d import *
from s104_d_r1 import catalog_mixed
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args();out=a.output
    out.mkdir(parents=True,exist_ok=False)
    P,Y0,L=catalog_mixed(0);Y1=catalog_mixed(1)[1];YY=[Y0,Y1]
    rng=np.random.default_rng(10408231);boot=np.random.default_rng(10408232)
    vals=np.array([-5,-3,-2,-1,0,1,2,3,5]);probs=np.array([.0025,.0225,.13,.20,.29,.20,.13,.0225,.0025])
    statuses=("correct_context","wrong_context","unknown_context")
    methods={"correct_context":("greedy","context_rule","A2","B2"),"wrong_context":("greedy","context_rule"),"unknown_context":("greedy","A2","B2")}
    rr=[3,5];acc={(s,r,m):[] for s in statuses for r in rr for m in methods[s]}
    records=[];audit=Counter()
    for w in range(1600):
        c=w%2;idx=int(rng.integers(len(Y0)));truth=int(L[idx]);e=rng.choice(vals,size=6,p=probs);obs=YY[c][idx]+e
        rec={"world":w,"context_true":c,"true_model":list(P[idx]),"obs":obs.tolist(),"errors":e.tolist(),"views":{}}
        for s in statuses:
            dc=c if s=="correct_context" else 1-c
            Y=YY[dc] if s!="unknown_context" else np.vstack(YY)
            labels=L if s!="unknown_context" else np.tile(L,2)
            for r in rr:
                base=mask_fit(Y,obs,[0,1,2],r,audit);g,scores=choose(Y,labels,base,r,audit)
                row={}
                for m in methods[s]:
                    col={"greedy":g,"context_rule":(5,3)[dc],"A2":3,"B2":5}[m]
                    mask=mask_fit(Y,obs,[0,1,2,col],r,audit);assert np.all(~mask|base);audit["inclusion_checks"]+=len(mask)
                    f,res=outcome(mask,labels,truth)
                    if s!="wrong_context" and r==5:assert truth in f
                    acc[(s,r,m)].append(res);row[m]={"chosen":COLS[col],"family_set":list(f),"outcome":res}
                rec["views"][s+str(r)]=row
        records.append(rec)
    by={}
    for (s,r,m),res in acc.items():
        ctr=Counter(res);nex=sum(ctr[x] for x in ("wrong_only","wrong_ambiguous","empty"))
        by.setdefault(s,{}).setdefault(str(r),{})[m]={"counts":dict(ctr),"correct_exclusive":ctr["true_only"]/1600,"true_excluded":nex/1600,"upper95":upper(nex,1600)}
    comp={}
    for r in rr:
        d=(np.array(acc[("correct_context",r,"greedy")])=="true_only").astype(int)-(np.array(acc[("correct_context",r,"context_rule")])=="true_only").astype(int)
        i0=boot.integers(0,800,size=(3000,800))*2;i1=boot.integers(0,800,size=(3000,800))*2+1
        ci=np.quantile((d[i0].mean(1)+d[i1].mean(1))/2,[.005,.995]).tolist()
        comp[str(r)]={"greedy_minus_context_rule":float(d.mean()),"CI99":ci,"greedy_superiority":bool(d.mean()>=.05 and ci[0]>0),"simple_superiority":bool(d.mean()<=-.05 and ci[1]<0)}
    gate={"union_simultaneous":{m:bool(x["true_excluded"]<=.05 and x["upper95"]<=.05) for m,x in by["unknown_context"]["3"].items()},"union_hard":{m:x["true_excluded"]==0 for m,x in by["unknown_context"]["5"].items()},"simple_superiority_r3":comp["3"]["simple_superiority"],"greedy_superiority_r3":comp["3"]["greedy_superiority"]}
    writej(out/"worlds.json",records);writej(out/"RESULTS_R2.json",{"views":by,"paired":comp,"gates":gate,"audit":dict(audit),"seeds":[10408231,10408232]})
if __name__=="__main__":main()
