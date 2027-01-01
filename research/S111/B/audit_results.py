#!/usr/bin/env python3
"""Independent arithmetic and contract audit of published S111-B result files."""
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

D = Path(__file__).resolve().parent
R = D / "results"
report = json.loads((R / "results.json").read_text())
protocol = json.loads((D / "PROTOCOLE_S111_B.json").read_text())
check_count = 0


def check(cond, label):
    global check_count
    if not cond:
        raise AssertionError(label)
    check_count += 1


def close(x, y, label):
    check(math.isclose(x, y, abs_tol=2e-14, rel_tol=2e-14), label)


check(report["protocol_sha256"] == hashlib.sha256((D / "PROTOCOLE_S111_B.json").read_bytes()).hexdigest(), "protocol hash")
for name in ("GEL_PROTOCOLE.sha256", "GEL_SCRIPT.sha256"):
    expected, filename = (D / name).read_text().strip().split(maxsplit=1)
    check(hashlib.sha256((D / filename).read_bytes()).hexdigest() == expected, name)
rows = defaultdict(list)
for row in csv.DictReader((R / "group_metrics.csv").open()):
    k = row["family"], row["view"], row["policy"]
    rows[k].append(row)
    check(int(row["n"]) == protocol["points_per_group"], "n")
    check(int(row["scalar_budget"]) == 2 * int(row["n"]), "equal budget")
    check(sum(int(row[f"sensor{i}"]) for i in range(3)) == int(row["n"]), "one scalar")
    check(0 <= int(row["selective_errors"]) <= int(row["accepted"]) <= int(row["n"]), "risk counts")
    check(0 <= float(row["brier"]) <= 1 and 0 <= float(row["error"]) <= 1, "scores")
    close(float(row["coverage"]), int(row["accepted"]) / int(row["n"]), "row coverage")
check(len(rows) == 32, "2 families x 4 views x 4 policies")
for (fi, view, policy), group in rows.items():
    group.sort(key=lambda r: int(r["group"]))
    check([int(r["group"]) for r in group] == list(range(96)), "held groups")
    v = report["families"][fi]["views"][view][policy]
    count = sum(int(r["n"]) for r in group)
    accepted = sum(int(r["accepted"]) for r in group)
    err = sum(int(r["selective_errors"]) for r in group)
    check((count, accepted, err) == (v["n"], v["accepted"], v["selective_errors"]), "aggregate totals")
    check([sum(int(r[f"sensor{i}"]) for r in group) for i in range(3)] == v["sensor_counts"], "aggregate sensor counts")
    close(math.fsum(float(r["brier"]) for r in group) / 96, v["brier"], "brier")
    close(math.fsum(float(r["error"]) for r in group) / 96, v["error"], "error")
    close(accepted / count, v["coverage"], "coverage")
    close(err / accepted, v["selective_risk"], "risk")
    close(math.fsum(float(r["correct_complement_route"]) for r in group) / 96,
          v["correct_complement_route"], "routing")
    c = v["by_true_context"]
    check(sum(c[str(i)]["n"] for i in range(3)) == count, "context counts")
    check(sum(c[str(i)]["accepted"] for i in range(3)) == accepted, "context accepted")
    check(sum(c[str(i)]["selective_errors"] for i in range(3)) == err, "context errors")
    close(math.fsum(c[str(i)]["n"] * c[str(i)]["brier"] for i in range(3)) / count, v["brier"], "context Brier")
    idx = np.random.default_rng([protocol["seed_roots"]["bootstrap"], protocol["families"].index(fi)]).integers(96, size=(10000, 96))
    den = np.array([int(r["accepted"]) for r in group])[idx].sum(axis=1)
    num = np.array([int(r["selective_errors"]) for r in group])[idx].sum(axis=1)
    for a, b in zip(np.quantile(num[den > 0] / den[den > 0], [.025, .975]), v["risk_ci95_cluster_bootstrap"]):
        close(a, b, "bootstrap risk")
    for a, b in zip(np.quantile(den / (96 * 96), [.025, .975]), v["coverage_ci95_cluster_bootstrap"]):
        close(a, b, "bootstrap coverage")
for fi in protocol["families"]:
    d = report["families"][fi]
    selections = json.loads((R / f"learned_{fi}.json").read_text())
    # Files are learned snapshots serialized before generating HELD.
    check(selections == d["frozen_choices"], "frozen policy consistency")
    for c, scores in selections["calibration_scores"]["by_context"].items():
        check(selections["adaptive_sensors_by_context"][c] == min(range(3), key=lambda j: scores[j]), "CAL choice")
    a = np.array([float(r["brier"]) for r in rows[(fi, "valid", "adaptive_cal_context")]])
    idx = np.random.default_rng([protocol["seed_roots"]["bootstrap"], protocol["families"].index(fi)]).integers(96, size=(10000, 96))
    for comp, desc in zip(("fixed_cal_best", "fixed_alternating_01"), d["primary"]):
        z = np.array([float(r["brier"]) for r in rows[(fi, "valid", comp)]])
        delta = z - a
        close(delta.mean(), desc["improvement"], "primary difference")
        for m, n in zip(np.quantile(delta[idx].mean(axis=1), [.00625, .99375]), desc["ci98_75"]):
            close(m, n, "primary group bootstrap")
        check(desc["pass"] == (desc["improvement"] >= .015 and desc["ci98_75"][0] > 0), "primary gate")
    clean = d["views"]["valid"]["adaptive_cal_context"]
    inverted = d["views"]["inverted_01"]["adaptive_cal_context"]
    hidden = d["views"]["hidden_null_as_prior_normal"]["adaptive_cal_context"]
    missing = d["views"]["unknown_context"]["adaptive_cal_context"]
    check(d["operational_gate"] == (clean["coverage"] >= .6 and clean["risk_ci95_cluster_bootstrap"][1] <= .2), "operational")
    check(inverted["selective_risk"] > .45 and clean["selective_risk"] < .2, "inversion witness")
    check(hidden["by_true_context"]["2"]["coverage"] > .95, "hidden null witness")
    check(clean["by_true_context"]["2"]["coverage"] < .15, "declared null witness")
    check(missing["selective_risk"] > .3, "missing-context risk")
result = {"checks": check_count, "csv_rows": sum(map(len, rows.values())),
          "all_gate_aggregates_and_group_bootstrap_recomputed": True,
          "note": "Independently aggregated the saved held-group CSV rows, not an independent acquisition experiment."}
(D / "AUDIT_RESULTS.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
print(json.dumps(result, sort_keys=True))
