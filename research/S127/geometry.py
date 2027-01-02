"""Exact finite rational geometry: conditional catalogue coverage, no physical inference."""
from fractions import Fraction as F
from itertools import product
from collections import Counter
import random,json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
SEED=12706103
N=1024
CLASSES=('C_A','C_B','C_C')

def contains(box,p):
    return all(l<=v<=u for (l,u),v in zip(box,p))

def critical(cat,box):
    axes=[]
    for j,(l,u) in enumerate(box):
        cuts=sorted({l,u}|{v for _,r in cat for v in r[j] if l<=v<=u})
        axes.append(sorted(set(cuts)|{(a+b)/2 for a,b in zip(cuts,cuts[1:])}))
    return tuple(product(*axes))

def calc(cat,points):
    hits=[tuple(i for i,(_,b) in enumerate(cat) if contains(b,p)) for p in points]
    possible=set().union(*map(set,hits)); robust=set.intersection(*map(set,hits))
    family_hits=[{cat[i][0] for i in h} for h in hits]
    fp=set.union(*family_hits); fr=set.intersection(*family_hits)
    return dict(possible=sorted(possible),robust=sorted(robust),family_possible=sorted(fp),family_covering=sorted(fr),global_cover=all(hits),outside_possible=any(not h for h in hits),outside_only=all(not h for h in hits),unique_class=(next(iter(fp)) if len(fp)==1 and fp==fr else None))

def independent(cat,points):
    # Reindex the coverage sets by hypothesis instead of by observation.
    counts={i:{k for k,(x,y) in enumerate(points) if b[0][0]<=x<=b[0][1] and b[1][0]<=y<=b[1][1]} for i,(_,b) in enumerate(cat)}
    full=set(range(len(points))); families={c:set() for c in CLASSES}
    for i,(c,b) in enumerate(cat):families[c].update(counts[i])
    covered=set().union(*counts.values()); fpossible=sorted(c for c,s in families.items() if s); fcover=sorted(c for c,s in families.items() if s==full)
    return dict(possible=sorted(i for i,s in counts.items() if s),robust=sorted(i for i,s in counts.items() if s==full),family_possible=fpossible,family_covering=fcover,global_cover=covered==full,outside_possible=covered!=full,outside_only=not covered,unique_class=fpossible[0] if len(fpossible)==1 and fcover==fpossible else None)

def run():
    rng=random.Random(SEED); checks=0; stats=Counter(); rows=[]
    fullbox=((F(0),F(6)),(F(0),F(6)))
    dense=tuple(product([F(i,2) for i in range(13)],repeat=2))
    diag=tuple((F(i),F(i)) for i in range(7)); anti=tuple((F(i),F(6-i)) for i in range(7))
    def audit(cat,support,pts,refpts):
        nonlocal checks
        a=calc(cat,pts);b=independent(cat,refpts)
        assert a==b;checks+=len(a)
        assert set(a['robust'])<=set(a['possible']);checks+=1
        assert {cat[i][0] for i in a['robust']}<=set(a['family_covering']);checks+=1
        assert set(a['family_covering'])<=set(a['family_possible']);checks+=1
        assert a['global_cover']==(not a['outside_possible']);checks+=1
        if a['unique_class'] is not None:
            assert a['global_cover'] and len(a['family_possible'])==1;checks+=1
        stats[support+':cases']+=1
        stats[support+':global_cover']+=a['global_cover']
        stats[support+':outside_possible']+=a['outside_possible']
        stats[support+':only_outside']+=a['outside_only']
        stats[support+':unique_family']+=a['unique_class'] is not None
        stats[support+':union_family_extra']+=bool(set(a['family_covering'])-{cat[i][0] for i in a['robust']})
        stats[support+':singleton_non_robust']+=len(a['possible'])==1 and not a['robust']
        stats[support+':unique_possible_family_not_covering']+=len(a['family_possible'])==1 and not a['family_covering']
        return a
    for n in range(N):
        cat=[]
        for i in range(6):
            r=[]
            for j in range(2):
                a,b=sorted(rng.sample(range(7),2));r.append((F(a),F(b)))
            cat.append((CLASSES[i//2],tuple(r)))
        q=audit(cat,'rect',critical(cat,fullbox),dense);d=audit(cat,'diag',diag,diag);r=audit(cat,'anti',anti,anti)
        for a in [d,r]:
            assert set(q['robust'])<=set(a['robust']);checks+=1
            assert set(a['possible'])<=set(q['possible']);checks+=1
            assert set(q['family_covering'])<=set(a['family_covering']);checks+=1
            assert not q['global_cover'] or a['global_cover'];checks+=1
        stats['same_marginal_different_diag']+=d!=r
        stats['same_marginal_different_possible_family']+=d['family_possible']!=r['family_possible']
        stats['same_marginal_different_global_cover']+=d['global_cover']!=r['global_cover']
        rows.append({'id':n,'catalogue':[[c,[[int(x),int(y)] for x,y in box]] for c,box in cat],'rect':q,'diag':d,'anti':r})
    def rect(x0,x1,y0,y1):return ((F(x0),F(x1)),(F(y0),F(y1)))
    witnesses={}
    cat=[('C_A',rect(0,3,0,6)),('C_A',rect(3,6,0,6))]
    a=calc(cat,critical(cat,fullbox));assert a['unique_class']=='C_A' and a['robust']==[];checks+=2;witnesses['same_class_union']=a
    cat=[('C_A',rect(0,3,0,6)),('C_B',rect(3,6,0,6))]
    a=calc(cat,critical(cat,fullbox));assert a['global_cover'] and a['family_covering']==[] and a['unique_class'] is None;checks+=3;witnesses['cross_class_union']=a
    cat=[('C_A',rect(0,6,0,2)),('C_A',rect(0,6,4,6)),('C_A',rect(0,2,2,4)),('C_A',rect(4,6,2,4))]
    a=calc(cat,critical(cat,fullbox));assert len(a['family_possible'])==1 and a['outside_possible'] and not a['global_cover'];checks+=3;witnesses['interior_hole']=a
    cat=[('C_A',rect(0,6,0,6)),('C_B',rect(0,6,0,6))];a=calc(cat,critical(cat,fullbox));assert len(a['robust'])==2 and a['unique_class'] is None;checks+=2;witnesses['alias']=a
    cat=[('C_A',rect(0,3,0,6))];a=calc(cat,critical(cat,fullbox));assert len(a['possible'])==1 and a['outside_possible'] and not a['robust'];checks+=3;witnesses['possible_singleton']=a
    a=calc(cat,[(F(3),F(6))]);assert a['unique_class']=='C_A';checks+=1;witnesses['boundary']=a
    cat=[('C_A',rect(0,3,0,3)),('C_A',rect(3,6,3,6)),('C_B',rect(0,3,3,6)),('C_B',rect(3,6,0,3))];x=calc(cat,diag);y=calc(cat,anti);assert x['family_covering']==['C_A'] and y['family_covering']==['C_B'];checks+=2;witnesses['same_marginals_joint_support']={'diag':x,'anti':y}
    return {'seed':SEED,'catalogues':N,'assertions':checks,'stats':dict(stats),'witnesses':witnesses,'rows':rows,'scope':'conditional declared catalogue geometry; hypotheses are not physical mechanisms'}

if __name__=='__main__':
    import sys
    result=run();path=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'geometry.json';path.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('rows','witnesses')},sort_keys=True))
