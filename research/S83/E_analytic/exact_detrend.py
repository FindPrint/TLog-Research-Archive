#!/usr/bin/env python3
"""Rational analytical witnesses for controlled raw/trend/residual analysis."""
from fractions import Fraction as Q
import json


def fit_affine(t, x):
    t=list(map(Q,t));x=list(map(Q,x));n=len(t)
    if n<2 or len(t)!=len(x):raise ValueError('not identifiable')
    mt=sum(t)/n;mx=sum(x)/n
    vt=sum((v-mt)**2 for v in t)
    if not vt:raise ValueError('constant axis')
    m=sum((a-mt)*(b-mx) for a,b in zip(t,x))/vt
    return mx-m*mt,m


def decompose(t,x):
    a,m=fit_affine(t,x);trend=[a+m*z for z in t]
    return trend,[v-y for v,y in zip(x,trend)],m


def causal_trend(t,x,w=4):
    out=[]
    for i,s in enumerate(t):
        lo=max(0,i-w)
        if i-lo<2:out.append(None);continue
        a,m=fit_affine(t[lo:i],x[lo:i]);out.append(a+m*s)
    return out


def main():
    t=list(map(Q,range(8)));r=[Q(v) for v in [0,1,-1,0,1,-1,0,0]]
    x=[Q(5)+3*a+z for a,z in zip(t,r)]
    tr,rr,m=decompose(t,x)
    assert x==[a+b for a,b in zip(tr,rr)] and sum(rr)==0 and sum(a*b for a,b in zip(t,rr))==0
    # E1: a ramp can be the target or an instrument artifact; observed data identical.
    y=[Q(1)+Q(2)*a for a in t]
    assert decompose(t,y)[1]==[0]*len(y)
    # E2: two independent externally known decompositions of identical observations.
    physical_case=[(a,Q(0)) for a in y];instrument_case=[(Q(0),a) for a in y]
    assert [a+b for a,b in physical_case]==[a+b for a,b in instrument_case]==y
    # E3: suffix modifies retrospective fit, but not past-only fit.
    ts=t+[Q(8),Q(9)];xs=x+[Q(102),Q(200)];tr_s,_,_=decompose(ts,xs)
    diff=max(abs(a-b) for a,b in zip(tr,tr_s[:len(t)]));assert diff>0
    c=causal_trend(t,x);cs=causal_trend(ts,xs);assert c==cs[:len(t)]
    # E4: identical values sampled on different coordinates are not the same slope.
    regular=[0,1,2,3];gapped=[0,1,4,5];v=[0,1,2,3]
    m_regular=fit_affine(regular,v)[1];m_gapped=fit_affine(gapped,v)[1];assert m_regular!=m_gapped
    # E5: projection residual matrix for iid unit-variance noise; trace M = n-2.
    n=len(t);columns=[]
    for j in range(n):
        e=[Q(i==j) for i in range(n)];columns.append(decompose(t,e)[1])
    M=[[columns[j][i] for j in range(n)] for i in range(n)]
    assert all(M[i][j]==M[j][i] for i in range(n) for j in range(n))
    assert all(sum(M[i][k]*M[k][j] for k in range(n))==M[i][j] for i in range(n) for j in range(n))
    trace=sum(M[i][i] for i in range(n));assert trace==n-2
    # E6: causal rolling fit adapts a real step; residual returns to zero despite enduring level.
    tp=list(map(Q,range(16)));step=[Q(0) if i<8 else Q(10) for i in range(16)]
    ctr=causal_trend(tp,step,w=4);res=[None if a is None else b-a for a,b in zip(ctr,step)]
    assert res[8]==10 and res[-1]==0 and step[-1]==10
    # E7 residual equivalence of x and affine-reversed slope, with exactly opposite slopes.
    sym=[v-2*m*z for v,z in zip(x,t)];_,rs,ms=decompose(t,sym)
    assert rr==rs and ms==-m
    # E8 scale units: x positive affine; axis 1000*t for milliseconds; slope units transform.
    transformed=[Q(7)+Q(5)*v for v in x];axis=[Q(1000)*v for v in t]
    _,rt,mt=decompose(axis,transformed)
    assert rt==[5*v for v in rr] and mt==Q(5,1000)*m
    result={'status':'ANALYTIC_CONTROL_ONLY','passed':8,'raw_reconstruction':True,'max_past_trend_shift_if_retro_suffix':str(diff),'causal_prefix_equal':True,'regular_slope':str(m_regular),'same_values_gapped_axis_slope':str(m_gapped),'noise_expected_energy_before':n,'noise_expected_energy_after_affine_fit':str(trace),'step_at_8':str(res[8]),'late_residual':str(res[-1]),'late_raw_level':str(step[-1]),'opposite_slopes':[str(m),str(ms)],'unit_slope':str(mt)}
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
