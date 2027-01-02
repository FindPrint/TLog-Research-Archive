"""S131-F: exact finite-band rate-spectrum alias counterexample."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import json
ROOT = Path(__file__).resolve().parent
def power2(n):
    return F(2)**n
def signature(a,D,beta):
    rates=[power2(6*j) for j in range(-2,3)]
    k=[power2(6*j//a) for j in range(-2,3)]
    assert all(x**a==y for x,y in zip(k,rates))
    weights=[x**(D+beta) for x in k]
    return tuple(sum(w/(l+r)**(q+1) for w,r in zip(weights,rates))
                 for q in range(5) for l in [F(1,16),F(1,4),F(1),F(4),F(16)])
def sign(x):return int(x>0)-int(x<0)
def run():
    models=[(a,d,a*nu-d,nu) for nu in (1,2,3) for a in (1,2,3,6) for d in range(1,11)]
    maps={m:signature(*m[:3]) for m in models}
    assertions=0
    for x,y in combinations(models,2):
        assert (maps[x]==maps[y])==(x[3]==y[3]);assertions+=1
    names=['a','D','beta']
    keys=[()]+[(j,) for j in range(3)]+list(combinations(range(3),2))+[(0,1,2)]
    results={}
    for key in keys:
        counts=[]
        for x in models:
            matching=[y for y in models if maps[x]==maps[y] and all(x[i]==y[i] for i in key)]
            assert x in matching;assertions+=1
            if len(key)>=2:
                assert matching==[x];assertions+=1
            counts.append(len(matching))
        results[' & '.join(names[i] for i in key) or 'response_only']={'min':min(counts),'max':max(counts),'unique':counts.count(1),'total':len(counts)}
    signed=[]
    for a,D,beta,nu in models:
        for q in range(5):
            R=(q+1)*a-beta
            assert D-R==a*(nu-q-1);assertions+=1
            signed.append((sign(D-R),sign(D-4)))
    return {'models':len(models),'distinct_response_signatures':len(set(maps.values())),
            'exact_assertions':assertions,'conditional_identification':results,
            'sign_comparison':{'comparisons':len(signed),'identical':sum(x==y for x,y in signed),
            'opposite':sum(x*y==-1 for x,y in signed),'zero_mismatch':sum((x==0)!=(y==0) for x,y in signed)},
            'examples':{'nu_2_same_response':[dict(a=a,D=d,beta=b,R_q1=2*a-b) for a,d,b,nu in models if nu==2 and (a,d) in [(1,1),(2,4),(3,6),(6,10)]]},
            'qualification':'EXACT_CONSTRUCTIVE_COUNTEREXAMPLE_NOT_PHYSICAL_VALIDATION'}
if __name__=='__main__':
    print(json.dumps(run(),indent=2,sort_keys=True))
