import json
from pathlib import Path
from collections import Counter
p=Path(__file__).parent
r=json.loads((p/"RESULTS.json").read_text())
s=json.loads((p/"INTEGRATION.json").read_text())
a=json.loads((p/"BOUNDARY_R1.json").read_text())
tot={}
for place in ("continuous","midpoint","discrete","discrete_midpoint"):
    rows=[x for x in r["rows"] if x["placement"]==place]
    counts=Counter()
    for x in rows:
        n=sum(x["counts"].values())
        typ="hidden" if x["hidden"] else "nominal"
        if x["form"]=="THIRD":
            counts.update({typ+"_third_n":n,typ+"_third_only":x["counts"].get("POWER_ONLY",0)+x["counts"].get("MARGINAL_ONLY",0),typ+"_third_neither":x["counts"].get("NEITHER",0)})
        else:
            counts.update({typ+"_n":n,typ+"_excluded":x["excluded"],typ+"_wrong":x["wrong_only"],typ+"_correct_only":x["counts"].get(x["form"]+"_ONLY",0),typ+"_ambiguous":x["counts"].get("AMBIGUOUS",0)})
    tot[place]=dict(counts)
n=sum(sum(x["counts"].values()) for x in r["rows"])
report={"decisions":n,"cells":len(r["rows"]),"oracle_metamorphic_checks":r["audit"],"integration_checks":len(s["checks"]),"r1_checks":a["checks"],"summary":tot,"monolith_unchanged":True,"physical_confirmed":False}
(p/"SUMMARY.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
print(json.dumps(report,indent=2))
