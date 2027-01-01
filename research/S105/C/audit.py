#!/usr/bin/env python3
"""Independent finite-set and exact-rational checks, plus report reconciliation."""
import bisect
import hashlib
import itertools
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path

import numpy as np
import study

ROOT = Path(__file__).resolve().parent
H = tuple(itertools.product(range(2), range(2), range(2), (-1, 1), (1, 2)))
J = tuple(range(1, 7))
checks = Counter()


def check(ok, name):
    if not ok:
        raise AssertionError(name)
    checks[name] += 1


def codes(h):
    a, b, c, p, g = h
    x, z = 2*a-1, 2*b-1
    return (p*g*(x+z)//2 + 2*c,
            p*g*x+2*c*z, p*g*z+2*(1-c)*x,
            3*p*g+2*c, 4*c+p,
            g*(-1 if a==b else 1)+p*(a-b),
            3*((a-b) if c==0 else (a+b-1)))


T = {h: 2*h[0]+h[1] for h in H}
C = {h: codes(h) for h in H}


def support(Hs, j, y):
    return tuple(h for h in Hs if abs(C[h][j]-y) <= 1)


def nr(Hs):
    return len({T[h] for h in Hs})


def split(Hs,j):
    possible = sorted({C[h][j]+e for h in Hs for e in (-1,0,1)})
    return tuple(support(Hs,j,y) for y in possible)


def mask(Hs):
    return sum(1 << H.index(h) for h in Hs)


def independent_bellman(Hs, budget, eligible):
    # Exhaustive tree minimax; independent set representation. Tie-breaking not needed for theorem.
    if budget==0:
        return nr(Hs)
    return min(max(independent_bellman(child,budget-1,tuple(k for k in eligible if k!=j))
                   for child in split(Hs,j)) for j in eligible)


def audit_c8():
    for i,h in enumerate(H):
        check(C[h] == tuple(study.RC[i]), "response_code")
    for c in (None,0,1):
        H0 = tuple(h for h in H if c is None or c==h[2])
        for m in split(H0,0):
            n = len(m); sm = mask(m)
            check(sm.bit_count()==n, "initial_candidate_set")
            for depth in (1,2):
                j,obj = study.choose(sm,J,depth)
                val = independent_bellman(m,depth,J)
                check(val==obj[0], "bellman_worst_count")
                after = max(independent_bellman(child,depth-1,tuple(k for k in J if k!=j)) for child in split(m,j))
                check(val==after, "chosen_action_attains_minimax")
            for j in J:
                for ch in split(m,j):
                    for k in J:
                        if k==j:
                            continue
                        for terminal in split(ch,k):
                            check(study.targets(mask(terminal))=={T[h] for h in terminal}, "terminal_target_sets")
    # For each candidate and every path of hard-bound reports, independently show true model remains feasible.
    for c in (None,0,1):
        for h in H:
            if c is not None and c!=h[2]:
                continue
            H0 = tuple(q for q in H if c is None or q[2]==c)
            for e0 in (-1,0,1):
                m = support(H0,0,C[h][0]+e0)
                for j,k in itertools.permutations(J,2):
                    for e1,e2 in itertools.product((-1,0,1),repeat=2):
                        m2 = support(support(m,j,C[h][j]+e1),k,C[h][k]+e2)
                        check(h in m2, "all_hard_bound_paths_keep_true_hypothesis")
    a,b = H[H.index((0,0,0,-1,1))], H[H.index((1,1,1,-1,1))]
    check(C[a][:3]==C[b][:3] and T[a]!=T[b], "exact_alias_diff_target")
    # With shared bounded iid errors, the joint report distribution for views baseline,A,B coincides.
    dist=lambda h: Counter(tuple(x+e for x,e in zip(C[h][:3],eps)) for eps in itertools.product((-1,0,1),repeat=3))
    check(dist(a)==dist(b), "exact_alias_joint_distribution")


def audit_c7():
    cond, globe = study.assignments()
    expected=sorted(tuple(int(i in grp) for i in range(15))
        for grp in itertools.combinations(range(15),6)
        if [sum(s*5 <= j < (s+1)*5 for j in grp) for s in range(3)]==[1,2,3])
    check(sorted(map(tuple,cond))==expected, "conditional_assignment_support")
    check(len(set(map(tuple,globe)))==5005, "unstratified_assignment_support")
    # Integer outcomes remove ambiguity: compare exact squared standardized maxima to floating ranks.
    rng=np.random.default_rng(study.PROTOCOL["seeds"]["audit"])
    for calendar in range(8):
        y=rng.integers(-15,16,size=(15,5))
        vals=[]
        for a in cond.tolist():
            vals.append([5*sum(a[i]*int(y[i,j]) for i in range(15)) -2*sum(int(y[i,j]) for i in range(15))
                         for j in range(5)])
        mean_num=[sum(row[j] for row in vals) for j in range(5)]
        delta=[[len(vals)*v-mean_num[j] for j,v in enumerate(row)] for row in vals]
        denominator=[sum(row[j]**2 for row in delta) for j in range(5)]
        exact=[[Fraction(v*v,denominator[j]) for j,v in enumerate(row)] for row in delta]
        mx=[max(row) for row in exact]; smx=sorted(mx)
        tc=study.statistics(cond,y)
        mfc=tc.max(axis=1)
        subset=[max(row[:2]) for row in exact]
        ssub=sorted(subset)
        sizes=[]
        for i,row in enumerate(exact):
            exactp=[Fraction(len(mx)-bisect.bisect_left(smx,x),len(mx)) for x in row]
            pf=study.rank_p(mfc,tc[i])
            for p,q in zip(exactp,pf):
                check(abs(float(p)-q)<1e-13, "exact_rational_adjusted_p")
            for j in range(2):
                psub=Fraction(len(mx)-bisect.bisect_left(ssub,row[j]),len(mx))
                check(exactp[j]>=psub, "subset_max_dominance")
            sizes.append(any(p<=Fraction(1,20) for p in exactp))
        check(sum(sizes)<=25, "exact_size_bound")
    r=json.loads((ROOT/"result.json").read_text())
    for a,v in r["C8"]["arms"].items():
        for m,u in v["methods"].items():
            check(u["unique_correct"]+u["unique_wrong"]+u["empty"]+u["ambiguous"]==v["n"], "counts_sum")
            check(sum(u["paths"].values())==v["n"] and sum(u["first_views"].values())==v["n"],
                  "path_counts_sum")
            check(u["unique_wrong"]+u["empty"] <= u["true_target_excluded"] <= u["true_hypothesis_excluded"],
                  "exclusion_order")
            check(u["coverage"]==1-u["true_target_excluded"]/v["n"],"coverage_reconcile")


if __name__=="__main__":
    audit_c8(); audit_c7()
    result={"checks":dict(checks),"total":sum(checks.values()),
            "input_sha256":hashlib.sha256((ROOT/"result.json").read_bytes()).hexdigest(),
            "pass":True}
    (ROOT/"audit.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(result)
