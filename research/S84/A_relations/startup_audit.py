#!/usr/bin/env python3
"""Check the already-realized IID startup rows against exact affine coefficient formula."""
import json,pathlib,numpy as np
from scipy.stats import chi2
seeds={"struct":841201,"nullheld":840991}
out={}
for phase,split in (("dev","struct"),("held","nullheld")):
    record=json.loads(pathlib.Path(phase,"startup_control.json").read_text())
    expect=[]
    for i in range(256):
        x=np.random.default_rng(np.random.SeedSequence([seeds[split],i,88])).normal(size=96)
        row=[]
        for n in (16,64):
            j=np.arange(n);w=2*(3*j-n+1)/(n*(n-1))
            assert abs(w.sum()-1)<1e-14 and abs(w@j-n)<1e-12
            row.append(x[n]-w@x[:n])
        expect.append(row)
    captured=np.asarray(record["rows"]);expect=np.asarray(expect)
    diff=float(np.max(np.abs(captured-expect)))
    assert diff<4e-13
    s2=captured.var(axis=0,ddof=1);v=np.array(record["expected_variance"]);stat=255*s2/v
    ci=np.column_stack((v*chi2.ppf(.025,255)/255,v*chi2.ppf(.975,255)/255))
    out[phase]={"max_abs_difference":diff,"rows_checked":512,"sample_variance":s2.tolist(),"expected_variance":v.tolist(),"sampling_95pct_interval_under_iid":ci.tolist(),
                "in_interval":((s2>=ci[:,0])&(s2<=ci[:,1])).tolist(),"empirical_ratio":float(s2[0]/s2[1]),"theoretical_ratio":float(v[0]/v[1])}
pathlib.Path("startup_audit.json").write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
print(json.dumps(out,indent=2))
