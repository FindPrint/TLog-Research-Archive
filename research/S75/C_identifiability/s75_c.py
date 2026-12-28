"""S75-C: independent metrology and measurement-null counterexample."""
import argparse
import csv
import json
from pathlib import Path
from statistics import NormalDist
import numpy as np

SEED = 75030017
N = 256
READINGS = 8
NORMAL = NormalDist()
Z = NORMAL.inv_cdf(.975)
MDE_Z = Z + NORMAL.inv_cdf(.8)
TRUTHS = {"stationary": (0., 0.), "instrument": (0., 2.),
          "physical": (2., 0.), "cancellation": (2., -2.)}
VIEWS = {"redundant": (1., 1.), "near_redundant": (.95, .95),
         "complementary": (0., 0.), "miscalibrated": (1., 0.)}


def wilson(k, n):
    if n == 0:
        return None
    p = k / n
    q = 1 + Z * Z / n
    center = (p + Z * Z / (2 * n)) / q
    radius = Z * (p * (1-p)/n + Z*Z/(4*n*n))**.5/q
    return [max(0., center-radius), min(1., center+radius)]


def qualification(c):
    if c == 1.:
        return None, None, "RANK_DEFICIENT"
    se = (1+c*c)**.5 / (READINGS**.5 * abs(1-c))
    mde = MDE_Z * se
    return se, mde, "QUALIFIED" if mde <= 2 else "INSUFFICIENT_RESOLUTION"


def probability(mean, sd, threshold):
    return NORMAL.cdf((-threshold-mean)/sd) + 1-NORMAL.cdf((threshold-mean)/sd)


def run(output):
    output.mkdir(parents=True, exist_ok=True)
    rows = []
    summary = {}
    rng = np.random.default_rng(SEED)
    for label, (theta, gain) in TRUTHS.items():
        noise = rng.normal(size=(N, 2, READINGS))
        a = theta + gain + noise[:, 0, :].mean(axis=1)
        reject_a = abs(a) > Z / READINGS**.5
        for name, (actual, declared) in VIEWS.items():
            b = theta + actual*gain + noise[:, 1, :].mean(axis=1)
            se, mde, status = qualification(declared)
            stat = None if se is None else (b-declared*a)/(1-declared)
            reject = None if status != "QUALIFIED" else abs(stat) > Z*se
            theoretical = None
            if reject is not None:
                theoretical = probability(theta+(actual-declared)*gain/(1-declared), se, Z*se)
            count = None if reject is None else int(reject.sum())
            key = name + "/" + label
            summary[key] = dict(true_physical=theta, true_instrument=gain, actual_c=actual,
                                declared_c=declared, n=N, budget=16, status=status,
                                stderr=se, mde=mde, measurement_rejections=int(reject_a.sum()),
                                measurement_reject_probability=probability(theta+gain,1/READINGS**.5,Z/READINGS**.5),
                                physical_rejections=count, rejection_probability=theoretical,
                                physical_ci=None if count is None else wilson(count,N))
            for i in range(N):
                rows.append(dict(truth=label, group=i, view=name, theta=theta, gain=gain,
                                 mean_a=float(a[i]), mean_b=float(b[i]), c_actual=actual,
                                 c_declared=declared, status=status,
                                 reject_measurement=int(reject_a[i]),
                                 estimated_theta=None if stat is None else float(stat[i]),
                                 reject_physical=None if reject is None else int(reject[i])))
    gates = {
        "naive_false_attribution": summary["redundant/instrument"]["measurement_rejections"]/N > .5,
        "abstention": all(summary[v+"/"+t]["status"]!="QUALIFIED"
                          for v in ("redundant","near_redundant") for t in TRUTHS),
        "complementary_fpr": all(summary["complementary/"+t]["physical_ci"][1] <= .10
                                 for t in ("stationary","instrument")),
        "complementary_power": all(summary["complementary/"+t]["physical_ci"][0] >= .80
                                   for t in ("physical","cancellation")),
        "miscalibration_false_attribution": summary["miscalibrated/instrument"]["physical_rejections"]/N > .5
    }
    # All views share A. The physics in the redundant model is structurally non-identifiable:
    # theta=0,g=2 and theta=2,g=0 have exactly the same distribution.
    assert qualification(1.)[2] == "RANK_DEFICIENT"
    assert qualification(.95)[2] == "INSUFFICIENT_RESOLUTION"
    assert qualification(0.)[2] == "QUALIFIED"
    for label in TRUTHS:
        assert len({summary[v+"/"+label]["measurement_rejections"] for v in VIEWS}) == 1
    result = dict(seed=SEED, independent_groups=N*len(TRUTHS), paired_views=len(rows),
                  summary=summary, gates=gates, n_pass=int(sum(gates.values())),
                  numpy_version=np.__version__, interpretation="synthetic Gaussian known-calibration model")
    with (output/"S75_C_results.json").open("w") as f:
        json.dump(result,f,indent=2,sort_keys=True,allow_nan=False);f.write("\n")
    with (output/"S75_C_groups.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(json.dumps({"groups":result["independent_groups"],"gates":gates},sort_keys=True))


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,required=True)
    run(parser.parse_args().output)
