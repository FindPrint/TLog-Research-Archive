"""S96-E: exact order identifiability with equal numbers of pair observations."""
from itertools import permutations
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import json
from math import factorial

def evaluate(n, edges):
    cells=defaultdict(lambda: [0,0])
    for p in permutations(range(n)):
        pos={x:i for i,x in enumerate(p)}
        obs=tuple(int(pos[a]<pos[b]) for a,b in edges)
        label=int(pos[0]<pos[n-1])
        cells[obs][label]+=1
    total=factorial(n)
    assert sum(sum(v) for v in cells.values())==total
    assert sum(v[0] for v in cells.values())==total//2
    assert sum(v[1] for v in cells.values())==total//2
    identified=sum(sum(v) for v in cells.values() if 0 in v)
    bayes=sum(min(v) for v in cells.values())
    counts=[sum(v) for v in cells.values()]
    return {"observations":len(edges), "distinct_edges":len(set(edges)),
            "cells":len(cells), "permutations":total,
            "fully_determined_order_fraction":str(Fraction(sum(c==1 for c in counts),total)),
            "target_identified_fraction":str(Fraction(identified,total)),
            "uniform_prior_optimal_error":str(Fraction(bayes,total)),
            "max_compatible_orders":max(counts)}
def main():
    out={"premise":"Every permutation of n distinct observations is equally likely; pair measurements are exact, contemporaneously acquired and direction-qualified. Target asks whether observation 0 precedes observation n-1. No causal inference. Edges never directly measure target.", "dimensions_note":"n denotes number of distinct snapshots, NOT intrinsic dimension or physical size.", "results":{}}
    for n in range(4,9):
        k=n-1
        plans={"TRANSVERSAL_ONLY":[],
               "DUPLICATE":[(0,1)]*k,
               "CHAIN":[(i,i+1) for i in range(n-1)],
               "BRIDGE_WITH_REDUNDANCY":[(0,1),(1,n-1)]+[(0,1)]*(k-2)}
        for edges in plans.values():
            assert all(set(edge)!={0,n-1} for edge in edges)
        res={name:evaluate(n,edges) for name,edges in plans.items()}
        assert res["TRANSVERSAL_ONLY"]["uniform_prior_optimal_error"]=="1/2"
        # Every observed ordering admits its time-reversal when we observe only a set.
        assert res["TRANSVERSAL_ONLY"]["target_identified_fraction"]=="0"
        assert res["DUPLICATE"]["target_identified_fraction"]=="0"
        # Chain certifies target only if every edge agrees, i.e. two complete orders.
        assert res["CHAIN"]["target_identified_fraction"]==str(Fraction(2,factorial(n)))
        assert res["BRIDGE_WITH_REDUNDANCY"]["target_identified_fraction"]=="1/3"
        assert res["BRIDGE_WITH_REDUNDANCY"]["fully_determined_order_fraction"]=="0"
        # Comparisons are exact and uniform-prior optimum; without prior only
        # unambiguous target cells are certifiable.
        out["results"][str(n)]=res
    print(json.dumps(out,indent=2,sort_keys=True))
if __name__=="__main__": main()
