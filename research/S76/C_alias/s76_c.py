"""S76-C - exact symbolic observational alias and metrology challenge."""
from pathlib import Path
import argparse,csv,json,math
from statistics import NormalDist
import numpy as np
from scipy.stats import binom
N=512; SLOTS=64; T=SLOTS-1; M=24; CHECK=22
SEED=76031017; EA=.03
MODES=("redundant","complementary","buffered","shifted_context","noisy")
THRESHOLD=next(k for k in range(T+1) if binom.sf(k-1,T,.5)<=.05)
Z=NormalDist().inv_cdf(.975)

def wilson(k,n):
    if not n:return None
    p=k/n;den=1+Z*Z/n
    center=(p+Z*Z/(2*n))/den;radius=Z*math.sqrt(p*(1-p)/n+Z*Z/(4*n*n))/den
    return [max(0.,center-radius),min(1.,center+radius)]

def summary(rows):
    out={}
    for truth in ("D","R"):
        for mode in MODES:
            q=[r for r in rows if r["truth"]==truth and r["mode"]==mode]
            n=len(q);ok=sum(r["qualified"] for r in q)
            raw=sum(r["reject_c7"] for r in q);hit=sum(r["reject_qualified"]==1 for r in q)
            out[truth+"/"+mode]=dict(n=n,qualified=ok,raw_rejected=raw,qualified_rejected=hit,refused=n-ok,
                  coverage=ok/n,op_rej=hit/n,op_ci=wilson(hit,n),cond_rej=None if not ok else hit/ok,
                  cond_ci=wilson(hit,ok),design_power=q[0]["design_power"],challenge_pass=sum(r["challenge_pass"] for r in q))
    return out

def run(out):
    out.mkdir(parents=True,exist_ok=True)
    rows=[]
    for g in range(N):
        rng=np.random.default_rng([SEED,g])
        # Finite exact digit prefixes of a uniform point; never iterate a float.
        latent_a=rng.integers(0,2,SLOTS+1,dtype=np.int8)
        reset_b=rng.integers(0,2,SLOTS,dtype=np.int8)
        ea=rng.random(SLOTS)<EA; eb=rng.random(SLOTS)
        challenge_a=rng.integers(0,2,M+1,dtype=np.int8)
        challenge_b=rng.integers(0,2,M,dtype=np.int8)
        challenge_noise=rng.random(M)
        observed_a=np.bitwise_xor(latent_a[:SLOTS],ea)
        for truth in ("D","R"):
            true_b=latent_a[1:] if truth=="D" else reset_b
            for mode in MODES:
                err=.45 if mode=="noisy" else .03
                # True instrument map, independent declared design specified below.
                data_b=latent_a[:SLOTS] if mode=="redundant" else latent_a[1:] if mode in ("buffered","shifted_context") else true_b
                calibration_b=challenge_a[:M] if mode=="redundant" else challenge_a[1:] if mode=="buffered" else challenge_b
                ob=np.bitwise_xor(data_b,eb<err)
                cb=np.bitwise_xor(calibration_b,challenge_noise<err)
                k=int(np.count_nonzero(ob[:-1]==observed_a[1:]))
                ck=int(np.count_nonzero(cb==challenge_b))
                corr=(1-EA)*(1-err)+EA*err
                power=float(binom.sf(THRESHOLD-1,T,corr))
                compatible=mode!="redundant" and power>=.8
                challenge=ck>=CHECK;qual=compatible and challenge
                status="QUALIFIED" if qual else "DECLARED_REDUNDANT" if mode=="redundant" else "INSUFFICIENT_DESIGN_POWER" if not compatible else "CALIBRATION_CHALLENGE_FAILED"
                reject=k>=THRESHOLD
                rows.append(dict(gid=g,truth=truth,mode=mode,reading_budget=2*SLOTS+M,
                                 latent_a="".join(map(str,latent_a.tolist())),true_b="".join(map(str,true_b.tolist())),
                                 observed_a="".join(map(str,observed_a.tolist())),observed_b="".join(map(str,ob.tolist())),
                                 calibration_truth="".join(map(str,challenge_b.tolist())),calibration_observed="".join(map(str,cb.tolist())),
                                 error_b=err,k=k,challenge_k=ck,challenge_pass=int(challenge),design_power=power,
                                 p_c7=float(binom.sf(k-1,T,.5)),reject_c7=int(reject),status=status,qualified=int(qual),
                                 reject_qualified=int(reject) if qual else None,
                                 oracle_dynamic_label="ln2_per_step" if truth=="D" else "stochastic_reset_no_deterministic_exponent"))
    m=summary(rows)
    gates={
       "G1_complementary":all(m[t+"/complementary"]["coverage"]>=.9 for t in "DR")
            and m["R/complementary"]["op_ci"][1]<=.10 and m["D/complementary"]["op_ci"][0]>=.80,
       "G2_redundant_refused":all(m[t+"/redundant"]["qualified"]==0 for t in "DR"),
       "G3_buffer_detected":m["R/buffered"]["raw_rejected"]/N>=.90 and m["R/buffered"]["refused"]/N>=.90 and m["R/buffered"]["op_rej"]<=.10,
       "G4_context_shift_counterexample":m["R/shifted_context"]["op_rej"]>=.90,
       "G5_noisy_refused":all(m[t+"/noisy"]["qualified"]==0 and m[t+"/noisy"]["design_power"]<.8 for t in "DR")
    }
    # Symbolic exact observational alias A, and entire observed B alias under buffered/context-shift.
    for g in range(N):
        r=rows[g*10:(g+1)*10]
        assert len({x["observed_a"] for x in r})==1
        assert r[2]["observed_b"]==r[7]["observed_b"] and r[3]["observed_b"]==r[8]["observed_b"]
    result=dict(paired_independent_group_count=N,views=len(rows),reading_budget_per_view=2*SLOTS+M,
        threshold=THRESHOLD,exact_null_tail=float(binom.sf(THRESHOLD-1,T,.5)),
        exact_power_clean=float(binom.sf(THRESHOLD-1,T,(1-EA)**2+EA**2)),gates=gates,
        n_pass=int(sum(gates.values())),metrics=m,interpretation="analytic/synthetic, G4 counterexample not performance")
    with (out/"decisions.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    with (out/"summary.json").open("w") as f:json.dump(result,f,indent=2,sort_keys=True,allow_nan=False);f.write("\n")
    print(json.dumps({"threshold":THRESHOLD,"gates":gates},sort_keys=True))

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);run(p.parse_args().output)
