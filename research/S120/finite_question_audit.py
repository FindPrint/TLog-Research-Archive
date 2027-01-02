"""Exhaustive finite, domain-agnostic independent certificate audit."""
from itertools import product
from collections import Counter
import json
from pathlib import Path
import sys

def proj(ids, mapping, k):
    return {mapping[i] if k == 2 else mapping[i][k] for i in ids}

def status(L, U, mapping, k):
    low, high = proj(L, mapping, k), proj(U, mapping, k)
    if not U:
        return "REFUTED"
    if len(low) >= 2:
        return "AMBIGUOUS"
    if L and len(high) == 1:
        return "UNIQUE"
    return "UNRESOLVED"

def main():
    cnt = Counter()
    witnesses = {}
    domain = range(4)
    labels = list(product(range(2), repeat=2))
    for mapping in product(labels, repeat=4):
        for states in product(range(4), repeat=4):
            U = {i for i in domain if states[i] >= 1}
            E = {i for i in domain if states[i] >= 2}
            L = {i for i in domain if states[i] == 3}
            cnt['worlds'] += 1
            assert L <= E <= U
            for S, name in ((L,'L'),(E,'E'),(U,'U')):
                exact = proj(S,mapping,2)
                rect = set(product(proj(S,mapping,0),proj(S,mapping,1)))
                assert exact <= rect
                if exact != rect:
                    cnt['spurious_cartesian_'+name] += 1
                    witnesses.setdefault('marginals_not_joint',dict(mapping=mapping,support=sorted(S),joint=sorted(exact),cartesian=sorted(rect)))
            for k in range(3):
                st = status(L,U,mapping,k)
                true = proj(E,mapping,k)
                assert st != "REFUTED" or not true
                assert st != "AMBIGUOUS" or len(true) >= 2
                assert st != "UNIQUE" or len(true) == 1
                cnt["query_checks"] += 1
                cnt[st] += 1
                perfect = len(true) == 1
                if st == "UNIQUE" and L != U:
                    cnt["early_unique"] += 1
                if not L and len(proj(U,mapping,k)) == 1:
                    cnt["singleton_without_witness"] += 1
                    assert st == "UNRESOLVED"
                for i in U-L:
                    newL, newU = (L|{i}, U) if i in E else (L,U-{i})
                    new = status(newL,newU,mapping,k)
                    if st != "UNRESOLVED":
                        assert new == st
                        cnt["persistent_certificate"] += 1
                    cnt["refinement_checks"] += 1
    reads = labels
    masks = [{reads[i] for i in domain if n&(1<<i)} for n in range(1,16)]
    for a,b in product(masks, repeat=2):
        separable = any(all(rule[reads.index(x)]==0 for x in a) and all(rule[reads.index(x)]==1 for x in b) for rule in product((0,1),repeat=4))
        assert separable == not_overlap(a,b)
        cnt["joint_support_pairs"] += 1
        marginal_overlap = all({x[k] for x in a}&{x[k] for x in b} for k in (0,1))
        if separable:
            cnt["joint_separable"] += 1
            if marginal_overlap:
                cnt["joint_separable_marginals_overlap"] += 1
                witnesses.setdefault("joint_beats_marginals",dict(a=sorted(a),b=sorted(b)))
    assert cnt["early_unique"] and cnt["spurious_cartesian_E"] and cnt["joint_separable_marginals_overlap"]
    # Outside the declared support, a false theorem conclusion is possible.
    mapping=((0,0),(0,0),(1,1),(1,1))
    assert status({0},{0,1},mapping,0)=="UNIQUE" and len(proj({0,2},mapping,0))==2
    witnesses["invalid_upper_bound"]=dict(L=[0],U=[0,1],true_E=[0,2],mapping=mapping)
    return dict(counts=dict(cnt),witnesses=witnesses,conditions="finite exact catalogue; L subset E subset U; declared joint support, not guarantee of its physical validity")
def not_overlap(a,b):
    return not bool(a&b)

if __name__ == "__main__":
    Path(sys.argv[1]).write_text(json.dumps(main(),sort_keys=True,indent=2)+"\n")
