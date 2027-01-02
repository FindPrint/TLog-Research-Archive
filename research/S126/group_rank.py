"""Exact finite exchangeability/rank and pseudo-replication examples."""
from fractions import Fraction as F
from itertools import product
import math,json
def q(scores,alpha):
    k=math.ceil(F(len(scores)+1)*(1-alpha))
    return None if k>len(scores) else sorted(scores)[k-1]
def covers(s,t):return t is None or s<=t
def main():
    cells=[];chk=0
    for n,a,mul in product((10,20,40),(F(1,10),F(1,20)),(1,5,20,100)):
        group=rows=0
        for held in range(n):
            cal=[i for i in range(n) if i!=held]
            row=[i for i in cal for _ in range(mul if i<3*n//4 else 1)]
            g=q(cal,a);r=q(row,a)
            group+=covers(held,g);rows+=covers(held,r)
            assert len(cal)==n-1 and held not in row;chk+=2
        nominal=math.ceil(n*(1-a))
        assert group==nominal;chk+=1
        if mul==1:assert rows==group;chk+=1
        cells.append(dict(groups=n,alpha=str(a),low_group_multiplicity=mul,group_covered=group,row_covered=rows,nominal_minimum=str(1-a)))
    multi=[]
    for n,a in product((10,20,40),(F(1,10),F(1,20))):
        # On each axis top scores assigned to different physical groups.
        s=[(i,(i+n//3)%n,(i+2*n//3)%n) for i in range(n)]
        agg=[max(x) for x in s];marg=[0]*3;all_local=all_max=0
        for held in range(n):
            ids=[i for i in range(n) if i!=held]
            ok=[covers(s[held][j],q([s[i][j] for i in ids],a)) for j in range(3)]
            for j,flag in enumerate(ok):marg[j]+=flag
            all_local+=all(ok)
            all_max+=covers(agg[held],q([agg[i] for i in ids],a))
            chk+=4
        nominal=math.ceil(n*(1-a))
        assert marg==[nominal]*3;assert all_max>=nominal;chk+=4
        assert all_local<=min(marg);chk+=1
        multi.append(dict(groups=n,alpha=str(a),marginal_covered=marg,intersection_pointwise=all_local,simultaneous_group_max=all_max))
    # Identical signatures under two labels: exact set always both;
    # any deterministic singleton decision wrong for one of the two worlds.
    x=(F(2,7),F(-3,5),None); catalog={'A':x,'B':x}
    witnesses={}
    for true in catalog:
        compat=sorted(k for k,v in catalog.items() if v==x)
        assert true in compat and len(compat)==2;chk+=2
        witnesses[true]={'exact_set':compat,'singleton_A_correct':true=='A'}
    assert sum(v['singleton_A_correct'] for v in witnesses.values())==1;chk+=1
    return dict(scope="exact synthetic rank per exchangeable group; not physical guarantee",checks=chk,group_rows=cells,multiscale=multi,alias=witnesses,catalogue_incomplete_can_exclude_truth=True)
if __name__=='__main__':print(json.dumps(main(),indent=2,sort_keys=True))
