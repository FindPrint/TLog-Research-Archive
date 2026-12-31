"""Finite-library acquisition design; conditional shape discrimination only."""
import argparse, hashlib, itertools, json, math, time
from pathlib import Path
import numpy as np

T=np.arange(9)/8
COST=np.array([0,1,2,1,2,1,2,1,0])
HET=np.array([1,1.3,.8,1.1,.7,1.1,.8,1.3,1])
EPS=(.005,.025,.08)
FAMS=("POWER","MARGINAL","BACKGROUND","SATURATION")
POLICIES=("FIXED_OPT","MIDPOINT","GREEDY_FIXED","ADAPTIVE")
SPLITS={"DEV":32,"CAL":48,"HELD":96}
BUDGETS=((1,2),(2,3),(3,4))
ROUND_MARGIN=1e-12 # conservative numerical padding for bounded log library, not instrument error

def library():
    rows=[]; meta=[]
    for a,k in itertools.product((-.6,0,.6),(0,.15,.5,1,2)):
        power=a-k*T
        for fam,arg in (("POWER",None),("MARGINAL",None),("BACKGROUND",0),("BACKGROUND",.5),("SATURATION",0),("SATURATION",1),("SATURATION",3)):
            if k==0 or (fam=="BACKGROUND" and arg==0) or (fam=="SATURATION" and arg==0) or fam=="POWER":
                y=power.copy()
            elif fam=="MARGINAL":
                y=a-np.log1p(T*np.expm1(k))
            elif fam=="BACKGROUND":
                b=arg*math.exp(-k);q=-math.log((math.exp(-k)-b)/(1-b))
                y=a+np.log(b+(1-b)*np.exp(-q*T))
            else:
                y=a-k*np.expm1(-arg*T)/np.expm1(-arg)
            y[[0,-1]]=power[[0,-1]]
            rows.append(y);meta.append(dict(family=fam,a=a,k=k,shape=arg))
    return np.asarray(rows),meta

def seed(*args):
    return int.from_bytes(hashlib.sha256("|".join(map(str,args)).encode()).digest()[:8],"little")

def plans(n,b):
    return [p for p in itertools.combinations(range(1,8),n) if sum(COST[list(p)])==b]

def compatible(lib, observed, chosen, eps):
    return np.all(abs(lib[:,chosen]-observed[chosen])<=eps[chosen]+ROUND_MARGIN,axis=1)

def qualify(lib, meta, observed, chosen, eps, unit="dimensionless_log_ratio", bounds="simultaneous_hard"):
    if unit!="dimensionless_log_ratio" or bounds!="simultaneous_hard":
        return {"status":"REFUSED_METADATA","families":[],"physical_certified":False}
    if (len(eps)!=9 or np.any(~np.isfinite(eps)) or np.any(eps<0) or
        not np.all(np.isfinite(observed[chosen])) or len(set(chosen))!=len(chosen) or not all(0<=j<9 for j in chosen)):
        return {"status":"REFUSED_NUMERIC","families":[],"physical_certified":False}
    valid=compatible(lib,observed,chosen,eps)
    families=sorted({meta[j]["family"] for j in np.flatnonzero(valid)})
    return {"status":"NEITHER" if not families else "ONLY" if len(families)==1 else "AMBIGUOUS","families":families,"physical_certified":False}

