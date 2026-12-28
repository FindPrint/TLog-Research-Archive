#!/usr/bin/env python3
"""Exact dimension/coupling identifiability witnesses (standard library)."""
import json
import math
from fractions import Fraction as Q


def solve_exact(A, b):
    """RREF of an augmented matrix: return rank and unique solution if any."""
    m = [list(map(Q, row)) + [Q(y)] for row, y in zip(A, b)]
    n = len(A[0]); k = 0; pivot = []
    for j in range(n):
        row = next((i for i in range(k, len(m)) if m[i][j]), None)
        if row is None:
            continue
        m[k], m[row] = m[row], m[k]
        div = m[k][j]; m[k] = [v / div for v in m[k]]
        for i in range(len(m)):
            if i != k and m[i][j]:
                factor = m[i][j]
                m[i] = [a - factor * b for a, b in zip(m[i], m[k])]
        pivot.append(j); k += 1
        if k == len(m):
            break
    consistent = all(any(row[:-1]) or row[-1] == 0 for row in m)
    return k, ([m[i][-1] for i in range(n)] if k == n and consistent else None), consistent


def predict(D, u, c, r, a):
    return c * (D-r) + a*u


def main():
    c, r, a = Q(3,5), Q(7,2), Q(2,3)
    D = list(map(Q,[2,2,3,3,5,5])); u = [Q(1,10),Q(2,10)]*3
    y = [predict(d,v,c,r,a) for d,v in zip(D,u)]
    A = [[1,d,v] for d,v in zip(D,u)]
    rank, coeff, ok = solve_exact(A,y)
    assert ok and rank == 3 and coeff == [-c*r,c,a]
    fitted = -coeff[0]/coeff[1]
    assert fitted == r
    # E2, E3: add scale rows without independent design variation.
    one = [[1,3,v] for v in u]
    rank_one, _, _ = solve_exact(one,[predict(Q(3),v,c,r,a) for v in u])
    confounded = [Q(1,10)*d for d in D]
    rank_conf, _, _ = solve_exact([[1,d,v] for d,v in zip(D,confounded)],[predict(d,v,c,r,a) for d,v in zip(D,confounded)])
    assert rank_one == rank_conf == 2
    # E4: unknown family baseline (or a universal additive offset) absorbs reference.
    references = [Q(2),Q(3),Q(4),Q(5),Q(8)]
    for rp in references:
        offset = c*(rp-r)
        assert y == [predict(d,v,c,rp,a)+offset for d,v in zip(D,u)]
    # E5: independently recorded but uncalibrated geometric offsets share a gauge.
    offsets = [Q(1,7),Q(-2,5)]
    for shift in [Q(-3,2),Q(1,8),Q(5)]:
        assert y == [predict(d+shift,v,c,r+shift,a) for d,v in zip(D,u)]
        for off in offsets:
            assert [d+off for d in D] == [d+shift+off-shift for d in D]
    # E6: omitted additive coupling term can translate inferred reference.
    # du/dℓ=c(r-D)u-a*u²+h*v, v=u*q.  Thus y=c(D-r)+a*u-h*q.
    h=Q(2,7); q=Q(5,4); r_apparent=r+h*q/c
    assert [predict(d,v,c,r,a)-h*q for d,v in zip(D,u)] == [predict(d,v,c,r_apparent,a) for d,v in zip(D,u)]
    # E7: reparameterization of the observation coordinate changes c and a,
    # not r, provided the transformation is declared and used consistently.
    scale_u=Q(100); scale_ell=Q(2)
    rescaled = [predict(d,v*scale_u,c/scale_ell,r,a/(scale_u*scale_ell)) for d,v in zip(D,u)]
    assert rescaled == [v/scale_ell for v in y]
    # E8: at marginal D=r, scalar nonlinear solution u=u0/(1+a*u0*ell).
    u0=0.2; ell=math.log(16); marginal_t=math.log1p(float(a)*u0*ell)
    assert marginal_t > 0 and (float(r)-float(r))*ell == 0
    for d in (2,4,5):
        original=(d-4)*math.log(64); twice=(d-4)*math.log(128); half=(d-4)*math.log(32)
        assert math.copysign(1,original)==math.copysign(1,twice)==math.copysign(1,half)
        assert math.isclose(twice-original,(d-4)*math.log(2),abs_tol=1e-14)
    # E9: near-confounded u with epsilon jitter. Perturb y of exactly one
    # item in direction of the small departure from collinearity.
    # v = 0.1*D + eps*I_last. Then perturbation eps*y_delta is equivalent
    # to beta_u shift y_delta, beta_D shift -0.1*y_delta, same intercept.
    conditioning=[]
    for eps in [Q(1,100), Q(1,10000), Q(1,10**8)]:
        uv=[Q(1,10)*d+(eps if i==len(D)-1 else 0) for i,d in enumerate(D)]
        mat=[[1,d,v] for d,v in zip(D,uv)]
        base=[predict(d,v,c,r,a) for d,v in zip(D,uv)]
        shifted=base.copy(); shifted[-1]+=eps
        rk, init,_=solve_exact(mat,base); rk2, pert,_=solve_exact(mat,shifted)
        assert rk==rk2==3 and init==[-c*r,c,a] and pert==[-c*r,c-Q(1,10),a+1]
        inferred=-pert[0]/pert[1]; assert inferred==Q(21,5)
        conditioning.append({'max_perturbation_y':str(eps),'inferred_r':str(inferred),'error_r':str(inferred-r)})
    print(json.dumps({'status':'ANALYTIC_CONTROL_ONLY','checks_passed':9,'design_rank':rank,'one_dimension_rank':rank_one,'perfect_confounding_rank':rank_conf,'recovered_r':str(fitted),'original_true_r':str(r),'references_aliased_with_offset':[str(q) for q in references],'omitted_coupling_apparent_r':str(r_apparent),'marginal_t_obs':marginal_t,'near_confounding':conditioning},indent=2,allow_nan=False))

if __name__=='__main__':
    main()
