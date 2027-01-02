"""Finite-set logical witness audit; no data fitting or core modification."""
from itertools import product
from collections import Counter
from pathlib import Path
import hashlib,json,argparse
HERE=Path(__file__).resolve().parent
STATUSES=("CATALOGUE_REFUTED","AMBIGUITY_PROVEN","CONDITIONAL_SINGLE_LABEL","COMPATIBILITY_UNVERIFIED","QUESTION_UNRESOLVED")
def projection(L,U,labels):
    a={labels[i] for i in L}; b={labels[i] for i in U}
    if not U: return STATUSES[0]
    if len(a)>=2: return STATUSES[1]
    if L and len(b)==1: return STATUSES[2]
    if not L: return STATUSES[3]
    return STATUSES[4]
def truth_table(L,U,labels):
    # Independent brute witness: enumerate every admissible E, with empty E
    # explicitly distinguished from a nonempty singleton.
    free=sorted(U-L); results=[]
    for sel in product((False,True),repeat=len(free)):
        exact=L|{i for i,s in zip(free,sel) if s}
        results.append(frozenset(labels[i] for i in exact))
    if results==[frozenset()]: return STATUSES[0],len(results)
    if all(len(r)>=2 for r in results): return STATUSES[1],len(results)
    if len(set(results))==1 and len(results[0])==1: return STATUSES[2],len(results)
    if frozenset() in results: return STATUSES[3],len(results)
    return STATUSES[4],len(results)
def main():
    counts=Counter(); exact_worlds=0; early=0; early_union=0; false_when_invalid=0; cases=0
    n=5
    for labels in product(range(3),repeat=n):
        for arrangement in product((0,1,2),repeat=n):
            U={i for i,s in enumerate(arrangement) if s>0}
            L={i for i,s in enumerate(arrangement) if s==2}
            got=projection(L,U,labels)
            want,k=truth_table(L,U,labels);cases+=1; exact_worlds+=k
            assert got==want,(labels,L,U,got,want)
            counts[got]+=1
            if got==STATUSES[2] and L!=U: early+=1
            if len({labels[i] for i in U})==1 and not L: early_union+=1
    # A known lower witness and exclusive upper label are sufficient only for
    # the declared question. Another independent question may remain unresolved.
    L={0}; U={0,1,2}; qa=(0,0,0); qb=(0,1,0)
    assert projection(L,U,qa)==STATUSES[2] and projection(L,U,qb)==STATUSES[4]
    # Hidden misspecified support: a plausible outside hypothesis makes a
    # mathematically correct certificate for the declared catalogue false outside it.
    cases_invalid=[]
    for L,U,q,E_true in [({0},{0},(0,1),{0,1}),({0},{0},(0,1),{1}),({0},{0,2},(0,1,0),set())]:
        got=projection(L,U,q);assert got==STATUSES[2]
        assert {q[i] for i in E_true}!={q[0]}
        assert not (L<=E_true<=U)
        cases_invalid.append({"lower":sorted(L),"upper":sorted(U),"labels":list(q),"outside_exact":sorted(E_true),"certificate_false_outside_contract":True})
    r={"protocol_sha256":hashlib.sha256((HERE/"PROTOCOL_S119_F_FR.md").read_bytes()).hexdigest(),"n":n,"label_count":3,"cases":cases,"admissible_exact_sets_enumerated":exact_worlds,"status_counts":dict(sorted(counts.items())),"conditional_singleton_before_completion":early,"upper_singleton_without_lower_witness":early_union,"two_question_witness":{"question_a":STATUSES[2],"question_b":STATUSES[4]},"invalid_contract_counterexamples":cases_invalid,"physical_certified":False,"monolith_changed":False}
    p=argparse.ArgumentParser();p.add_argument("out",type=Path);args=p.parse_args();args.out.write_text(json.dumps(r,sort_keys=True,indent=2)+"\n")
if __name__=="__main__":main()
