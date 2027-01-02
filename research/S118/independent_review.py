#!/usr/bin/env python3
"""Independent checks of S118 evidence without notebook execution or refit."""
import collections,gzip,hashlib,itertools,json,math,re,subprocess,sys,zipfile
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
P=HERE.parent
BASE=P.parent
PIN="c9ff4a3e1099bb64e37279bf0028096688030f7b"
ARCH="a335482ff83b6afe2fd1b2d78ff075a8fe733b810384b47d1699be17fa854904"
CORE="4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a"
checks=collections.Counter()
def ck(k,v):
    assert bool(v),k
    checks[k]+=1
def h(b):return hashlib.sha256(b).hexdigest()
def sha(p):return h(p.read_bytes())
def read(p):return json.loads(p.read_text())
def compressed(p):return json.loads(gzip.decompress(p.read_bytes()))
def near(x,y,eps=1e-12):return abs(float(x)-float(y))<=eps
def hist():
    p=BASE/"simulation_audit/repo.zip"
    ck("archive exact pin",sha(p)==ARCH)
    inv=read(HERE/"INVENTAIRE_SIMULATION.json")
    ck("inventory replay exact", (HERE/"INVENTAIRE_SIMULATION.json").read_bytes()==(HERE/"INVENTAIRE_SIMULATION.replay.json").read_bytes())
    by_name={q["name"]:q for q in inv["inventory"]}
    groups=collections.defaultdict(dict);q4=0;scan=set();backfill=set();FDA=[]
    with zipfile.ZipFile(p) as z:
        ck("archive CRC",z.testzip() is None)
        files=[x for x in z.infolist() if not x.is_dir()]
        ck("inventory cardinality",len(files)==50 and sum(x.file_size for x in files)==53005067)
        for f in files:
            ck("archive pinned tree",f.filename.startswith("Simulation-tlog-"+PIN+"/"))
            n=Path(f.filename).name
            raw=z.read(f)
            ck("per-file SHA inventory",by_name[n]["sha256"]==h(raw) and by_name[n]["bytes"]==len(raw))
            if not n.endswith(".ipynb"):continue
            code=[c for c in json.loads(raw)["cells"] if c["cell_type"]=="code"]
            ck("single code cell",len(code)==1)
            src="".join(code[0]["source"]);lines=src.splitlines(keepends=True)
            name=re.sub(r"^mode(?:fast|robust)_","",n,flags=re.I).replace("Copie 2 de ising 2D-1","ising 2D-1")
            mode=[(i,re.fullmatch(r"\s*MODE\s*=\s*(['\"])(fast|robust)\1\s*(?:#[^\n]*)?\n?",line,re.I)) for i,line in enumerate(lines)]
            mode=[(i,m) for i,m in mode if m]
            # Some notebooks attach comments after MODE; preserve all text
            # except the literal selector itself.
            ck("one selector line",len(mode)==1)
            i,m=mode[0]
            original=lines[i];mask=re.sub(r"(['\"])(?:fast|robust)\1","'<MODE>'",original,flags=re.I,count=1)
            lines[i]=mask;groups[name][m[2].lower()]="".join(lines)
            if "def scan_seuil_critique" in src:scan.add(name)
            if ".bfill(" in src:backfill.add(name)
            if "api.fda.gov/drug/event.json" in src:FDA.append(n)
            end=next(i for i,v in enumerate(lines) if "np.mean(effects)" in v)
            start=max(i for i,v in enumerate(lines[:end]) if re.match(r"\s*q4\s*=\s*\{\}",v))
            block="".join(lines[start:end+1])
            ck("historical signed-loss witness",("effects.append(abs(" in block and "q4[col] = np.mean(effects)" in block))
            ck("historical raw-flow split witness",("s[:mid]" in block and "s[mid:]" in block and
                ("s = fluxes[flux]" in block or "s = w['fluxes'].get(flux)" in block or "s = w['data'].get(flux)" in block)))
            q4+=1
    ck("twelve paired sources",len(groups)==12 and all(set(v)=={"fast","robust"} for v in groups.values()))
    equal=sum(v["fast"]==v["robust"] for v in groups.values())
    ck("eleven source pairs stable after selector normalization",equal==11)
    ck("all Q4 raw absolute",q4==24)
    ck("nine threshold pipelines",len(scan)==9)
    ck("three backfill pipeline pairs",len(backfill)==3)
    ck("drug endpoint in VAERS notes",len(FDA)==2 and all("VAERS" in x for x in FDA))
    return {"files":len(files),"source_pairs":len(groups),"selector_only_pairs":equal,"Q4_raw_absolute_sources":q4,"scanned_pairs":sorted(scan),"backfill_pairs":sorted(backfill),"VAERS_drug_endpoint":FDA}
