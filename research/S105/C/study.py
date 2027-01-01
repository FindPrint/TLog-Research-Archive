#!/usr/bin/env python3
"""S105-C: finite exact acquisition and conditional randomization. Python + NumPy."""
import argparse
import hashlib
import itertools
import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
PROTOCOL = json.loads((ROOT / "protocol.json").read_text())
ACTIONS = tuple("ABCDEF")
HYPS = tuple(itertools.product((0, 1), (0, 1), (0, 1), (-1, 1), (1, 2)))
TARGET = tuple(2 * h[0] + h[1] for h in HYPS)
FULL = (1 << len(HYPS)) - 1
CTX = tuple(sum(1 << i for i, h in enumerate(HYPS) if h[2] == c) for c in (0, 1))


def responses(h):
    """Fixed, declared integer code; no additive effect learned from HELD."""
    a, b, c, p, g = h
    return (
        p * g * (a + b - 1) + 2 * c,
        p * g * (2 * a - 1) + c * 2 * (2 * b - 1),
        p * g * (2 * b - 1) + (1 - c) * 2 * (2 * a - 1),
        3 * p * g + 2 * c,
        4 * c + p,
        g * (2 * (a ^ b) - 1) + p * (a - b),
        3 * (a - b) if c == 0 else 3 * (a + b - 1),
    )


RC = np.array([responses(h) for h in HYPS], dtype=int)
OBS = []
for j in range(7):
    obs = {}
    for i, center in enumerate(RC[:, j]):
        for y in range(int(center) - 1, int(center) + 2):
            obs[y] = obs.get(y, 0) | 1 << i
    OBS.append(obs)


@lru_cache(None)
def targets(mask):
    return frozenset(TARGET[i] for i in range(len(HYPS)) if mask & (1 << i))


def contexts(mask):
    return tuple(c for c in (0, 1) if mask & CTX[c])


def step(mask, j, y):
    return mask & OBS[j].get(int(y), 0)


@lru_cache(None)
def branches(mask, j):
    return tuple(step(mask, j, y) for y in sorted(OBS[j]) if step(mask, j, y))


def score(counts):
    return max(counts), sum(counts) / len(counts)


@lru_cache(None)
def choose(mask, remaining, depth):
    if mask == 0:
        return remaining[0], (0, 0.0, 0.0)
    records = []
    for j in remaining:
        bs = branches(mask, j)
        if depth == 1:
            worst, avg = score(tuple(len(targets(m)) for m in bs))
            s = (worst, avg, avg)
        else:
            sub = tuple(choose(m, tuple(x for x in remaining if x != j), depth - 1)[1] for m in bs)
            worst, avg = score(tuple(t[0] for t in sub))
            s = (worst, avg, sum(t[2] for t in sub) / len(sub))
        records.append((s, j))
    s, j = min(records)
    return j, s


def fixed_pair(context):
    initial = FULL if context is None else CTX[context]
    masks = [step(initial, 0, y) for y in sorted(OBS[0]) if step(initial, 0, y)]
    records = []
    for pair in itertools.combinations(range(1, 7), 2):
        all_counts = []
        for m in masks:
            for m1 in branches(m, pair[0]):
                for m2 in branches(m1, pair[1]):
                    all_counts.append(len(targets(m2)))
        records.append((score(all_counts), pair))
    return min(records)[1]


FIXED = {c: fixed_pair(c) for c in (None, 0, 1)}


def run_policy(method, y, declared, random_pair):
    mask = step(FULL if declared is None else CTX[declared], 0, y[0])
    initial = mask
    remain = tuple(range(1, 7))
    chosen = []
    for depth in (2, 1):
        if method == "fixed_pair":
            j = FIXED[declared][2 - depth]
        elif method == "random_pair":
            j = random_pair[2 - depth]
        elif method == "simple_context":
            if depth == 2:
                j = 4 if declared is None else (1 if declared == 0 else 2)
            elif declared is not None:
                j = 6
            else:
                cs = contexts(mask)
                j = (1 if cs[0] == 0 else 2) if len(cs) == 1 else 6
        else:
            j, _ = choose(mask, remain, depth if method == "adaptive_minimax_two_step" else 1)
        mask = step(mask, j, y[j])
        chosen.append(j)
        remain = tuple(x for x in remain if x != j)
    return initial, mask, tuple(chosen)