class Design:
    def __init__(self,lib,meta,eps,n,b):
        self.lib=lib;self.eps=eps;self.n=n;self.b=b
        self.plans=plans(n,b)
        fam=np.array([m["family"] for m in meta])
        i,j=np.triu_indices(len(lib),1);take=fam[i]!=fam[j]
        self.i,self.j=i[take],j[take]
        self.sep=abs(lib[self.i]-lib[self.j])>2*eps+2*ROUND_MARGIN
        self.initial=~np.any(self.sep[:,[0,8]],axis=1)
        self.fixed=max(self.plans,key=lambda p:(int(np.sum(self.initial & np.any(self.sep[:,p],axis=1))),tuple(-j for j in p)))
        target=np.arange(1,n+1)/(n+1)
        self.mid=min(self.plans,key=lambda p:(float(np.sum(abs(T[list(p)]-target))),p))
        self.greedy=self.select(np.zeros(9),False)
    def select(self,obs,adaptive):
        chosen=[];remaining=self.plans
        valid=np.ones(len(self.lib),bool)
        unresolved=self.initial.copy()
        for _ in range(self.n):
            candidates=sorted(set(j for p in remaining for j in p)-set(chosen))
            if adaptive:
                valid=compatible(self.lib,obs,[0,8]+chosen,self.eps)
            pair_mask=unresolved & valid[self.i]&valid[self.j]
            j=max(candidates,key=lambda k:(int(np.sum(pair_mask & self.sep[:,k])),-k))
            chosen.append(j);unresolved &= ~self.sep[:,j]
            remaining=[p for p in remaining if j in p]
        assert len(chosen)==self.n and sum(COST[chosen])==self.b
        return tuple(chosen)
    def get(self,obs,policy):
        if policy=="FIXED_OPT":return self.fixed
        if policy=="MIDPOINT":return self.mid
        if policy=="GREEDY_FIXED":return self.greedy
        return self.select(obs,True)

def audit(lib,meta):
    checks=0;aliases={}; pairs=0
    for e in EPS:
        for n,b in BUDGETS:
            d=Design(lib,meta,e*HET,n,b)
            # independently enumerate intersection iff coordinate midpoint lies in both intervals
            for p in d.plans:
                chosen=(0,8)+p
                yes=np.all(abs(lib[d.i][:,chosen]-lib[d.j][:,chosen])<=2*d.eps[list(chosen)]+2*ROUND_MARGIN,axis=1)
                center=(lib[d.i][:,chosen]+lib[d.j][:,chosen])/2
                actual=np.all((abs(center-lib[d.i][:,chosen])<=d.eps[list(chosen)]+ROUND_MARGIN)&(abs(center-lib[d.j][:,chosen])<=d.eps[list(chosen)]+ROUND_MARGIN),axis=1)
                assert np.array_equal(yes,actual); checks+=len(yes)
            all_alias=~np.any(d.sep,axis=1)
            exact=np.all(lib[d.i]==lib[d.j],axis=1)
            aliases[str((e,n,b))]={"cross_family_pairs":len(exact),"exact_aliases":int(exact.sum()),"all_scales_bounded_aliases":int(all_alias.sum()),"fixed_aliases":int(np.sum(~np.any(d.sep[:,(0,8)+d.fixed],axis=1))),"fixed_design":d.fixed,"midpoint":d.mid,"greedy":d.greedy}
            assert np.all(all_alias[exact]);checks+=len(exact)
            for idx in np.flatnonzero(all_alias)[:32]:
                obs=(lib[d.i[idx]]+lib[d.j[idx]])/2
                p=d.get(obs,"ADAPTIVE")
                mask=compatible(lib,obs,[0,8]+list(p),d.eps)
                assert mask[d.i[idx]] and mask[d.j[idx]];checks+=2
            # Metamorphic and refusal controls in log-ratio coordinates: unit changes translate both data and candidate library, scale unit ratios unchanged.
            for shift in [-100.,-1.,1.,100.]:
                i=37;obs=lib[i]+.25*d.eps
                ch=[0,8]+list(d.fixed)
                assert np.array_equal(compatible(lib,obs,ch,d.eps),compatible(lib+shift,obs+shift,ch,d.eps));checks+=1
            for kwargs in [{"unit":"V"},{"bounds":"marginal_ci"}]:
                assert qualify(lib,meta,lib[0],[0,8],d.eps,**kwargs)["status"]=="REFUSED_METADATA";checks+=1
            invalid=lib[0].copy();invalid[0]=np.nan
            assert qualify(lib,meta,invalid,[0,8],d.eps)["status"]=="REFUSED_NUMERIC";checks+=1
    return {"checks":checks,"aliases":aliases}

