"""Exact interval feasibility for fixed transformed affine shape; no physical claim."""
from fractions import Fraction as F
from itertools import combinations
import random, json, argparse, math
from pathlib import Path

def ordered(rows):
    z=sorted(rows)
    if len(z)<2 or any(a[0]>=b[0] for a,b in zip(z,z[1:])) or any(l>h for x,l,h in z):
        raise ValueError('invalid support')
    return z

def analytic(rows,bounds):
    z=ordered(rows);blo,bhi=bounds
    for (x,l,h),(xx,ll,hh) in combinations(z,2):
        dx=xx-x
        blo=max(blo,(ll-h)/dx)
        bhi=min(bhi,(hh-l)/dx)
    if blo>bhi:return None
    b=(blo+bhi)/2
    alo=max(l-b*x for x,l,h in z)
    ahi=min(h-b*x for x,l,h in z)
    assert alo<=ahi
    return (alo+ahi)/2,b

def vertex(rows,bounds):
    # independent feasibility: all constraints as A*α+B*β≤C.
    z=ordered(rows)
    inequalities=[(F(0),F(1),bounds[1]),(F(0),F(-1),-bounds[0])]
    for x,l,h in z:inequalities.extend([(F(1),x,h),(F(-1),-x,-l)])
    # Reduce each rational halfplane to an integer tuple exactly. Test
    # vertex coordinates by cross multiplication (no Fraction allocation
    # within the inequality loop). Mathematically identical to R1 oracle.
    ints=[]
    for r in inequalities:
        den=math.lcm(*(v.denominator for v in r))
        ints.append(tuple(int(v*den) for v in r))
    for (A,B,C),(D,E,G) in combinations(ints,2):
        det=A*E-B*D
        if not det:continue
        an=C*E-B*G;bn=A*G-C*D
        if det<0:det=-det;an=-an;bn=-bn
        if all(i*an+j*bn<=k*det for i,j,k in ints):return F(an,det),F(bn,det)
    return None

def assert_witness(rows,bounds,w):
    if w is None:return
    a,b=w;assert bounds[0]<=b<=bounds[1]
    assert all(l<=a+b*x<=h for x,l,h in rows)

def shape(i,k):
    return [F(i),F(i*i),F(1,i+1)][k]

def format_rows(rows):
    return [[str(v) for v in row] for row in rows]

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);args=p.parse_args()
    rng=random.Random(10320261232)
    counts={k:0 for k in ('groups','shape_tests','vertex_checks','feasible','refused','true_shape_covered','triple_checks','unit_checks','monotonicity_checks','union_search_draws','union_alias_found')}
    bounds_all=[(F(-20),F(20)),(F(0),F(20)),(F(-20),F(0))]
    for n in (3,4,5,8,12):
        for g in range(384):
            truth=(g//3)%3
            slope=F(rng.randrange(-8,9),2);alpha=F(rng.randrange(-10,11))
            if g%3==0:
                centers=[alpha+slope*shape(i,truth) for i in range(1,n+1)]
            elif g%3==1:
                centers=[F(rng.randrange(-20,21),2) for i in range(1,n+1)]
            else:
                centers=[alpha+slope*shape(i,(i+g)%3) for i in range(1,n+1)]
            widths=[F(rng.randrange(0,9),4) for _ in centers]
            count_group=[]
            for k in range(3):
                rows=[(shape(i,k),v-w,v+w) for i,(v,w) in enumerate(zip(centers,widths),1)]
                for bnd in bounds_all:
                    actual=analytic(rows,bnd);oracle=vertex(rows,bnd)
                    assert (actual is not None)==(oracle is not None)
                    assert_witness(rows,bnd,actual);assert_witness(rows,bnd,oracle)
                    counts['vertex_checks']+=1
                    counts['shape_tests']+=1
                    counts['feasible' if actual else 'refused']+=1
                    if g%3==0 and k==truth and bnd[0]<=slope<=bnd[1]:
                        assert actual is not None
                        counts['true_shape_covered']+=1
                    tri=all(analytic(list(q),bnd) is not None for q in combinations(rows,3))
                    assert tri==(actual is not None)
                    counts['triple_checks']+=1
                    # exact positive axis/observable rescaling; slope rescales y/x.
                    rows2=[(3*x+7,5*l-11,5*h-11) for x,l,h in rows]
                    bnd2=(F(5,3)*bnd[0],F(5,3)*bnd[1])
                    assert (analytic(rows2,bnd2) is not None)==(actual is not None)
                    counts['unit_checks']+=1
                    prev=True
                    for m in range(2,n+1):
                        ok=analytic(rows[:m],bnd) is not None
                        assert prev or not ok
                        prev=ok
                        counts['monotonicity_checks']+=1
            counts['groups']+=1
    example=None
    # finite union; one common member is required. Search even though each shape linear.
    for g in range(20000):
        n=4;centers=[F(rng.randrange(-12,13),2) for _ in range(n)]
        widths=[F(rng.randrange(0,9),4) for _ in range(n)]
        bnd=bounds_all[0]
        r=[[ (shape(i,k),c-w,c+w) for i,(c,w) in enumerate(zip(centers,widths),1)] for k in range(3)]
        counts['union_search_draws']+=1
        if any(analytic(rows,bnd) is not None for rows in r):continue
        decisions=[ [k for k,rows in enumerate(r) if analytic([rows[i] for i in ids],bnd) is not None] for ids in combinations(range(n),3)]
        if all(decisions):
            counts['union_alias_found']+=1
            if example is None:
                example={'intervals':format_rows(r[0]),'full_compatible':[],'per_triple_members':decisions,'triple_order':[list(ids) for ids in combinations(range(n),3)],'rows_by_shape':[format_rows(rr) for rr in r]}
                for k,rr in enumerate(r):assert vertex(rr,bnd) is None
    Path(args.out).write_text(json.dumps({'counts':counts,'counterexample':example,'physical_certified':False,'scope':'fixed transformed affine families, rational synthetic interval controls'},indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