def exact_witness():
    records = []
    for y in sorted(OBS[0]):
        m = step(FULL, 0, y)
        j, s = choose(m, tuple(range(1, 7)), 2)
        records.append({"baseline": y, "n_hypotheses": m.bit_count(), "targets": sorted(targets(m)),
                        "first_best": ACTIONS[j-1], "worst_remaining_targets": s[0]})
    # An exact nonidentifiability witness from uncalibrated relative views A/B only.
    aliases = []
    for i, h in enumerate(HYPS):
        for k in range(i + 1, len(HYPS)):
            if TARGET[i] != TARGET[k] and np.array_equal(RC[i, :3], RC[k, :3]):
                aliases.append([list(h), list(HYPS[k]), RC[i, :3].tolist()])
    # A direct common-report path under a two-step budget; the Bellman table certifies optimal worst case.
    return {"baseline_minimax": records, "aliases_baseline_A_B": aliases,
            "fixed_pairs": {str(c): [ACTIONS[j-1] for j in pair] for c, pair in FIXED.items()}}


def c8():
    rng = np.random.default_rng(PROTOCOL["seeds"]["c8_held"])
    n = PROTOCOL["C8"]["worlds_per_arm"]
    methods = PROTOCOL["C8"]["methods"]
    arms = PROTOCOL["C8"]["arms"]
    output = {}
    pair_list = tuple(itertools.combinations(range(1, 7), 2))
    for arm in arms:
        tallies = {m: {"unique_correct": 0, "unique_wrong": 0, "empty": 0, "ambiguous": 0,
                       "true_target_excluded": 0, "true_hypothesis_excluded": 0,
                       "target_count_total": 0, "first_views": {x: 0 for x in ACTIONS},
                       "paths": {}, "wrong_example": None} for m in methods}
        all_potential_covered = 0
        for row in range(n):
            k = int(rng.integers(len(HYPS)))
            h = HYPS[k]
            t = TARGET[k]
            eps = rng.integers(-1, 2, size=7)
            if arm == "prob_unknown_context":
                out = rng.random(7) < .004
                eps[out] = rng.choice((-2, 2), size=int(out.sum()))
            all_potential_covered += int(np.all(np.abs(eps) <= 1))
            y = RC[k].copy() + eps
            declared = h[2] if arm == "hard_correct_context" else 1 - h[2] if arm == "hidden_wrong_context" else None
            if arm == "hidden_gain_drift":
                # Gain changes after baseline, to an undeclared gain 3.
                y[1:] = np.array(responses((*h[:4], 3)))[1:] + eps[1:]
            elif arm == "hidden_sensor_bias":
                y[1] += 3
                y[2] -= 3
            rand = pair_list[int(rng.integers(len(pair_list)))]
            for m in methods:
                initial, mask, path = run_policy(m, y, declared, rand)
                ts = targets(mask)
                rec = tallies[m]
                rec["target_count_total"] += len(ts)
                rec["true_target_excluded"] += int(t not in ts)
                rec["true_hypothesis_excluded"] += int(not mask & (1 << k))
                rec["first_views"][ACTIONS[path[0]-1]] += 1
                pathstr = "".join(ACTIONS[j-1] for j in path)
                rec["paths"][pathstr] = rec["paths"].get(pathstr, 0) + 1
                if len(ts) == 0:
                    rec["empty"] += 1
                elif len(ts) > 1:
                    rec["ambiguous"] += 1
                elif t in ts:
                    rec["unique_correct"] += 1
                else:
                    rec["unique_wrong"] += 1
                    if rec["wrong_example"] is None:
                        rec["wrong_example"] = {"hypothesis": list(h), "truth": t, "declared_context": declared,
                            "baseline": int(y[0]), "measurements": [[ACTIONS[j-1], int(y[j])] for j in path],
                            "reported_target": next(iter(ts))}
        for rec in tallies.values():
            rec["coverage"] = 1 - rec["true_target_excluded"] / n
            rec["decision_rate"] = (rec["unique_correct"] + rec["unique_wrong"]) / n
            rec["mean_target_count"] = rec["target_count_total"] / n
            rec["retained_risk"] = rec["unique_wrong"] / (rec["unique_correct"] + rec["unique_wrong"]) if rec["decision_rate"] else None
        output[arm] = {"n": n, "all_potential_noise_within_declared_radius": all_potential_covered,
                       "methods": tallies}
    nominal = output[arms[0]]["methods"]
    gates = [
        all(output[a]["methods"][m]["true_hypothesis_excluded"] == 0 for a in arms[:2] for m in methods),
        nominal["adaptive_minimax_two_step"]["unique_correct"] - nominal["fixed_pair"]["unique_correct"] >= .05*n,
        nominal["adaptive_minimax_two_step"]["unique_correct"] - nominal["greedy"]["unique_correct"] >= .02*n,
        output[arms[2]]["methods"]["adaptive_minimax_two_step"]["coverage"] >= .972,
        all(output[a]["methods"]["adaptive_minimax_two_step"]["unique_wrong"] == 0 for a in arms[3:])
    ]
    return {"arms": output, "gates_passed": [bool(x) for x in gates], "exact_witness": exact_witness()}


