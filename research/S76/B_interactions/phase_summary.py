"""Secondary descriptive S76-B results; never changes frozen primary gates.
Separates onset, cessation, fixed phase and tangent sign in each horizon.
"""
import json,pathlib
import numpy as np
P=pathlib.Path(__file__).resolve().parent
rows=json.loads((P/"HELD.json").read_text())
pr=json.loads((P/"predictions.json").read_text())
targets=np.array([r["targets"] for r in rows])
initial=np.array([r["truth"]["latent_phase_at_cutoff"] for r in rows],int)
lambda_horizon=np.array([r["truth"]["future_mean_log_tangent"] for r in rows])
quality=np.array([r["quality"] for r in rows])
result={}
modes=["SIMPLE","RAW29","H7_CLASS_6","H7_DROP_6","C7","C8","H8"]
for hi,h in enumerate([32,96,192]):
    endpoint=targets[:,hi,5]
    switched=targets[:,hi,2].astype(bool)
    strata={"onset":switched&(initial==0),"cessation":switched&(initial==1),"regular_unchanged":(~switched)&(initial==0),"expanding_unchanged":(~switched)&(initial==1)}
    out={
        "n_switch":int(sum(switched)),
        "n_terminal_phase_expanding":int(sum(endpoint)),
        "n_positive_future_mean_log_tangent":int(sum(lambda_horizon[:,hi]>0)),
        "phase_vs_tangent_disagreement":int(sum(endpoint!=(lambda_horizon[:,hi]>0))),
        "strata":{}
    }
    for label,mask in strata.items():
        one={"n":int(sum(mask)),"window":{}}
        if not mask.any():out["strata"][label]=one;continue
        for w in ["64","128","256"]:
            one["window"][w]={}
            for m in modes:
                p=np.array(pr[w][m])[:,hi,5]
                one["window"][w][m]={"brier":float(np.mean((p[mask]-endpoint[mask])**2)),
                                     "error":int(sum((p[mask]>=.5)!=endpoint[mask]))}
        out["strata"][label]=one
    result[str(h)]=out
result["MaxLyapunov_initial_phase"]={}
for wi,w in enumerate([64,128,256]):
    vals=np.array([np.nan if r["views"][wi]["qualified"]["fields"]["MaxLyapunov"]["value"] is None else float(r["views"][wi]["qualified"]["fields"]["MaxLyapunov"]["value"]) for r in rows])
    one={}
    for q in ["clean","quantized","gapped","noisy","ALL"]:
        for phase in [0,1]:
            ix=(initial==phase)&((quality==q) if q!="ALL" else True)
            n=int(ix.sum());finite=ix&np.isfinite(vals)
            one[q+"_"+str(phase)]={"n":n,"n_available":int(finite.sum()),"n_positive":int(sum(vals[finite]>0)),"median":float(np.median(vals[finite])) if finite.any() else None}
    result["MaxLyapunov_initial_phase"][str(w)]=one
(P/"phase_summary.json").write_text(json.dumps(result,sort_keys=True,allow_nan=False,indent=2)+"\n")
