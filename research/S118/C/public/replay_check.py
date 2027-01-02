#!/usr/bin/env python3
"""Check byte equality and registered structural invariants on S118-C outputs."""
import argparse, collections, gzip, hashlib,json,sys
from pathlib import Path
import numpy as np,scipy,sklearn
HERE=Path(__file__).resolve().parent
def sha(b): return hashlib.sha256(b).hexdigest()
def main():
    a=argparse.ArgumentParser(); a.add_argument("--public",type=Path,default=HERE); a.add_argument("--replay",type=Path,required=True); a.add_argument("--out",type=Path,default=HERE/"replay_verification.json"); a=a.parse_args()
    records=[]
    for n in ["results.json","cells.json.gz","predictions.json.gz","individual_results.json"]:
        x=(a.public/n).read_bytes(); y=(a.replay/n).read_bytes(); assert x==y,n
        records.append({"file":n,"size":len(x),"sha256":sha(x),"identical":True})
    cells=json.loads(gzip.decompress((a.public/"cells.json.gz").read_bytes())); preds=json.loads(gzip.decompress((a.public/"predictions.json.gz").read_bytes())); runs=json.loads((a.public/"results.json").read_bytes())
    checks=collections.Counter()
    def ck(k,b): checks[k]+=1; assert b,k
    groups=collections.defaultdict(list)
    for row in cells:
        groups[row["group"]].append(row)
        ck("correct_sample_count",row["n"]=={"Fast":256,"Robust":512}[row["profile"]])
        ck("three_flux",set(row["views"])==set("ARC"))
        for v in row["views"].values():
            ck("29_unique",len(v["est"])==29)
            ck("valid_sha256",len(v["raw_sha256"])==64)
            for f in v["est"].values():
                ck("typed_numeric_or_category",f["value"] is None or isinstance(f["value"],(int,float,str)))
    ck("groups",len(groups)==64)
    for g,rr in groups.items():
        ck("split",set(r["split"] for r in rr)=={("DEV" if g<32 else "HELD")})
        ck("paired",set((r["profile"],r["target"]) for r in rr)=={(p,y) for p in ("Fast","Robust") for y in (0,1)})
        ck("common_controls",len(set((r["rpm"],r["load"],r["mechanism"],r["context"]) for r in rr))==1)
    keyset=set()
    for p in preds:
        ck("held_only",p["group"]>=32)
        ck("valid_probability",0<=p["prob"]<=1)
        key=(p["profile"],p["model"],p["group"],p["target"]); ck("prediction_key_unique",key not in keyset); keyset.add(key)
    for profile,r in runs["results"].items():
        for k,v in r["scores"].items():
            pp=[p for p in preds if p["profile"]==profile and p["model"]==k]
            ck("64_held_predictions",len(pp)==64)
            ck("computed_brier",abs(np.mean([(p["prob"]-p["target"])**2 for p in pp])-v["brier"])<1e-14)
        for v in r["quadrants"].values(): ck("quadrant_counts",sum(v.values())==32)
        for v in r["Q4_signed_per_estimator"].values(): ck("q4_counts",sum(v[k] for k in ["positive","negative","zero","unavailable"])==32)
    out={"artifacts":records,"all_exact":True,"checks":dict(checks),"environment":{"python":sys.version.split()[0],"numpy":np.__version__,"scipy":scipy.__version__,"sklearn":sklearn.__version__},"raw_CWRU_not_included":True}
    a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    print(sum(checks.values()),"assertions; replay equality confirmed")
if __name__=="__main__": main()
