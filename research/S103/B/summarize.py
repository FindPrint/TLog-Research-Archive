import json,numpy as np,hashlib,collections
from pathlib import Path
p=Path(__file__).parent
a=json.loads((p/"DEV_CAL.json").read_text());b=json.loads((p/"HELD.json").read_text())
res={"counts":{"DEV_CAL_decisions":a["decisions"],"HELD_decisions":b["decisions"],"audit_checks":a["audit"]["checks"],"DEV_CAL_checks":a["checks"],"HELD_checks":b["checks"]},"aliases":b["audit"]["aliases"],"held_pooled":{}}
for kind in ("NOMINAL","HIDDEN_BIAS","THIRDLAW","OUT_GRID"):
 for n in (3,4,5):
  rows=[r for r in b["rows"] if r["kind"]==kind and r["n"]==n];out={}
  for m in ("FIXED_OPT","MIDPOINT","GREEDY_FIXED","ADAPTIVE"):
   v=[r["policies"][m] for r in rows]
   out[m]={"n":len(v),"correct_only_origin":sum(x["correct_only"] for x in v),"wrong_only_origin":sum(x["wrong_only"] for x in v),"unique_any":sum(len(x["families"])==1 for x in v),"ambiguous":sum(x["status"]=="AMBIGUOUS" for x in v),"neither":sum(x["status"]=="NEITHER" for x in v)}
   if m!="ADAPTIVE":
    dif=np.array([int(x["policies"]["ADAPTIVE"]["correct_only"])-int(x["policies"][m]["correct_only"]) for x in rows])
    rng=np.random.default_rng(int.from_bytes(hashlib.sha256(f"S103B-pooled|{kind}|{n}|{m}".encode()).digest()[:8],"little"))
    boot=dif[rng.integers(0,len(dif),(1000,len(dif)))].mean(1)
    out[m]["adaptive_gain_pp"]=float(dif.mean()*100);out[m]["adaptive_ci95_pp"]=(100*np.quantile(boot,[.025,.975])).tolist()
  res["held_pooled"][f"{kind}|{n}"]=out
# Same group's observations/latent candidate shared across number of scales; quantify paired decision reversals.
rev={}
for policy in ("FIXED_OPT","MIDPOINT","GREEDY_FIXED","ADAPTIVE"):
 rows=[r for r in b["rows"] if r["kind"]=="NOMINAL"]
 g=collections.defaultdict(dict)
 for x in rows:g[(x["e"],x["family"],x["group"])][x["n"]]=x["policies"][policy]
 for i,j in [(3,4),(4,5),(3,5)]:
  vals=[(v[i]["correct_only"],v[j]["correct_only"]) for v in g.values()]
  rev[f"{policy}|{i}→{j}"]={"gains":sum(not x and y for x,y in vals),"losses":sum(x and not y for x,y in vals),"n":len(vals)}
res["paired_counts_not_nested"]=rev
(p/"SUMMARY.json").write_text(json.dumps(res,indent=2,sort_keys=True)+"\n")
print(json.dumps(res,indent=2))
