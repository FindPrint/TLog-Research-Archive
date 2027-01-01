#!/usr/bin/env python3
"""S111-B prospective grouped synthetic acquisition experiment."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

HERE = Path(__file__).resolve().parent
PROTOCOL = HERE / "PROTOCOLE_S111_B.json"
FAMILIES = ("signed_linear", "unsigned_magnitude")
PARTITIONS = {"DEV": 48, "CAL": 48, "HELD": 96}
SEEDS = {"DEV": 11102001, "CAL": 11102002, "HELD": 11102003}
VIEWS = ("valid", "inverted_01", "hidden_null_as_prior_normal", "unknown_context")
POLICIES = ("fixed_cal_best", "fixed_alternating_01", "adaptive_cal_context", "oracle_true_context_non_deployable")
THRESHOLDS = np.linspace(.5, .95, 19)
N = 96
B = 10000


@dataclass(frozen=True)
class Dataset:
    x: np.ndarray  # [group, time, sensor]
    y: np.ndarray
    context: np.ndarray
    alias: np.ndarray
    seed_ids: tuple[int, ...]


def generate(family: str, partition: str) -> Dataset:
    """No data across partitions share a generator seed."""
    family_id = FAMILIES.index(family)
    xs, ys, cs, aliases, seed_ids = [], [], [], [], []
    for i in range(PARTITIONS[partition]):
        child = np.random.SeedSequence([SEEDS[partition], family_id, i])
        rng = np.random.default_rng(child)
        seed_ids.append(int(child.generate_state(1, dtype=np.uint64)[0]))
        start = int(rng.integers(2))
        contexts = [start ^ (j % 2) for j in range(6)]
        for loc in sorted(rng.choice(np.arange(1, 7), size=2, replace=False)):
            contexts.insert(int(loc), 2)
        c = np.repeat(contexts, 12)
        assert c.shape == (N,)
        y = np.empty(N, dtype=np.int64)
        y[0] = rng.integers(2)
        flips = rng.random(N - 1) < .31
        for t in range(1, N):
            y[t] = y[t - 1] ^ int(flips[t - 1])
        # Sensor-specific block calibration nuisances are not fed to policies.
        gain = rng.uniform(.85, 1.15)
        offset = rng.normal(0, .18, 2)
        good = (
            gain * (2 * y - 1) * 1.12 + rng.normal(0, .83, N)
            if family == "signed_linear"
            else gain * rng.choice([-1., 1.], N) * (.28 + 2.10 * y)
            + rng.normal(0, .60, N)
        )
        good = np.where(c == 2, rng.normal(0, 1.15, N), good)
        bad = rng.normal(0, 1.15, N)
        instrument_noise = rng.normal(0, .35, N)
        # Physical interpretation P: signal moves between physical channels.
        f0 = np.where(c == 1, bad, good) + offset[0]
        f1 = np.where(c == 1, good, bad) + offset[1]
        f2 = f0 + instrument_noise
        xx = np.column_stack((f0, f1, f2))
        # Instrumental interpretation I: physical good channel remains #0,
        # but a context-switched observation permutation swaps the wiring.
        latent = np.column_stack((good, bad))
        perm = np.stack((np.where(c == 1, 1, 0), np.where(c == 1, 0, 1)), axis=1)
        aliased = latent[np.arange(N)[:, None], perm] + offset
        aliased = np.column_stack((aliased, aliased[:, 0] + instrument_noise))
        xs.append(xx)
        ys.append(y)
        cs.append(c)
        aliases.append(aliased)
    return Dataset(np.array(xs), np.array(ys), np.array(cs), np.array(aliases), tuple(seed_ids))


def features(x: np.ndarray) -> np.ndarray:
    """Same predeclared representation for signed and magnitude generators."""
    return np.column_stack((x, x * x))


@dataclass
class Learner:
    scaler: StandardScaler
    model: LogisticRegression

    def predict(self, x: np.ndarray) -> np.ndarray:
        return self.model.predict_proba(self.scaler.transform(features(x)))[:, 1]


def fit(dev: Dataset) -> dict[tuple[int, int], Learner]:
    """Only DEV used for model fitting; CAL selects acquisition and abstention."""
    models = {}
    for ctx in (-1, 0, 1, 2):
        mask = np.ones(dev.y.shape, dtype=bool) if ctx == -1 else dev.context == ctx
        for sensor in range(3):
            z = features(dev.x[:, :, sensor][mask])
            scaler = StandardScaler().fit(z)
            model = LogisticRegression(C=1.0, max_iter=1000, solver="lbfgs", random_state=0)
            model.fit(scaler.transform(z), dev.y[mask])
            models[ctx, sensor] = Learner(scaler, model)
    return models


def all_sensor_predictions(models, x: np.ndarray, context: np.ndarray) -> np.ndarray:
    """Only used for fully instrumented DEV/CAL or offline diagnostic."""
    p = np.empty_like(x)
    for ctx in (-1, 0, 1, 2):
        mask = context == ctx
        for sensor in range(3):
            if mask.any():
                p[:, :, sensor][mask] = models[ctx, sensor].predict(x[:, :, sensor][mask])
    return p


def select_policy(cal: Dataset, p: np.ndarray) -> tuple[int, dict[int, int], dict]:
    scores = ((p - cal.y[:, :, None]) ** 2).mean(axis=(0, 1))
    by_context = {
        ctx: ((p[cal.context == ctx] - cal.y[cal.context == ctx, None]) ** 2).mean(axis=0)
        for ctx in range(3)
    }
    best = int(np.argmin(scores))
    adaptive = {ctx: int(np.argmin(by_context[ctx])) for ctx in range(3)}
    return best, adaptive, {"all": scores.tolist(), "by_context": {str(k): v.tolist() for k, v in by_context.items()}}


def observed_context(true_context: np.ndarray, view: str) -> np.ndarray:
    c = true_context.copy()
    if view == "inverted_01":
        c = np.where(c < 2, 1 - c, c)
    elif view == "hidden_null_as_prior_normal":
        for row in c:
            prev = int(row[0])
            assert prev in (0, 1)
            for t in range(N):
                if row[t] == 2:
                    row[t] = prev
                else:
                    prev = int(row[t])
    elif view == "unknown_context":
        c.fill(-1)
    elif view != "valid":
        raise ValueError(view)
    return c


def choices(context, policy, fixed, adaptive, *, oracle_context=None) -> np.ndarray:
    """No target, future or candidate measurements used in choice.
    Oracle is an explicitly non-deployable reference."""
    if policy == "fixed_cal_best":
        return np.full(context.shape, fixed, dtype=np.int64)
    if policy == "fixed_alternating_01":
        return np.broadcast_to(np.arange(context.shape[1]) % 2, context.shape).copy()
    if policy == "adaptive_cal_context":
        return np.vectorize(lambda c: adaptive.get(int(c), fixed), otypes=[int])(context)
    if policy == "oracle_true_context_non_deployable":
        if oracle_context is None:
            raise ValueError("oracle needs true regime")
        return np.where(oracle_context == 2, fixed, oracle_context)
    raise ValueError(policy)


def predict_chosen(models, x, context, chosen) -> np.ndarray:
    """Extract one selected measurement per time point and predict."""
    selected = np.take_along_axis(x, chosen[:, :, None], axis=2)[:, :, 0]
    p = np.empty_like(selected)
    for ctx in (-1, 0, 1, 2):
        for sensor in range(3):
            mask = (context == ctx) & (chosen == sensor)
            if mask.any():
                p[mask] = models[ctx, sensor].predict(selected[mask])
    assert np.isfinite(p).all() and ((0 <= p) & (p <= 1)).all()
    return p


def calibrate_threshold(p, y) -> float | None:
    confidence = np.maximum(p, 1 - p)
    err = (p >= .5) != y
    # Threshold sequence ascending, so first feasible one maximizes coverage.
    for t in THRESHOLDS:
        keep = confidence >= t
        if keep.any() and err[keep].mean() <= .15:
            return float(t)
    return None


def summary(y, p, keep, chosen, truth):
    err = (p >= .5) != y
    return {
        "n": int(y.size),
        "brier": float(np.square(y - p).mean()),
        "error": float(err.mean()),
        "coverage": float(keep.mean()),
        "accepted": int(keep.sum()),
        "selective_errors": int((err & keep).sum()),
        "selective_risk": float(err[keep].mean()) if keep.any() else None,
        "sensor_counts": [int((chosen == i).sum()) for i in range(3)],
        "correct_complement_route": float(((chosen == truth) | ((truth == 0) & (chosen == 2)))[truth < 2].mean()) if (truth < 2).any() else None,
    }


def bootstrap_percentile(values: np.ndarray, indices: np.ndarray, qlo, qhi):
    replicates = values[indices].mean(axis=1)
    return [float(v) for v in np.quantile(replicates, [qlo, qhi])]


def boot_risk(y, p, keep, indices):
    n = keep.sum(axis=1)
    e = (((p >= .5) != y) & keep).sum(axis=1)
    denom = n[indices].sum(axis=1)
    numer = e[indices].sum(axis=1)
    risk = numer[denom > 0] / denom[denom > 0]
    return [float(v) for v in np.quantile(risk, [.025, .975])] if risk.size else None


def redact_unchosen(x, chosen):
    """Audit: replacing unacquired candidates must not affect answers."""
    mask = np.arange(3)[None, None, :] == chosen[:, :, None]
    return np.where(mask, x, 9999.0)


def run(out: Path) -> None:
    out.mkdir(exist_ok=True, parents=True)
    results = {
        "protocol_sha256": hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(),
        "families": {},
        "checks": {},
        "scope": "synthetic held-group comparison, not physical validation",
    }
    group_rows = []
    seed_ids = []
    check_count = 0
    for family_id, family in enumerate(FAMILIES):
        # No fitting/score calculations from HELD until model & policies fixed.
        dev, cal = generate(family, "DEV"), generate(family, "CAL")
        models = fit(dev)
        all_cal_p = all_sensor_predictions(models, cal.x, cal.context)
        fixed, adaptive, selection_scores = select_policy(cal, all_cal_p)
        thresholds = {}
        for policy in POLICIES:
            ch = choices(cal.context, policy, fixed, adaptive, oracle_context=cal.context)
            pp = predict_chosen(models, cal.x, cal.context, ch)
            thresholds[policy] = calibrate_threshold(pp, cal.y)

        # Freeze learned choices and threshold report BEFORE opening HELD.
        spec = {
            "fixed_sensor": fixed,
            "adaptive_sensors_by_context": adaptive,
            "calibration_scores": selection_scores,
            "confidence_thresholds": thresholds,
        }
        (out / f"learned_{family}.json").write_text(json.dumps(spec, indent=2, sort_keys=True) + "\n")
        held = generate(family, "HELD")
        for dataset in (dev, cal, held):
            seed_ids.extend(dataset.seed_ids)
            assert np.array_equal(dataset.x, dataset.alias)
            check_count += int(dataset.x.size)
        rng = np.random.default_rng([11102004, family_id])
        indices = rng.integers(len(held.y), size=(B, len(held.y)))
        family_result = {"frozen_choices": spec, "views": {}, "primary": []}
        clean = {}
        for view in VIEWS:
            context = observed_context(held.context, view)
            view_result = {}
            for policy in POLICIES:
                chosen = choices(context, policy, fixed, adaptive, oracle_context=held.context)
                assert chosen.shape == held.y.shape and (chosen >= 0).all() and (chosen < 3).all()
                p = predict_chosen(models, held.x, context, chosen)
                # Audit selection under future context mutation.
                mutated_ctx = context.copy()
                mutated_ctx[:, N // 2:] = 2
                changed = choices(mutated_ctx, policy, fixed, adaptive, oracle_context=held.context)
                np.testing.assert_array_equal(chosen[:, :N // 2], changed[:, :N // 2])
                # Audit prediction under mutation of all unobserved candidates
                # and future acquired observations (no global fit or normalization).
                np.testing.assert_array_equal(p, predict_chosen(models, redact_unchosen(held.x, chosen), context, chosen))
                modified = held.x.copy()
                modified[:, N // 2:, :] += 41
                np.testing.assert_array_equal(p[:, :N // 2], predict_chosen(models, modified, context, chosen)[:, :N // 2])
                check_count += int(3 * p.size + p.size // 2)
                threshold = thresholds[policy]
                keep = np.zeros_like(p, dtype=bool) if threshold is None else np.maximum(p, 1 - p) >= threshold
                value = summary(held.y, p, keep, chosen, held.context)
                value["points_per_decision"] = 2
                value["risk_ci95_cluster_bootstrap"] = boot_risk(held.y, p, keep, indices)
                value["coverage_ci95_cluster_bootstrap"] = bootstrap_percentile(keep.mean(axis=1), indices, .025, .975)
                value["by_true_context"] = {}
                for ctx in range(3):
                    mask = held.context == ctx
                    value["by_true_context"][str(ctx)] = summary(held.y[mask], p[mask], keep[mask], chosen[mask], held.context[mask])
                view_result[policy] = value
                if view == "valid":
                    clean[policy] = np.square(held.y - p).mean(axis=1)
                for g in range(len(held.y)):
                    v = summary(held.y[g], p[g], keep[g], chosen[g], held.context[g])
                    group_rows.append({
                        "family": family, "view": view, "policy": policy, "group": g,
                        "n": v["n"], "scalar_budget": 2 * v["n"], "brier": v["brier"], "error": v["error"],
                        "coverage": v["coverage"], "accepted": v["accepted"], "selective_errors": v["selective_errors"],
                        "correct_complement_route": v["correct_complement_route"],
                        "sensor0": v["sensor_counts"][0], "sensor1": v["sensor_counts"][1], "sensor2": v["sensor_counts"][2],
                    })
            family_result["views"][view] = view_result
        for comparator in ("fixed_cal_best", "fixed_alternating_01"):
            diff = clean[comparator] - clean["adaptive_cal_context"]
            effect = float(diff.mean())
            ci = bootstrap_percentile(diff, indices, .00625, .99375)
            family_result["primary"].append({
                "comparison": comparator + " minus adaptive_cal_context", "improvement": effect,
                "ci98_75": ci, "pass": bool(effect >= .015 and ci[0] > 0),
            })
        operational = family_result["views"]["valid"]["adaptive_cal_context"]
        family_result["operational_gate"] = bool(
            operational["coverage"] >= .60 and operational["risk_ci95_cluster_bootstrap"] is not None
            and operational["risk_ci95_cluster_bootstrap"][1] <= .20
        )
        results["families"][family] = family_result
    assert len(set(seed_ids)) == len(seed_ids)
    check_count += len(seed_ids)
    results["checks"] = {
        "scalar_comparisons_and_seed_ids": check_count,
        "unique_seed_ids": len(seed_ids),
        "all_aliases_exact": True,
        "unchosen_and_suffix_mutation_invariant": True,
        "acquisition_cost_per_policy_per_decision": 2,
        "shared_pilot_cost_per_decision": 4,
    }
    results["gates"] = {
        "all_four_primary": all(c["pass"] for v in results["families"].values() for c in v["primary"]),
        "all_clean_operational": all(v["operational_gate"] for v in results["families"].values()),
    }
    (out / "results.json").write_text(json.dumps(results, indent=2, sort_keys=True, allow_nan=False) + "\n")
    with (out / "group_metrics.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(group_rows[0]))
        w.writeheader()
        w.writerows(group_rows)
    print(json.dumps({"checks": results["checks"], "gates": results["gates"]}, sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE / "results")
    args = parser.parse_args()
    run(args.out)
