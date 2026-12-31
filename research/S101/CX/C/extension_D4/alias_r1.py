"""Prospective interpolation/extrapolation using only two already-seen development points."""
import math, json, sys
from pathlib import Path
import numpy as np
from analyze_extension import cell,Ls,interval
def slope_bounds(x,lo,hi):
    pairs=[((lo[j]-hi[i])/(x[j]-x[i]),(hi[j]-lo[i])/(x[j]-x[i])) for i in range(len(x)) for j in range(i+1,len(x))]
    a=max(q[0] for q in pairs);b=min(q[1] for q in pairs)
    return {'lower':a,'upper':b,'feasible':a<=b}
def main(r0,bx):
    rng=np.random.default_rng(101314)
    c={L:cell(r0 if L in (6,9) else bx,L,rng) for L in Ls}
    out={'targets':{},'primary_gate':False,'reason':'L9 DEV failed pair matching in R0; never recovered. New points are strictly no-refit diagnostics.'}
    ag0,y0,b0,q0,_=c[6];ag9,y9,b9,q9,_=c[9]
    if y0 is None or y9 is None:return out
    for j,(target,key) in enumerate([('direct_L2','response'),('fluct_L2','chi_fluct'),('ratio','response_ratio')]):
        fits={};triplets={}
        for L in (7,12):
            ag,y,b,q,_=c[L]
            if y is None or not np.isfinite([y0[j],y9[j],y[j]]).all() or min(y0[j],y9[j],y[j])<=0:continue
            preds={};errors={}
            for name,coordinate in [('power',math.log),('logpower',lambda a:math.log(math.log(a)))]:
                x0,x9,xt=map(coordinate,(6,9,L));r=(xt-x0)/(x9-x0)
                lp=math.log(y0[j])+(math.log(y9[j])-math.log(y0[j]))*r
                err=lp-math.log(y[j]);preds[name]={'pred':math.exp(lp),'observed':float(y[j]),'error_log':err,'MAE_log':abs(err)}
                good=(b0[:,j]>0)&(b9[:,j]>0)&(b[:,j]>0)&np.isfinite(b0[:,j])&np.isfinite(b9[:,j])&np.isfinite(b[:,j])
                e=np.full(200,np.nan);e[good]=abs(np.log(b0[good,j])+(np.log(b9[good,j])-np.log(b0[good,j]))*r-np.log(b[good,j]));errors[name]=e
            fits[L]=dict(predictions=preds,gain_power_minus_log=interval(errors['power']-errors['logpower']),status='NON_ESTIMABLE_MATCH_DESCRIPTIVE')
            ids=sorted((6,9,L));rows=[c[k][0] for k in ids]
            try:
                lo=[math.log(float(a[key+'_ci_lo'])/(k*k if j<2 else 1)) for a,k in zip(rows,ids)]
                hi=[math.log(float(a[key+'_ci_hi'])/(k*k if j<2 else 1)) for a,k in zip(rows,ids)]
                if any(not math.isfinite(t) for t in lo+hi):raise ValueError()
                triplets[L]=dict(sizes=ids,power=slope_bounds(list(map(math.log,ids)),lo,hi),logpower=slope_bounds([math.log(math.log(k)) for k in ids],lo,hi),status='NON_ESTIMABLE_MATCH_DESCRIPTIVE')
            except (ValueError,KeyError):triplets[L]=dict(sizes=ids,status='NON_ESTIMABLE_INTERVAL')
        out['targets'][target]=dict(fits=fits,triplets=triplets)
    return out
if __name__=='__main__':
    r=main(Path(sys.argv[1]),Path(sys.argv[2]));Path(sys.argv[3]).write_text(json.dumps(r,indent=2,sort_keys=True,allow_nan=False)+'\n')
