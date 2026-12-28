"""S76-B prespecified descriptive cube contrasts over controlled latent bits.
The total 2^6 grid is complete; each cell has different independent groups.
Missingness can bias conditional means; archive availability separately.
"""
import itertools,json,pathlib
import numpy as np
P=pathlib.Path(__file__).resolve().parent
rows=json.loads((P/'HELD.json').read_text())
preds=json.loads((P/'predictions.json').read_text())
bits=np.array([r['bits'] for r in rows])
truth=np.array([r['targets'] for r in rows])[:,1,:]
result={}
def contrast(a,ix,cell_signs):
    vals=[float(np.mean(a[q])) if int(q.sum()) else None for q in ix]
    return {"cell_values":vals,"cell_counts":[int(q.sum()) for q in ix],
            "interaction":None if any(v is None for v in vals) else sum(s*v for s,v in zip(cell_signs,vals))}
for order in [2,3]:
    for combo in itertools.combinations(range(6),order):
        cells=list(itertools.product([0,1],repeat=order))
        idx=[np.all(bits[:,combo]==np.array(vals),axis=1) for vals in cells]
        signs=[(-1)**sum(c) for c in cells]
        rec={"fields":{},"models":{},"cells":cells,"signs":signs}
        for wi,w in enumerate([64,128,256]):
            b=[r["views"][wi]["qualified"]["fields"] for r in rows];fld={}
            for n in b[0]:
                values=[x[n]["value"] for x in b];avail=np.array([v is not None for v in values])
                one={"availability":contrast(avail.astype(float),idx,signs)}
                if b[0][n]["kind"]=="numeric":
                    numeric=np.array([float(v) if v is not None else np.nan for v in values])
                    one["numeric_conditional_on_available"]=contrast(numeric,[q&avail for q in idx],signs)
                else:
                    one["categories"]={cat:contrast(np.array([v==cat for v in values],float),[q&avail for q in idx],signs)
                            for cat in sorted(set(v for v in values if v is not None))}
                fld[n]=one
            rec["fields"][str(w)]=fld
        for mode in ["SIMPLE","RAW29","H7_GROUP","H7_CLASS_6","H7_DROP_6","C7","C8","H8"]:
            err=(np.array(preds["128"][mode])[:,1,:]-truth)**2
            rec["models"][mode]={str(a):contrast(err[:,a],idx,signs) for a in range(6)}
        result["x".join(str(i+1) for i in combo)]=rec
assert len(result)==35
(P/"factorial_interactions.json").write_text(json.dumps(result,sort_keys=True,allow_nan=False,separators=(",",":"))+"\n")
print("35 interactions, 3045 field/window contrasts, availability retained")
