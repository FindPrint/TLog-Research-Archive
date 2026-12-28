"""Post-run cross-check, independent algebra; no generation of held data."""
import json, math, hashlib
from pathlib import Path
from statistics import mean
P=Path(__file__).resolve().parent
models=("R2","R4","R5","R8","CROSSOVER")
dev=json.loads((P/"dev_groups.json").read_text())
held=json.loads((P/"held_groups.json").read_text())
fit=json.loads((P/"fitted_dev.json").read_text())
summary=json.loads((P/"held_summary.json").read_text())
n=0
def check(b):
    global n
    assert b
    n+=1
def close(a,b):
    return abs(a-b)<=2e-12
def alternate(c,x):
    # Multiply numerator and denominator by x*tanh(xH):
    tx=x*math.tanh(x*c["H"])
    return (c["D"]*x**5+c["T"]*x**3+c["G"]*x)*math.tanh(x*c["H"])/(c["rho"]+c["mass"]*tx)
check(fit["dev_groups_sha256"]==hashlib.sha256((P/"dev_groups.json").read_bytes()).hexdigest())
check(len(dev)==128 and len(held)==256)
check(not ({r["group_id"] for r in dev}&{r["group_id"] for r in held}))
check(not ({tuple(r["axis"]) for r in dev}&{tuple(r["axis"]) for r in held}))
for g in dev+held:
    c=g["metrology"]
    for i,x in enumerate(g["axis"]):
        for m in models[:-1]:
            check(close(g["predictions"][m][i],math.log(x**int(m[1:]))))
        check(close(g["predictions"]["CROSSOVER"][i], math.log(alternate(c,x))-math.log(alternate(c,1))))
        check(all(math.isfinite(g["predictions"][m][i]) for m in models))
for reg,s in summary.items():
    gs=[g for g in held if g["regime"]==reg]
    check(len(gs)==64)
    recomputed={}
    for m in models:
        vals=[[abs(a-b) for a,b in zip(g["response"],g["predictions"][m])] for g in gs]
        recomputed[m]=[mean(v) for v in vals]
        check(close(mean(recomputed[m]),s["loss"][m]))
        check(close(sum(max(v)<=fit["fit"][reg]["group_max_residual_q90"][m] for v in vals)/len(vals),s["coverage90_dev_fitted"][m]))
    for rival,c in s["contrasts"].items():
        e=[a-b for a,b in zip(recomputed[rival],recomputed[s["winner_declared"]])]
        check(all(close(a,b) for a,b in zip(e,c["group_differences"])))
        check(close(mean(e),c["gain"]))
        check(c["pass"]==(c["gain"]>.05 and c["ci95_percentile"][0]>0))
    check(s["gate"]==all(v["pass"] for v in s["contrasts"].values()))
print(f"{n} independent assertions passed")
