"""Exact rational witnesses. No data fitting, no random draws."""
from fractions import Fraction as F
from itertools import product,combinations
import json
from pathlib import Path

def run():
    out={}
    checks=0
    alias=0
    for D,h,p,s in product(range(1,11),[32,64,128],[4,8,12,20],[F(1,2),F(2)]):
        n=h
        x0=tuple((F(i+2,3),)*D for i in range(n))
        gain=tuple(F(1) if i<p else s for i in range(n))
        # physical change versus sensor gain, exactly same measured signal
        x1=tuple(tuple(a*g for a in x) for x,g in zip(x0,gain))
        y_phys=x1
        y_inst=tuple(tuple(a*g for a in x) for x,g in zip(x0,gain))
        assert x0!=x1 and all(g>0 for g in gain);checks+=2
        for end in range(1,n+1):
            assert y_phys[:end]==y_inst[:end];checks+=1
        alias+=1
    out['aliases']={'world_pairs':alias,'observable_equal':alias,'classification_bayes_error':'1/2'}
    def bayes(rows):
        distributions={}
        for label,observed,p in rows:
            ds=distributions.setdefault(observed,[F(0),F(0)])
            ds[label]+=p
        assert sum(sum(ds) for ds in distributions.values())==1
        return sum(min(ds) for ds in distributions.values())
    amb=[(y,(1,1),F(1,2)) for y in [0,1]]
    enriched=[(y,(1,b),F(1,2)*(F(9,10) if b==y else F(1,10))) for y,b in product([0,1],repeat=2)]
    err1,err2=bayes(amb),bayes(enriched)
    assert (err1,err2)==(F(1,2),F(1,10));checks+=2
    out['equal_cost']={'duplicate':str(err1),'independent_gain_probe':str(err2)}
    rows=[(a,b,z,F(1,2)*(F(9,10) if a==z else F(1,10))*(F(9,10) if b==z else F(1,10))) for a,b,z in product([0,1],repeat=3)]
    def cov(rows):
        mass=sum(p for a,b,z,p in rows)
        ea=sum(a*p for a,b,z,p in rows)/mass
        eb=sum(b*p for a,b,z,p in rows)/mass
        return sum(a*b*p for a,b,z,p in rows)/mass-ea*eb
    marginal=cov(rows);cond=[cov([r for r in rows if r[2]==z]) for z in (0,1)]
    assert marginal==F(4,25) and cond==[0,0];checks+=3
    collider=[(a,b,int(a==b),F(1,4)) for a,b in product([0,1],repeat=2)]
    cm=cov(collider);cc=[cov([r for r in collider if r[2]==z]) for z in (0,1)]
    assert cm==0 and cc==[F(-1,4),F(1,4)];checks+=3
    out['context']={'shared_marginal':str(marginal),'shared_conditional':list(map(str,cond)),'collider_marginal':str(cm),'collider_conditional':list(map(str,cc))}
    count=0
    for D,n in product(range(1,11),[32,64,128]):
        traj=tuple(tuple(F((i+1)*(j+1),n) for j in range(D)) for i in range(n))
        rev=traj[::-1]
        assert sorted(traj)==sorted(rev);checks+=1
        assert all(traj[-1][j]-traj[0][j]==-(rev[-1][j]-rev[0][j])!=0 for j in range(D));checks+=1
        count+=1
    out['time_orientation']={'equal_unordered_pairs':count,'opposite_endpoint_orientation':count}
    oracle=0
    for n in range(1,21):
        for c in range(n+1):
            correct=(1,)*c+(0,)*(n-c)
            for k in range(1,n+1):
                err=F(max(0,k-c),k)
                assert F(k-sum(correct[:k]),k)==err;checks+=1
                if n<=8:
                    mn=min(F(k-sum(correct[i] for i in ids),k) for ids in combinations(range(n),k))
                    assert mn==err;checks+=1
                oracle+=1
    out['oracle_abstention_cases']=oracle
    out['assertions']=checks
    return out
if __name__=='__main__':
    print(json.dumps(run(),indent=2,sort_keys=True))
