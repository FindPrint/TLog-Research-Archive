import itertools,json,pathlib
import numpy as np
P=pathlib.Path(__file__).resolve().parent
rows=json.loads((P/'HELD.json').read_text())
preds=json.loads((P/'predictions.json').read_text())
bits=np.array([r['bits'] for r in rows])
truth=np.array([r['targets'] for r in rows])[:,1,:]
result={}
def c4(a,ix):
    vals=[float(np.mean(a[q])) if int(q.sum()) else None for q in ix]
    return {"cell_values":vals,"cell_counts":[int(q.sum()) for q in ix],
            "interaction":None if any(v is None for v in vals) else vals[0]-vals[1]-vals[2]+vals[3]}
for u,v in itertools.combinations(range(6),2):
    idx=[(bits[:,u]==a)&(bits[:,v]==b) for a,b in [(0,0),(0,1),(1,0),(1,1)]]
    rec={"fields":{}, "models":{}}
    for wi,w in enumerate([64,128,256]):
        b=[r["views"][wi]["qualified"]["fields"] for r in rows];fld={}
        for n in b[0]:
            values=[x[n]["value"] for x in b];avail=np.array([v is not None for v in values])
            one={"availability":c4(avail.astype(float),idx)}
            if b[0][n]["kind"]=="numeric":
                numeric=np.array([float(v) if v is not None else np.nan for v in values])
                one["numeric_conditional_on_available"]=c4(numeric,[q&avail for q in idx])
            else:
                one["categories"]={cat:c4(np.array([v==cat for v in values],float),[q&avail for q in idx]) for cat in sorted(set(v for v in values if v is not None))}
            fld[n]=one
        rec["fields"][str(w)]=fld
    for mode in ["SIMPLE","RAW29","H7_GROUP","C7","C8","H8"]:
        err=(np.array(preds["128"][mode])[:,1,:]-truth)**2
        rec["models"][mode]={str(a):c4(err[:,a],idx) for a in range(6)}
    result[f"{u+1}x{v+1}"]=rec
(P/"factorial_interactions.json").write_text(json.dumps(result,sort_keys=True,allow_nan=False,separators=(",",":"))+"\n")
