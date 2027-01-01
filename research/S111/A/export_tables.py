"""Deterministic tabular exports of the already measured JSON; no recalibration."""
import csv,gzip,json
from pathlib import Path
r=json.loads(Path("results.json").read_text())
a=json.loads(gzip.decompress(Path("signed_atlas.json.gz").read_bytes()))
held=json.loads(gzip.decompress(Path("HELD.json.gz").read_bytes()))
def table(p,header,rows):
    with open(p,"w",encoding="utf-8",newline="") as f:
        wr=csv.writer(f,lineterminator="\n");wr.writerow(header);wr.writerows(rows)
table("prospective_held.csv",["world","family","orientation","arm","target","q_abs_pearson_change","hard_prediction","logistic_probability"],
      [(w["i"],w["params"]["family"],w["params"]["orientation"],arm,j,q,int(h),p)
       for w,vals,hs,ps in zip(held,r["prospective"]["held_values"],r["prospective"]["hard"],r["prospective"]["held_probs"])
       for j,(arm,q,h,p) in enumerate(zip(["I","P"],vals,hs,ps))])
table("signed_counts.csv",["family","arm","stage","window","role","field","negative","zero","positive","missing"],
      [(*key.split(":"),row.get("-",0),row.get("0",0),row.get("+",0),row.get("missing",0)) for key,row in sorted(a["signs"].items())])
table("opposition_counts.csv",["family","arm","stage","window","role","field_increasing","field_decreasing","world_count"],
      [(*key.split(":")[:6],key.split(":")[6].removeprefix("up>"),v) for key,v in sorted(a["opposite_orientations"].items())])
# The key has trailing :down as an explicit directional label, omitted in CSV header.
table("comparison_models.csv",["view","representation","model","brier","features","refused_dispersion"],
      [(*key.split(":"),row["brier"],row["features"],row["refused_dispersion"]) for key,row in sorted(r["models"].items())])
