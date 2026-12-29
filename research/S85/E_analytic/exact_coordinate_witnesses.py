#!/usr/bin/env python3
"""Exact rational witnesses distinguishing physical law, response and observation."""
from fractions import Fraction as F
import json

def h(x):
    return x + x**3

def compact(x):
    return x/(1+x)

def record(a):
    if isinstance(a,F):
        return str(a)
    if isinstance(a,dict):
        return {k:record(v) for k,v in a.items()}
    if isinstance(a,(list,tuple)):
        return [record(x) for x in a]
    return a

# Physical linear law with fixed coefficient, smooth monotone nonlinear sensor.
a=F(1,2)
x=[F(2)*a**k for k in range(9)]
y=[h(v) for v in x]
ratios=[v/u for u,v in zip(y,y[1:])]
assert len(set(ratios))==len(ratios)
# Same observations can be interpreted as a nonlinear state recurrence
# F_y(y)=h(a*h^{-1}(y)), with linear identity sensor. We need not
# invert numerically: h is bijective on R, and the pairs establish the relation.
assert all(h(a*u)==v for u,v in zip(x,y[1:]))
# Nonlinearity witness: an affine mapping on three known y values would
# have equal secant slopes. Both slopes differ.
sec1=(y[1]-y[2])/(y[0]-y[1])
sec2=(y[2]-y[3])/(y[1]-y[2])
assert sec1!=sec2
# Conversely, transformed-state nonlinear law h(a*h^{-1}(z)) observed
# via h^{-1} gives exactly the linear sequence x.
assert all(x[k+1]==a*x[k] for k in range(8))
# Response in physical x coordinates is additive, not necessarily linear
# in sensor output. Centered second-difference for equal intervention q.
base=F(2); q=F(1,2)
phys_second=(base+2*q)-2*(base+q)+base
obs_second=h(base+2*q)-2*h(base+q)+h(base)
assert phys_second==0 and obs_second==F(15,4)
# An affine observation response can coexist with an intrinsically nonlinear
# evolution. Controlled forcing added to a nonlinear baseline and separately
# observed at same state (one step).
state=F(3,4); flow=lambda v:v**2
u=F(1,8)
response=[flow(state)+k*u for k in range(3)]
assert response[2]-2*response[1]+response[0]==0
assert flow(2*state)!=2*flow(state)
# Bounded observation does not imply bounded physical state.
xu=[F(2)**k for k in range(10)]
yu=[compact(v) for v in xu]
assert all(F(0)<v<1 for v in yu)
assert all(v==2*u/(1+u) for u,v in zip(yu,yu[1:]))
assert all(yu[k+1]>yu[k] for k in range(9))
# Physical x doubles forever, y approaches sensor ceiling. No finite time
# at y=1; its range boundary should not be declared a physical equilibrium.
assert xu[-1]==512 and yu[-1]==F(512,513)
# Finite-time local expansion in observation coordinates includes sensor derivatives.
hprime=lambda v: 1+3*v*v
joriginal=a**8
jobserved=joriginal*hprime(x[-1])/hprime(x[0])
jproduct=F(1)
for k in range(8):jproduct*=a*hprime(x[k+1])/hprime(x[k])
assert jproduct==jobserved and joriginal!=jobserved
# Same bounded state under two invertible sensors: jointly observed h1(x),h2(x)
# equals nonlinear transformed state z=h1(x), observing (z, h2(h1^-1(z))).
# Additional channels without independent knowledge need not break coordinate ambiguity.
h2=lambda v:v+v*v if v>=0 else v-v*v
measurements=[(h(v),h2(v)) for v in x]
assert len(set(measurements))==len(x)
# Conditional identifiability with declared raw x and actual added perturbation.
# If h known and x independent, physical superposition can be tested in x units.
assert all((a*(base+k*q)-a*base)==k*a*q for k in range(3))
result={
  'scope':'analytic counterexamples; no estimator run, no physical validation',
  'linear_state_nonlinear_sensor':{'a':a,'x':x,'observed_y':y,'observed_ratios':ratios,'two_secant_slopes':(sec1,sec2),'exact_observations_alias_nonlinear_state_identity_sensor':True},
  'nonlinear_state_hidden_by_nonlinear_sensor':{'observed_x':x,'all_ratios':a},
  'response_linear_dynamics_vs_sensor':{'baseline':base,'step':q,'physical_second_difference':phys_second,'observed_second_difference':obs_second},
  'nonlinear_dynamics_with_linear_input_response':{'state':state,'u':u,'observed':response,'second_difference':F(0)},
  'unbounded_state_bounded_measurement':{'x':xu,'y':yu,'y_dynamics':'2*y/(1+y)','boundary_not_reached':True},
  'finite_time_jacobian_sensor_factor':{'physical':joriginal,'observed':jobserved,'ratio':jobserved/joriginal},
  'two_unknown_channels_do_not_identify_coordinate':{'measurements':measurements,'scope':'coordinate reparameterization exact; calibrated independent geometry or physical perturbation needed'},
  'qualified_independent_coordinate_response':{'a':a,'known_q':q,'increments':[k*a*q for k in range(3)]},
}
print(json.dumps(record(result),sort_keys=True,indent=2))