def assignments():
    sets = [tuple(itertools.combinations(range(5*s, 5*(s+1)), k)) for s, k in enumerate((1, 2, 3))]
    cond = np.zeros((math.prod(map(len, sets)), 15), dtype=np.int8)
    for i, grp in enumerate(itertools.product(*sets)):
        cond[i, sum(grp, ())] = 1
    glob = np.zeros((math.comb(15, 6), 15), dtype=np.int8)
    for i, grp in enumerate(itertools.combinations(range(15), 6)):
        glob[i, grp] = 1
    return cond, glob


def statistics(A, y):
    # Fixed 6 treated, 9 controls; centered and studentized over the exact design support.
    v = (A.astype(float) @ y) / 6 - ((1 - A).astype(float) @ y) / 9
    avg = v.mean(axis=0)
    sd = v.std(axis=0)
    if np.any(sd == 0):
        raise ArithmeticError("Degenerate endpoint encountered")
    return np.abs((v - avg) / sd)


def rank_p(ref, obs):
    return ((ref[:, None] >= obs[None, :] - 1e-12).sum(axis=0) / len(ref))


def c7():
    rng = np.random.default_rng(PROTOCOL["seeds"]["c7_held"])
    cond, globe = assignments()
    cond_index = {tuple(row): i for i, row in enumerate(cond)}
    glob_index = {tuple(row): i for i, row in enumerate(globe)}
    n = PROTOCOL["C7"]["worlds_per_arm"]
    alpha = .05
    records = {}
    exact_max = 0
    n_verified = 0
    max_subset = 0
    subset_verified = 0
    # Independent calendars, frozen RNG. Exact ranks across all 500 assignments.
    for arm in PROTOCOL["C7"]["arms"]:
        rec = {"conditional_global_rejections": 0, "conditional_true_null_FWER": 0,
               "naive_global_rejections": 0, "naive_true_null_FWER": 0,
               "unadjusted_conditional_true_null_FWER": 0, "conditional_alt_endpoint_detection": [0, 0, 0],
               "exact_sharp_null_calendar_max": None, "exact_sharp_subset_calendar_max": None}
        for _ in range(n):
            strata = np.repeat(np.arange(3), 5)
            latent = rng.normal(size=15)
            # Independent outcome calendar, strong stratum effect and shared within-stratum factor.
            y0 = (strata[:, None] * np.array([2.4, 2.0, -1.5, 1.3, -2.6])[None, :]
                  + latent[:, None] * np.array([1.0, .7, -.4, .6, -.8])[None, :]
                  + .65 * rng.normal(size=(15, 5)))
            if arm == "global_sharp_null_hidden_selection":
                logits = 1.2 * (cond @ latent)
                prob = np.exp(logits - logits.max())
                i = int(rng.choice(len(cond), p=prob / prob.sum()))
            else:
                i = int(rng.integers(len(cond)))
            z = cond[i]
            gi = glob_index[tuple(z)]
            null_slice = slice(0, 2) if arm == "partial_sharp_null_uniform" else slice(None)
            observed = y0.copy()
            if arm == "partial_sharp_null_uniform":
                observed[:, 2:] += z[:, None] * np.array([.8, 1.2, 1.6])
            tc = statistics(cond, observed)
            tg = statistics(globe, observed)
            mc = tc.max(axis=1)
            mg = tg.max(axis=1)
            pc = rank_p(mc, tc[i]); pg = rank_p(mg, tg[gi])
            pu = np.array([(tc[:, j] >= tc[i, j] - 1e-12).mean() for j in range(5)])
            rec["conditional_global_rejections"] += int(np.any(pc <= alpha))
            rec["naive_global_rejections"] += int(np.any(pg <= alpha))
            rec["conditional_true_null_FWER"] += int(np.any(pc[null_slice] <= alpha))
            rec["naive_true_null_FWER"] += int(np.any(pg[null_slice] <= alpha))
            rec["unadjusted_conditional_true_null_FWER"] += int(np.any(pu[null_slice] <= alpha))
            if arm == "global_sharp_null_uniform":
                sorted_mc = np.sort(mc)
                p_all = (len(mc) - np.searchsorted(sorted_mc, mc - 1e-12, side="left")) / len(mc)
                size = float(np.mean(p_all <= alpha))
                exact_max = max(exact_max, size); n_verified += 1
            if arm == "partial_sharp_null_uniform":
                for j in range(3):
                    rec["conditional_alt_endpoint_detection"][j] += int(pc[2+j] <= alpha)
                ms = tc[:, :2].max(axis=1)
                p_subset = (len(ms) - np.searchsorted(np.sort(ms), ms - 1e-12, side="left")) / len(ms)
                max_subset = max(max_subset, float(np.mean(p_subset <= alpha))); subset_verified += 1
                assert np.all(pc[:2] >= rank_p(ms, tc[i, :2]))
        if arm == "global_sharp_null_uniform":
            rec["exact_sharp_null_calendar_max"] = exact_max
        elif arm == "partial_sharp_null_uniform":
            rec["exact_sharp_subset_calendar_max"] = max_subset
        records[arm] = rec
    g = PROTOCOL["C7"]["arms"]
    gates = [exact_max <= alpha, records[g[0]]["conditional_true_null_FWER"] / n <= .075,
             records[g[2]]["conditional_true_null_FWER"] / n <= .075]
    return {"n_per_arm": n, "conditional_assignments": len(cond), "naive_assignments": len(globe),
            "exact_calendars_verified": n_verified, "exact_partial_subset_calendars_verified": subset_verified,
            "arms": records, "quantitative_gates_passed": gates}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, default=ROOT/"result.json")
    args = p.parse_args()
    result = {"protocol_sha256": hashlib.sha256((ROOT/"protocol.json").read_bytes()).hexdigest(),
              "C8": c8(), "C7": c7()}
    args.output.write_text(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print("C8 gates", result["C8"]["gates_passed"], "C7", result["C7"]["quantitative_gates_passed"])


if __name__ == "__main__":
    main()