def run(lib,meta,selected_splits):
    famidx={f:[i for i,m in enumerate(meta) if m["family"]==f] for f in FAMS};rows=[];checks=0
    for split in selected_splits:
        types=("NOMINAL","HIDDEN_BIAS","THIRDLAW","OUT_GRID") if split=="HELD" else ("NOMINAL",)
        for e in EPS:
            designs={(n,b):Design(lib,meta,e*HET,n,b) for n,b in BUDGETS}
            for fam,kind in itertools.product(FAMS,types):
                rng=np.random.default_rng(seed("S103-B",split,e,fam,kind))
                for group in range(SPLITS[split]):
                    i=int(rng.choice(famidx[fam]));origin=lib[i].copy()
                    err=rng.uniform(-1,1,9)*e*HET
                    if kind=="HIDDEN_BIAS":
                        # choose a non-alias different family profile nearest in original a,k.
                        other=[j for j,m in enumerate(meta) if m["family"]!=fam and not np.array_equal(lib[j],origin)]
                        j=min(other,key=lambda j:(abs(meta[j]["a"]-meta[i]["a"])+abs(meta[j]["k"]-meta[i]["k"]),j))
                        obs=lib[j]+err
                    elif kind=="THIRDLAW":
                        obs=meta[i]["a"]-meta[i]["k"]*T+.35*np.sin(np.pi*T)+err
                    elif kind=="OUT_GRID":obs=origin+.173+err
                    else:obs=origin+err
                    for (n,b),d in designs.items():
                        record={"split":split,"e":e,"family":fam,"kind":kind,"group":group,"source_index":i,"n":n+2,"total_cost":b+2,"policies":{}}
                        for policy in POLICIES:
                            p=d.get(obs,policy);chosen=[0,8]+list(p)
                            assert len(p)==n and sum(COST[list(p)])==b; checks+=1
                            result=qualify(lib,meta,obs,chosen,d.eps)
                            mask=compatible(lib,obs,chosen,d.eps)
                            if kind=="NOMINAL":
                                assert mask[i] and fam in result["families"];checks+=1
                            assert result["physical_certified"] is False;checks+=1
                            record["policies"][policy]={"scales":p,"status":result["status"],"families":result["families"],"compatible_candidates":int(mask.sum()),"true_family_in":fam in result["families"],"correct_only":result["families"]==[fam],"wrong_only":len(result["families"])==1 and fam not in result["families"]}
                        rows.append(record)
    return rows,checks

def summarize(rows):
    groups={}
    for row in rows:
        key=(row["split"],row["kind"],row["e"],row["n"])
        groups.setdefault(key,[]).append(row)
    out=[]
    for key, records in sorted(groups.items()):
        stats={}
        for p in POLICIES:
            x=[r["policies"][p] for r in records]
            stats[p]={"n":len(x),"correct_only":sum(y["correct_only"] for y in x),"wrong_only":sum(y["wrong_only"] for y in x),"ambiguous":sum(y["status"]=="AMBIGUOUS" for y in x),"neither":sum(y["status"]=="NEITHER" for y in x)}
        comparisons={}
        for p in ("FIXED_OPT","MIDPOINT","GREEDY_FIXED"):
            dif=np.array([int(r["policies"]["ADAPTIVE"]["correct_only"])-int(r["policies"][p]["correct_only"]) for r in records])
            rng=np.random.default_rng(seed("S103-B-bootstrap",key,p))
            boot=dif[rng.integers(0,len(dif),(1000,len(dif)))].mean(1)
            comparisons[p]={"gain_pp":100*float(dif.mean()),"ci95_pp":(100*np.quantile(boot,[.025,.975])).tolist()}
        out.append(dict(zip(("split","kind","e","n"),key),stats=stats,adapt_comparison=comparisons))
    return out

def main():
    p=argparse.ArgumentParser();p.add_argument("--split",choices=["DEV_CAL","HELD","ALL"],default="ALL");p.add_argument("--output",required=True);a=p.parse_args()
    lib,meta=library();aud=audit(lib,meta);splits=("DEV","CAL") if a.split=="DEV_CAL" else ("HELD",) if a.split=="HELD" else tuple(SPLITS)
    rows,checks=run(lib,meta,splits)
    out={"protocol_sha256":hashlib.sha256(Path(__file__).with_name("PROTOCOL.md").read_bytes()).hexdigest(),"library":meta,"audit":aud,"checks":checks,"decisions":len(rows)*4,"summary":summarize(rows),"rows":rows,"physical_certified":False,"reference_4_unchanged":True}
    Path(a.output).write_text(json.dumps(out,sort_keys=True,separators=(",",":"))+"\n")
if __name__=="__main__":main()
