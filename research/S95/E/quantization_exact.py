"""S95: exact rational audit; no fitted weight, no physical claim."""
from fractions import Fraction as F
from itertools import combinations, product
import json
from pathlib import Path

def quantize(y, q, offset=F(0)):
    # nearest with ties toward +infinity; retain interval endpoints conservatively
    return q*((y+offset)/q+F(1,2)).__floor__()-offset

def slope_bounds(u, y, q):
    """Identified slope set under a declared exact affine response, unknown intercept."""
    assert len(u)==len(y) and len(set(u))==len(u)
    pairs=[(i,j) for i,j in combinations(range(len(u)),2) if u[i]<u[j]]
    assert len(pairs)==len(u)*(len(u)-1)//2
    lo=max((y[j]-y[i]-q)/(u[j]-u[i]) for i,j in pairs)
    hi=min((y[j]-y[i]+q)/(u[j]-u[i]) for i,j in pairs)
    return lo,hi

def bounds_intercept(u,y,q,beta):
    return max(yi-q/2-beta*ui for ui,yi in zip(u,y)), min(yi+q/2-beta*ui for ui,yi in zip(u,y))

def main():
    u=list(map(F,[-2,-1,0,1,2])); q=F(1); h=F(2); r=F(1)
    y_a=[quantize(i,q) for i in u]; y_b=[quantize(F(4,5)*i,q) for i in u]
    assert y_a==y_b==u
    center=(y_a[-1]-y_a[0])/(2*h*r); bound=q/(2*h*r)
    assert center==1 and bound==F(1,4)
    assert center-F(4,5)==F(1,5)>F(15,100)
    assert slope_bounds(u,y_a,q)==(F(3,4),F(5,4))
    assertions=6; cases=0; max_error=F(0)
    for beta,alpha,qv in product((F(i,8) for i in range(-16,17)),(F(i,8) for i in range(-8,9)),[F(1,8),F(1,2),F(1),F(2)]):
        y=[quantize(alpha+beta*i,qv) for i in u]
        l,hb=slope_bounds(u,y,qv)
        assert l<=beta<=hb; assertions+=1
        assert bounds_intercept(u,y,qv,beta)[0]<=alpha<=bounds_intercept(u,y,qv,beta)[1]; assertions+=1
        for endpoint in (l,hb,(l+hb)/2):
            al,ah=bounds_intercept(u,y,qv,endpoint)
            assert al<=ah; assertions+=1
        for outside in (l-F(1,100),hb+F(1,100)):
            al,ah=bounds_intercept(u,y,qv,outside)
            assert al>ah; assertions+=1
        for hh in [F(1),F(2)]:
            for rr in [F(1,2),F(1),F(3)]:
                ii=u.index(-hh); jj=u.index(hh)
                observed=(y[jj]-y[ii])/(2*hh*rr)
                true=beta/rr
                err=abs(observed-true)
                assert err<=qv/(2*hh*rr); assertions+=1
                max_error=max(max_error,err)
        cases+=1
    same=[quantize(F(2),q),quantize(F(8,5),q)]
    shifted=[quantize(F(2),q,F(-1,4)),quantize(F(8,5),q,F(-1,4))]
    assert same[0]==same[1]; assert shifted[0]!=shifted[1]; assertions+=2
    result={"exact_alias":{"u":list(map(str,u)),"observed":list(map(str,y_a)),"true_slopes":["1","4/5"],"absolute_error":["0","1/5"],"central_error_bound":str(bound),"affine_identified_closed_outer_interval":list(map(str,slope_bounds(u,y_a,q)))},
      "same_cost_example":{"repeat_at_u2":list(map(str,same)),"known_threshold_shift_minus_q_over_4_at_u2":list(map(str,shifted)),"note":"A declared threshold shift adds a distinct observation operator, not a deterministic transformation of the same recorded value."},
      "cases":cases,"assertions":assertions,"max_absolute_error_any_grid":str(max_error),"scope":"Exact affine latent law only for slope set; central difference bound only quantization, no clipping, known q and exact independent positive reference; intervals are conservative closures at rounding ties."}
    Path(__file__).with_name("results.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
