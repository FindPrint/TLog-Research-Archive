"""Audit du seuil minimax sur deux familles, en coordonnées log."""
from decimal import Decimal as D, localcontext
from itertools import product
from pathlib import Path
from collections import Counter
import argparse, json

TOL=D('1e-50')
def f(a,c,t,kind):
    if kind=='P':
        return (1-t)*a+t*c
    if kind!='H':
        raise ValueError(kind)
    m=min(a,c)
    return m-((1-t)*(m-a).exp()+t*(m-c).exp()).ln()

def overlap(a,c,b,t,es,other):
    e0,e1,e2=es
    lo0,hi0=a-2*e0,a+2*e0
    lo2,hi2=c-2*e2,c+2*e2
    low=f(lo0,lo2,t,other)
    high=f(hi0,hi2,t,other)
    return low<=b+2*e1+TOL and high>=b-2*e1-TOL,(lo0,hi0,lo2,hi2,low,high)

def build(a,c,b,t,es,other,rect):
    l0,h0,l2,h2,lo,hi=rect
    target=max(lo,b-2*es[1])
    target=min(target,hi)
    # Monotone segment connecting corners; bisection constructs competitor.
    # Endpoints are returned explicitly if target is on an extreme.
    if abs(target-lo)<=TOL:
        aa,cc=l0,l2
    elif abs(target-hi)<=TOL:
        aa,cc=h0,h2
    else:
        # Independent constructive oracle: interpolate image corners in the
        # coordinate that makes each model affine. For P this is log(u);
        # for H this is reciprocal u. No bisecting expensive exponentials.
        if other=='P':
            q=(target-lo)/(hi-lo)
            aa=l0+(h0-l0)*q
            cc=l2+(h2-l2)*q
        else:
            el,eh=(-lo).exp(),(-hi).exp()
            q=(( -target).exp()-el)/(eh-el)
            aa=-((1-q)*(-l0).exp()+q*(-h0).exp()).ln()
            cc=-((1-q)*(-l2).exp()+q*(-h2).exp()).ln()
    bb=f(aa,cc,t,other)
    true=(a,b,c);alt=(aa,bb,cc)
    measured=tuple((x+y)/2 for x,y in zip(true,alt))
    # Both models can generate identical measurement under declared radii.
    assert all(abs(x-z)<=e+TOL and abs(y-z)<=e+TOL for x,y,z,e in zip(true,alt,measured,es))
    return alt,measured

def main(output):
    with localcontext() as ctx:
        ctx.prec=70
        counts=Counter();examples={}
        ds=list(map(D,['-5','-1','-0.1','0','0.1','1','5']))
        ts=list(map(D,['.1','.3','.5','.7','.9']))
        eslist=list(map(D,['0','.0001','.01','.1','.5']))
        for a,d,t in product(map(D,['-40','0','40']),ds,ts):
            c=a-d
            p,h=(f(a,c,t,k) for k in 'PH')
            j=p-h
            assert j>=-TOL
            assert abs(f(c,a,1-t,'P')-p)<TOL
            assert abs(f(c,a,1-t,'H')-h)<TOL
            assert abs(f(a+3,c+3,t,'H')-h-3)<TOL
            counts['orientation_translation_checks']+=4
            for es in product(eslist,repeat=3):
                outcomes=[]
                for k,b in [('P',p),('H',h)]:
                    other='H' if k=='P' else 'P'
                    ok,rect=overlap(a,c,b,t,es,other)
                    counts['cells']+=1
                    counts['ambiguous' if ok else 'guaranteed_exclusive']+=1
                    outcomes.append(ok)
                    if ok:
                        alt,obs=build(a,c,b,t,es,other,rect)
                        counts['explicit_alias_certificates']+=1
                        if 'alias' not in examples and d!=0 and j>0:
                            examples['alias']={'t':str(t),'true':list(map(str,[a,b,c])),'alternative':list(map(str,alt)),'observation':list(map(str,obs)),'radii':list(map(str,es)),'true_family':k}
                    else:
                        assert rect[-1]<b-2*es[1]-TOL or rect[-2]>b+2*es[1]+TOL
                        counts['exclusive_certificates']+=1
                        if j<=4*max(es)+TOL:
                            counts['exclusive_missed_by_uniform_max_bound']+=1
                    if es[0]==es[1]==es[2]:
                        assert ok==(j<=4*es[0]+TOL)
                        counts['uniform_exact_checks']+=1
                if outcomes[0]!=outcomes[1]:counts['anisotropic_asymmetry_pairs']+=1
            if d!=0:
                for factor in map(D,['.9','1','1.1']):
                    eps=j/4*factor
                    for k,b in [('P',p),('H',h)]:
                        ok,rect=overlap(a,c,b,t,(eps,)*3,'H' if k=='P' else 'P')
                        assert ok==(factor>=1)
                        if ok:build(a,c,b,t,(eps,)*3,'H' if k=='P' else 'P',rect)
                        counts['boundary_checks']+=1
        out={'counts':dict(counts),'examples':examples,'physical_certified':False,'scope':'two families, arbitrary end parameters, simultaneous deterministic log bounds'}
        Path(output).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);main(p.parse_args().output)
