#!/usr/bin/env python3
"""Independent arithmetic/readback audit of S104-C public synthetic evidence."""
import argparse, hashlib, json, math, pathlib, statistics
from collections import Counter
import numpy as np

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("results",type=pathlib.Path)
    args=ap.parse_args()
    path=args.results
    blob=json.loads(path.read_text())
    aud=Counter()
    groups=blob["groups"]
    assert len(groups)==130 and len({r["id"] for r in groups})==130
    aud["group_ids"]+=130
    counts=Counter(r["split"] for r in groups)
    assert counts=={"train":30,"held":80,"challenge":20}
    for r in groups:
        assert len(r["return_counts"])==4
        assert all(len(v)==r["D"] for v in r["return_counts"])
        p=[sum(math.log(k/32768) for k in row) if all(row) else None for row in r["return_counts"]]
        ex=[sum(math.log(x) for x in row) for row in r["oracle_return_prob"]]
        # Equal log-step OLS slope from exact normal-equation simplification.
        w=[-3,-1,1,3]
        den=10*math.log(2)
        for q in range(3):
            e=math.fsum(v*z for v,z in zip(w,ex))/den+2*(q+1)
            assert abs(e-r["oracle_slope"][str(q)])<2e-12
            aud["independent_oracle_slopes"]+=1
            if all(v is not None for v in p):
                o=math.fsum(v*z for v,z in zip(w,p))/den+2*(q+1)
                assert abs(o-r["measurement_slope"][str(q)])<2e-12
                aud["independent_observed_slopes"]+=1
            else:
                assert r["measurement_slope"] is None
                aud["zero_count_refusals"]+=1
        assert len(r["dimension_estimates"])==8
        aud["individual_estimator_records"]+=8
        if r["family"]=="drift" and r["measurement_slope"] is not None:
            assert r["status"]=="OUTSIDE_NOMINAL_DRIFT_DECLARED"
            aud["drift_labeled"]+=1

    def get(row,e,q):
        d=row["D"]
        x=d if e=="known_D" else row["dimension_estimates"][e]["value"]
        y=row["measurement_slope"]
        if x is None or y is None:return None
        return x,y[str(q)],d,row["oracle_slope"][str(q)]
    train=[r for r in groups if r["split"]=="train"]
    held=[r for r in groups if r["split"]=="held"]
    challenge=[r for r in groups if r["split"]=="challenge"]
    fits=blob["summary"]["fits_train"]
    for e,by_q in fits.items():
        for q,f in by_q.items():
            data=[z for r in train if (z:=get(r,e,q)) is not None]
            x=[v[0] for v in data]; y=[v[1] for v in data]
            assert f["n"]==len(data)
            ref=statistics.mean([a+b for a,b in zip(x,y)])
            mx,my=statistics.mean(x),statistics.mean(y)
            b=math.fsum((a-mx)*(z-my) for a,z in zip(x,y))/math.fsum((a-mx)**2 for a in x)
            a=my-b*mx
            assert abs(ref-f["ref_fixed_slope"])<1e-12
            assert abs(a-f["affine"][0])<1e-12 and abs(b-f["affine"][1])<1e-12
            aud["train_only_parameters"]+=3
    for fam,table in blob["summary"]["tables"].items():
        rows=held if fam=="all_held" else challenge if fam=="drift" else [r for r in held if r["family"]==fam]
        for e,by_q in table.items():
            for q,t in by_q.items():
                vals=[v for r in rows if (v:=get(r,e,q)) is not None]
                assert t["n"]==len(vals) and t["total"]==len(rows)
                aud["denominators"]+=2
                if not vals: continue
                assert abs(t["dimension_mae"]-statistics.mean(abs(x-d) for x,y,d,o in vals))<1e-12
                f=fits[e][q]
                for m,err in t["slope_mae"].items():
                    def pred(x,y,d,o):
                        if m.startswith("R"):return int(m[1:])-x
                        if m=="fit_ref":return f["ref_fixed_slope"]-x
                        if m=="fit_affine":return f["affine"][0]+f["affine"][1]*x
                        if m=="physical_D_q_specific":return 2*(int(q)+1)-d
                        if m=="finite_fourier_oracle":return o
                        raise ValueError(m)
                    exp=statistics.mean(abs(pred(*v)-v[1]) for v in vals)
                    assert abs(exp-err)<1e-12
                    aud["held_or_challenge_mae"]+=1
    # Group-level differences in all predeclared comparisons, no pseudo-rep q.
    for key,c in blob["summary"]["comparisons"].items():
        assert c["n"]==40
        assert c["passes_margin_CI"]==(c["delta"]>.25 and c["ci95"][0]>0)
        aud["comparison_gate_logic"]+=1
    out={"result_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"assertion_counts":dict(aud),"total":sum(aud.values())}
    print(json.dumps(out,sort_keys=True,indent=2))
if __name__=="__main__":main()