def A():
    d=P/"A";r=read(d/"results.json");frozen=read(d/"DEV_SELECTION.json")
    ck("A DEV choice hash",r["DEV_selection_sha256"]==sha(d/"DEV_SELECTION.json"))
    ck("A core frozen declaration",r["monolith_sha256"]==CORE and not r["software_changed"])
    ck("A prior seed catalog size",r["N"]==11520 and r["nominal_worlds"]==96 and r["held_worlds"]==132)
    catalog=list(itertools.product(("SINGLE","DUAL"),(0,16,64),("LOCAL","UNIFORM"),range(1,11),
                  (.5,1.,1.5,2.),(.02,.08,.32),(.5,2.),(0.,.06),(0.,.03)))
    prior=set(int(i) for i in np.random.default_rng(11700017).choice(len(catalog),320,replace=False))
    adversarial=[i for i,t in enumerate(catalog) if i not in prior and t[0]=="SINGLE" and t[2]=="UNIFORM" and t[5]==.32 and t[7]==0 and t[3]<=9]
    prior.update(map(int,np.random.default_rng(11700061).choice(adversarial,48,replace=False)))
    rng=np.random.default_rng(11800017);eligible=np.array([i for i in range(len(catalog)) if i not in prior])
    dev=rng.choice(eligible,48,replace=False)
    ck("A independent DEV index digest",h(np.asarray(dev,dtype="<i8").tobytes())==frozen["dev_indices_sha256"])
    for _ in dev:rng.uniform(-1,1,27)
    held=rng.choice(np.setdiff1d(eligible,dev),132,replace=False)
    ck("A reconstructed world indices disjoint",not(set(held)&set(dev) or set(held)&prior or set(dev)&prior) and len(set(held))==132 and len(set(dev))==48)
    ck("A separate DEV phase checked",r["checks"].get("frozen_dev_replay")==1)
    for b,entry in frozen["selected"].items():
        ck("A DEV selected by score only",entry["selected"]==min(entry["dev_all"],key=lambda x:tuple(x["score"])))
        ck("A frozen choice retained",r["selected"][b]==entry["selected"])
    # Verify direct full and truncated spectrum independently (all D-independent
    # kernel pairs, including normalization). The exact full spectrum has L terms.
    maxerr=0.0
    for L,a,k,K in itertools.product((16,64),(.5,1.,1.5,2.),(.5,2.),(1,2,4,8)):
        t=np.array([1.,1.25,1.5,2.,4.,8.,16.,32.,64.])
        w=(4*np.sin(np.pi*np.arange(L)/L)**2)**(a/2)
        q=np.exp(-k*t[:,None]*w[None,:]).mean(axis=1)
        j=np.arange(L//2+1);ww=(4*np.sin(np.pi*j/L)**2)**(a/2)
        weights=np.array([1 if z in (0,L//2) else 2 for z in j])
        keep=j<=K
        lo=(np.exp(-k*t[:,None]*ww[None,keep])*weights[None,keep]).sum(axis=1)/L
        tail=0 if keep.all() else (L-weights[keep].sum())/L*np.exp(-k*t*ww[sum(keep)])
        up=lo+tail
        maxerr=max(maxerr,float(np.max(np.maximum(lo-q,q-up))))
        ck("A independent finite spectral envelope",np.all(q>=lo-1e-14) and np.all(q<=up+1e-14))
        # Ratio bound follows from positivity; dimensions 1 and 10.
        for D in (1,10):
            value=D*np.log(q[1:]/q[0])
            low=D*np.log(lo[1:]/up[0]);high=D*np.log(up[1:]/lo[0])
            ck("A normalized independent ratio envelope",np.all(value>=low-1e-12) and np.all(value<=high+1e-12))
    for kind,budgets in r["aggregate"].items():
        for b,pol in budgets.items():
            ex=pol["EXACT"]
            for m,views in pol.items():
                for v,x in views.items():
                    n=x["worlds"]
                    ck("A aggregate conditional superset size",x["sum_set"]>=ex[v]["sum_set"] and x["sum_extra_states"]==x["sum_set"]-ex[v]["sum_set"])
                    if m!="EXACT":ck("A equal budget cap",x["spent"]<=n*r["budgets"][b])
                    if kind=="nominal":ck("A nominal true state retained",x["truth_state_in_safe"]==n)
                    for q,z in x["question"].items():
                        ck("A no smaller projected set",z["sum_cardinality"]>=ex[v]["question"][q]["sum_cardinality"])
                        ck("A complete singleton no larger than projection count",z["decided_complete"]<=z["singleton_projection"])
    # Compare the sealed CLI witness to exact enumerated expected counts.
    cli=read(d/"cli_audit.json")
    core=BASE/"s117/E/public/TLog_V3_6_0_Universel_Candidate.py"
    ck("A actual frozen monolith bytes",sha(core)==CORE)
    for name in ("full","partial"):
        raw=subprocess.check_output([sys.executable,str(core),"--inverse-catalog","--input",str(d/f"cli_{name}_input.json")],timeout=90)
        ck("A actual independent CLI replay exact",raw==(d/f"cli_{name}_result.json").read_bytes())
    return {"nominal_worlds":r["nominal_worlds"],"held_worlds":r["held_worlds"],"max_independent_kernel_roundoff":maxerr,
            "nominal_fast_spent":{b:r["aggregate"]["nominal"][b]["FAST_ROBUST"]["all"]["spent"] for b in r["budgets"]},
            "nominal_oracle_spent":r["aggregate"]["nominal"]["0.75"]["EXACT"]["all"]["spent"],
            "same_assertion_repeated":r["checks"]["completed_excludes_bad"],"cli_audit":cli}
def B():
    d=P/"B";pub=d/"public";priv=d/"private"
    p1,p2=read(pub/"protocol.json"),read(pub/"protocol_R2.json")
    ck("B protocol R2 only core changed",set(k for k in p1 if p1[k]!=p2[k])=={"core_sha256"} and p2["core_sha256"]==CORE)
    ck("B R1-R2 measurements exactly same bytes",(priv/"measurements.json").read_bytes()==(priv/"measurements_R2.json").read_bytes())
    r=read(pub/"results.json");m=read(priv/"measurements_R2.json");X=np.load(priv/"equilibrium.npz",allow_pickle=False)["X"]
    ck("B output raw hashes",r["data_sha256"]==sha(priv/"equilibrium.npz") and r["measurements_sha256"]==sha(priv/"measurements_R2.json"))
    ck("B group array shape",X.shape==(2,2,12,3,2,256,4) and len(m)==144)
    ck("B signed vs absolute raw M",np.array_equal(X[...,0],np.abs(X[...,3])))
    names=set(sum(r["families"].values(),[]));ck("B registered 29",len(names)==29)
    slots=collections.Counter()
    for item in m:
        key=tuple(item["key"])
        ck("B group unique legal",all(0<=v<n for v,n in zip(key,(2,2,12,3))))
        for view,q in item["views"].items():
            ck("B exact inventory",set(q["fields"])==names)
            for f in q["fields"].values():slots[f["status"]]+=1
    ck("B unique 144 rows",len({tuple(x["key"]) for x in m})==144)
    ck("B count 29x7 views",sum(slots.values())==144*7*29)
    rec=read(priv/"reference.json")
    for q in rec:
        key=tuple(q["key"]);x=X[key];z=x[:,3];m2=np.mean(z*z)
        if m2:
            ck("B independent Binder proxy",near(q["binder"],1-np.mean(z**4)/(3*m2*m2)))
        ck("B independent abs M mean",near(q["abs_m"],np.mean(x[:,0])))
    # Audit the protocol's categorical change/refusal distinction separately:
    # the original B result collapses these under category_or_unavailable.
    bykey={tuple(item["key"]):item for item in m}
    metadata_counts=collections.Counter()
    for system,split,block,ctl in itertools.product(range(2),range(2),range(12),range(2)):
        left=bykey[system,split,block,ctl]["views"];right=bykey[system,split,block,ctl+1]["views"]
        for view,entry in left.items():
            for f,v in entry["fields"].items():
                w=right[view]["fields"][f]
                if v["status"]==w["status"]=="AVAILABLE_CATEGORY":
                    metadata_counts["categorical_changed" if v["value"]!=w["value"] else "categorical_unchanged"]+=1
                elif v["status"]==w["status"]=="AVAILABLE_POINT":
                    metadata_counts["numeric_comparable"]+=1
                else:
                    metadata_counts["unavailable_or_mixed_status"]+=1
                    metadata_counts[f'status_pair:{v["status"]}->{w["status"]}']+=1
    ck("B Q4 separate classification count",sum(metadata_counts[k] for k in ("categorical_changed","categorical_unchanged","numeric_comparable","unavailable_or_mixed_status"))==2*2*12*2*7*29)
    # Complete blocks, each score's rounded pooled Brier equals the
    # arithmetic mean over equal sized HELD blocks, not per-window inference.
    n=0
    for k,variants in r["prediction"].items():
        for v in variants.values():
            for label,z in v["models"].items():
                ck("B Brier by independent block",len(z["block_brier"])==12 and near(z["brier"],sum(z["block_brier"])/12))
                n+=1
    ck("B fit inventory",n==r["n_model_fits"])
    return {"measurement_sha256":sha(priv/"measurements_R2.json"),"slots":dict(slots),"fits":n,
            "raw_configurations":int(np.prod(X.shape[:6])),"no_available_zero_slots_counter":slots.get("AVAILABLE_ZERO",0),"independent_Q4_metadata_partition":dict(metadata_counts)}
def C():
    d=P/"C/public";cells=compressed(d/"cells.json.gz");pred=compressed(d/"predictions.json.gz");result=read(d/"results.json")
    ck("C both held groups and pairs",len(cells)==256 and result["rows"]==256)
    ck("C final hash",result["monolith_sha"]==CORE)
    groups=collections.defaultdict(list)
    for row in cells:groups[row["group"]].append(row)
    for group,q in groups.items():
        ck("C group split independent",all(r["split"]==("DEV" if group<32 else "HELD") for r in q))
        ck("C group profile and actuator pairing",len(q)==4 and {(x["profile"],x["target"]) for x in q}=={(a,b) for a in ("Fast","Robust") for b in (0,1)})
        for row in q:
            ck("C comparable declared samples",row["n"]==(256 if row["profile"]=="Fast" else 512))
            for view,y in row["views"].items():
                ck("C 29 fields retained",len(y["est"])==29)
    keyed=collections.defaultdict(dict)
    for p in pred:
        key=(p["profile"],p["model"]);idx=(p["group"],p["target"])
        ck("C prediction unique and held",idx not in keyed[key] and p["group"]>=32)
        keyed[key][idx]=p["prob"]
    for profile,r in result["results"].items():
        for name,z in r["scores"].items():
            values=keyed[(profile,name)]
            ck("C independent recomputed Brier",near(z["brier"],math.fsum((p-y)**2 for (_,y),p in values.items())/64))
        for contrast,q in r["primary_comparisons"].items():
            a,b=contrast.split(" -> ")
            for typ in ("LR","ET"):
                av=keyed[(profile,a+"/"+typ)];bv=keyed[(profile,b+"/"+typ)]
                dgroup=np.array([sum((av[g,y]-y)**2-(bv[g,y]-y)**2 for y in (0,1))/2 for g in range(32,64)])
                ck("C independent matched group gain",near(q[typ]["gain"],dgroup.mean()))
                rng=np.random.default_rng(1180304)
                ci=np.quantile(dgroup[rng.integers(32,size=(2000,32))].mean(axis=1),[.005,.995])
                ck("C paired 99% bootstrap R2",np.allclose(q[typ]["ci99"],ci,rtol=0,atol=1e-13))
                ck("C positive gate consistent",q[typ]["positive_gate"]==bool(ci[0]>0))
            ck("C joint gate conjunction",q["joint_gate"]==all(q[t]["positive_gate"] for t in ("LR","ET")))
        for s in "ARC":
            for field in next(iter(cells))["views"][s]["est"]:
                signs=collections.Counter()
                for g in range(32,64):
                    a,b=sorted([r for r in groups[g] if r["profile"]==profile],key=lambda r:r["target"])
                    a=a["views"][s]["est"][field]["value"];b=b["views"][s]["est"][field]["value"]
                    signs["unavailable" if not (isinstance(a,(float,int)) and isinstance(b,(float,int))) else
                          "positive" if b>a else "negative" if b<a else "zero"]+=1
                q=r["Q4_signed_per_estimator"][s+"/"+field]
                ck("C independent signed field counts",all(q[k]==signs[k] for k in ("positive","negative","zero","unavailable")))
    rp=read(d/"replay_verification.json");ck("C replay verification",rp["all_exact"])
    return {"groups":len(groups),"prediction_records":len(pred),"batteries":result["batteries"],"source_not_used":True}
def D():
    d=P/"D";r=read(d/"public/result.json");raw=read(d/"private/derived.json");rows=raw["rows"]
    ck("D byte replay result", (d/"public/result.json").read_bytes()==(d/"private/replay.json").read_bytes())
    ck("D full derived replay",(d/"private/derived.json").read_bytes()==(d/"private/replay_derived.json").read_bytes())
    groups=collections.defaultdict(dict)
    for x in rows:groups[x["group"]][x["mode"]]=x
    ck("D group cardinality",len(groups)==48 and len(rows)==336)
    counts=0
    for g,x in groups.items():
        for a,b in (("PH","I_PH"),("EXT","I_EXT"),("CTX","I_CTX")):
            for f in ("base","features","transversal_base","raw_cohen","deltas"):
                ck("D independent exact alias fields",x[a][f]==x[b][f])
            counts+=1
    ck("D exact alias count",counts==144)
    for q,v in r["scores"].items():
        for typ,z in v.items():
            ck("D selected only min DEV Brier",z["selected_on_DEV"]==min(z["calibration_brier_all_variants"],key=lambda k:(z["calibration_brier_all_variants"][k],k)))
            if not q.endswith("_observed"):
                for v2 in z["held"].values():
                    ck("D physical target Brier lower bound",v2["Brier"]>=1/14-1e-13)
                    ck("D matched alias probability equality",v2["max_alias_probability_difference"]==0)
    for k,deltas in rows[0]["deltas"].items():
        a=[abs(x["deltas"][k]) for x in groups_values(groups) if x["group"]<24 and x["mode"]=="NULL" and isinstance(x["deltas"][k],(int,float))]
        threshold=None if len(a)<8 else np.quantile(a,.95)
        q=r["Q4"]["field_threshold"][k]
        ck("D independent DEV per field threshold",q==threshold if threshold is None else near(q,threshold))
        cnt=collections.Counter()
        for row in rows:
            if row["group"]<24:continue
            v=row["deltas"][k]
            if isinstance(v,str):key="category_changed" if v.split("->")[0]!=v.split("->")[-1] else "category_unchanged"
            elif v is None or threshold is None:key="unavailable"
            else:key="up" if v>threshold else "down" if v< -threshold else "within_null_threshold"
            cnt[key]+=1
        ck("D independent per-field signed counts",dict(cnt)==r["Q4"]["per_field"][k])
    return {"aliases":counts,"groups":len(groups),"physical_Brier_lower_bound":1/14,"Q4_fields_flux_pairs":len(rows[0]["deltas"])}
def groups_values(groups):
    return (x for g in groups.values() for x in g.values())
def main():
    result={"archive":hist(),"A":A(),"B":B(),"C":C(),"D":D(),
            "scope":"independent selected static and raw-output checks; not physical reproduction or peer review"}
    result["checks"]=dict(checks);result["assertion_count"]=sum(checks.values())
    (HERE/"INDEPENDENT_REVIEW.json").write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k not in ("checks","A")},sort_keys=True,indent=2))
if __name__=="__main__":main()
