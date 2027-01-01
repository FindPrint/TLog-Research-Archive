"""Exact interval reference projection, independent of the TLog engine."""
from fractions import Fraction as F
from itertools import combinations
from collections import defaultdict
import json, random, pathlib, statistics
P=pathlib.Path(__file__).resolve().parent
REFS=tuple(map(F,(2,3,4,5,8)))
XMIN,XMAX=F(1,4),F(4)

def projection(rows,xmin=XMIN,xmax=XMAX):
    lo,hi=xmin,xmax
    for dl,dh,yl,yh in rows:
        for el,eh,fl,fh in rows:
            # dl - x*yh <= eh - x*fl
            a=fl-yh; b=eh-dl
            if a>0:hi=min(hi,b/a)
            elif a<0:lo=max(lo,b/a)
            elif b<0:return None
    if lo>hi:return None
    # Minimum of upper envelope and max of lower envelope occur at endpoints
    # or pairwise intersections of the corresponding affine lines.
    lows=[(dl,-yh) for dl,dh,yl,yh in rows]
    highs=[(dh,-yl) for dl,dh,yl,yh in rows]
    def candidates(lines):
        xs={lo,hi}
        for (i,a),(j,b) in combinations(lines,2):
            if a!=b and lo<=(j-i)/(a-b)<=hi:xs.add((j-i)/(a-b))
        return xs
    rmin=min(max(i+a*x for i,a in lows) for x in candidates(lows))
    rmax=max(min(i+a*x for i,a in highs) for x in candidates(highs))
    return rmin,rmax

def halfplanes(rows,xmin=XMIN,xmax=XMAX):
    # a*x + b*R <= c
    hs=[(F(-1),F(0),-xmin),(F(1),F(0),xmax)]
    for dl,dh,yl,yh in rows:
        hs+=[(-yh,F(-1),-dl),(yl,F(1),dh)]
    return hs

def oracle(rows,xmin=XMIN,xmax=XMAX):
    hs=halfplanes(rows,xmin,xmax); vs=[]
    for (a,b,c),(d,e,f) in combinations(hs,2):
        det=a*e-b*d
        if det:
            x=(c*e-b*f)/det; r=(a*f-c*d)/det
            if all(A*x+B*r<=C for A,B,C in hs):vs.append(r)
    return (min(vs),max(vs)) if vs else None

def fixed_oracle(rows,r):
    lo,hi=XMIN,XMAX
    for a,b,c in halfplanes(rows):
        c-=b*r
        if a>0:hi=min(hi,c/a)
        elif a<0:lo=max(lo,c/a)
        elif c<0:return False
    return lo<=hi

def fmt(v):return str(v) if isinstance(v,F) else v
def run():
    rng=random.Random(104031); audit=0; buckets=defaultdict(lambda:defaultdict(list))
    for i in range(2400):
        r=(F(2),F(3),F(4),F(5),F(8),F(7,2))[i%6]
        s=(F(1,2),F(1),F(2))[(i//6)%3]
        eps=(F(1,100),F(1,10),F(1,2))[(i//18)%3]
        two=bool((i//54)%2)
        ds=[r+F(rng.randrange(1,25),10)*(1 if not two or j%2 else -1) for j in range(8)]
        rows=[]
        for d in ds:
            y=s*(d-r)
            d0=d+eps*F(rng.randint(-10,10),10); y0=y+eps*F(rng.randint(-10,10),10)
            rows.append((d0-eps,d0+eps,y0-eps,y0+eps))
        for bias in (F(0),F(1)):
            rows_b=[(dl+bias,dh+bias,yl,yh) for dl,dh,yl,yh in rows]
            old=None
            for n in (4,8):
                rr=rows_b[:n]; p=projection(rr); o=oracle(rr); assert p==o; audit+=1
                assert p is not None and p[0]<=r+bias<=p[1];audit+=1
                if old is not None:assert old[0]<=p[0]<=p[1]<=old[1];audit+=1
                old=p
                ref=[ref for ref in REFS if p[0]<=ref<=p[1]]
                assert all((ref1 in ref)==fixed_oracle(rr,ref1) for ref1 in REFS); audit+=5
                if bias:
                    un=projection(rows[:n]);assert p==(un[0]+bias,un[1]+bias);audit+=1
                rows_scaled=[(dl,dh,yl*2,yh*2) for dl,dh,yl,yh in rr]
                assert p==projection(rows_scaled,XMIN/2,XMAX/2);audit+=1
                b=buckets[(str(eps),str(two),str(bias),n)]
                b['width'].append(float(p[1]-p[0]));b['true_excluded'].append(not p[0]<=r<=p[1]);b['n_compatible'].append(len(ref))
                b['unique_right'].append(len(ref)==1 and ref[0]==r);b['unique_wrong'].append(len(ref)==1 and ref[0]!=r);b['none'].append(len(ref)==0)
    out={'worlds':2400,'decisions':9600,'exact_assertions':audit,'rows':[]}
    for k,b in sorted(buckets.items()):
        out['rows'].append({'radius':k[0],'both_signs':k[1]=='True','hidden_shift':k[2],'n':k[3],
                            'worlds':len(b['width']),'width_median':statistics.median(b['width']),
                            **{key:sum(b[key]) for key in ('true_excluded','n_compatible','unique_right','unique_wrong','none')}})
    out['nominal_false_exclusion']=sum(b['true_excluded'] for b in out['rows'] if b['hidden_shift']=='0')
    out['hidden_shift_false_exclusion']=sum(b['true_excluded'] for b in out['rows'] if b['hidden_shift']=='1')
    assert out['nominal_false_exclusion']==0
    (P/'results.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k!='rows'}))
if __name__=='__main__':run()
