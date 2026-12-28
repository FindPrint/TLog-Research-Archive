"""Independent controlled scale-law calculation; standard library only."""
import argparse
import hashlib
import json
import math
import random
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
PROTOCOL = ROOT / "protocol.json"
MODELS = ("R2", "R4", "R5", "R8", "CROSSOVER")
REGIMES = ("dry_bending", "wet_bending", "dry_crossover", "wet_crossover")


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def loguniform(rng, lo, hi):
    return math.exp(rng.uniform(math.log(lo), math.log(hi)))


def config(rng, regime):
    # Units normalized by k0 and reference bending stiffness.
    wet = regime.startswith("wet")
    bending = regime.endswith("bending")
    return dict(D=loguniform(rng, .7, 1.4),
                T=loguniform(rng, .0001, .0003) if bending else loguniform(rng, .6, 1.8),
                G=(loguniform(rng, .00001, .0001) if bending else loguniform(rng, .6, 1.5)) if wet else 0.,
                rho=loguniform(rng, .8, 1.2) if wet else 0.,
                mass=(loguniform(rng, .0001, .0005) if bending else loguniform(rng, .15, .5)) if wet else loguniform(rng, .7, 1.5),
                H=(loguniform(rng, 15, 30) if bending else loguniform(rng, .8, 2.2)) if wet else 1.)


def dispersion(c, x):
    # omega²=(D k⁴+T k²+rho g)/(mass+rho/(k tanh(kH))).
    # Coefficients are dimensionless and G denotes independent gravity stiffness.
    kn = c["D"] * x**4 + c["T"] * x*x + c["G"]
    md = c["mass"] + c["rho"] / (x * math.tanh(x*c["H"]))
    return kn / md


def predict(c, model, x):
    if model == "CROSSOVER":
        return math.log(dispersion(c,x) / dispersion(c,1.))
    return int(model[1:]) * math.log(x)


def qualify(c, xs):
    for x in (1., *xs):
        frac = c["D"] * x**4/(c["D"]*x**4+c["T"]*x*x+c["G"])
        if frac <= .98:
            return False
        if c["rho"] and (x*c["H"] < 4 or c["mass"]*x*math.tanh(x*c["H"])/c["rho"] > .01):
            return False
    return True


def generate(split, protocol):
    rng = random.Random(protocol["seeds"][split])
    xs = protocol["axes"][split]
    result = []
    for regime in REGIMES:
        for i in range(protocol["groups"][split]):
            truth = config(rng, regime)
            metrology = {k: v*math.exp(rng.gauss(0,.03)) for k,v in truth.items()}
            anchor = math.log(dispersion(truth,1.)) + rng.gauss(0,.01)
            measurements = [math.log(dispersion(truth,x)) + rng.gauss(0,.01) - anchor for x in xs]
            estimates = {m:[predict(metrology,m,x) for x in xs] for m in MODELS}
            result.append(dict(group_id=f"{split}:{regime}:{i:03d}",regime=regime,truth=truth,
                               metrology=metrology,axis=xs,anchor_log_omega2=anchor,
                               response=measurements,predictions=estimates,qualified=qualify(metrology,xs)))
    return result


def loss(g, m):
    return mean(abs(a-b) for a,b in zip(g["response"],g["predictions"][m]))


def max_loss(g, m):
    return max(abs(a-b) for a,b in zip(g["response"],g["predictions"][m]))


def fit(groups):
    state={}
    for regime in REGIMES:
        gs=[g for g in groups if g["regime"]==regime]
        losses={m:mean(loss(g,m) for g in gs) for m in MODELS}
        best=min(MODELS[:-1],key=lambda m:(losses[m],m))
        # Split-conformal-style group-max residual calibration (not a guarantee under changed scales).
        quant={m:sorted(max_loss(g,m) for g in gs)[min(len(gs),math.ceil(.9*(len(gs)+1)))-1] for m in MODELS}
        state[regime]={"dev_mean_loss":losses,"best_fixed":best,"group_max_residual_q90":quant}
    return state


def boot(diffs, rng):
    vals=sorted(mean(rng.choices(diffs,k=len(diffs))) for _ in range(20000))
    return [vals[499],vals[19499]]


def evaluate(groups,state,protocol):
    rng=random.Random(protocol["seeds"]["bootstrap"])
    summary={}
    for regime in REGIMES:
        gs=[g for g in groups if g["regime"]==regime]
        losses={m:mean(loss(g,m) for g in gs) for m in MODELS}
        coverage={m:sum(max_loss(g,m)<=state[regime]["group_max_residual_q90"][m] for g in gs)/len(gs) for m in MODELS}
        winner = {"dry_bending":"R4","wet_bending":"R5"}.get(regime,"CROSSOVER")
        comps=[m for m in MODELS[:-1] if m!=winner] if regime.endswith("bending") else [state[regime]["best_fixed"]]
        contrasts={}
        for rival in comps:
            diffs=[loss(g,rival)-loss(g,winner) for g in gs]
            ci=boot(diffs,rng)
            gain=mean(diffs)
            contrasts[rival]={"gain":gain,"ci95_percentile":ci,"group_differences":diffs,"pass":gain>.05 and ci[0]>0}
        summary[regime]={"winner_declared":winner,"n":len(gs),"qualified":sum(g["qualified"] for g in gs),
                         "loss":losses,"coverage90_dev_fitted":coverage,"contrasts":contrasts,
                         "gate":all(v["pass"] for v in contrasts.values())}
    return summary


def selftest():
    d=dict(D=1.,T=0.,G=0.,rho=0.,mass=1.,H=20.)
    w=dict(D=1.,T=0.,G=0.,rho=1.,mass=0.,H=100.)
    assert abs(predict(d,"CROSSOVER",2)-4*math.log(2))<1e-12
    assert abs(predict(w,"CROSSOVER",2)-5*math.log(2))<1e-12
    assert qualify(d,[.5,4])
    assert qualify(w,[.5,4])
    assert not qualify({**d,"T":1.},[.5,4])
    assert all(predict(d,m,1.)==0 for m in MODELS)
    assert abs(predict(d,"CROSSOVER",.5)+predict(d,"CROSSOVER",2))<1e-12
    print("7/7 software controls")


def main():
    p=argparse.ArgumentParser()
    p.add_argument("stage",choices=["selftest","dev","held"])
    p.add_argument("--out",type=Path,default=ROOT)
    p.add_argument("--frozen",type=Path,default=ROOT/"fitted_dev.json")
    p.add_argument("--permit",default="")
    args=p.parse_args()
    if args.stage=="selftest":
        selftest();return
    args.out.mkdir(parents=True,exist_ok=True)
    pr=json.loads(PROTOCOL.read_text())
    if args.stage=="dev":
        gs=generate("DEV",pr)
        save(args.out/"dev_groups.json",gs)
        save(args.out/"fitted_dev.json",{"protocol_sha256":digest(PROTOCOL),"run_sha256":digest(Path(__file__)),"fit":fit(gs),"dev_groups_sha256":digest(args.out/"dev_groups.json")})
    else:
        if args.permit!="REMOTE_PREHELD_EXACT_READBACK_GO":
            raise SystemExit("Held execution requires explicit authorization")
        f=json.loads(args.frozen.read_text())
        if f["protocol_sha256"]!=digest(PROTOCOL) or f["run_sha256"]!=digest(Path(__file__)):
            raise SystemExit("Frozen digest mismatch")
        gs=generate("HELD",pr)
        save(args.out/"held_groups.json",gs)
        save(args.out/"held_summary.json",evaluate(gs,f["fit"],pr))


if __name__=="__main__":
    main()
