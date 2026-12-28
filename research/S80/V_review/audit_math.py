"""Independent structural test of the conditional scale identities; not an efficacy gate."""
from pathlib import Path
import argparse,json,importlib.util,sys,math
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--monolith',required=True);a=p.parse_args()
s=importlib.util.spec_from_file_location('s80_v_math_parent',a.monolith);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
rng=np.random.default_rng(80319876);maximum=0.;tests=0
for _ in range(300):
 t=np.sort(rng.uniform(-2.,3.,size=10));L=np.exp(t);d,r=map(float,rng.uniform(-3,8,2))
 q=np.exp(rng.uniform(-1,1)+d*t);z=np.exp(rng.uniform(-1,1)+r*t)
 s=m.scale_tension(L,q,z)
 expect=(d-r)*(t[-1]-t[0]);maximum=max(maximum,abs(s['cumulative']-expect));assert abs(s['cumulative']-expect)<5e-13
 np.testing.assert_allclose(s['local'],d-r,atol=1e-10,rtol=0)
 assert abs(m.tension_formula(d,L[-1]/L[0],r)-expect)<5e-13
 k=5
 assert abs(m.scale_tension(L[:k+1],q[:k+1],z[:k+1])['cumulative']+m.scale_tension(L[k:],q[k:],z[k:])['cumulative']-expect)<5e-13
 assert abs(m.scale_tension(10*L,20*q,.31*z)['cumulative']-expect)<5e-13
 # At fixed d and r, changing n>1 cannot change sign, including multiplying n by two.
 assert np.sign(m.tension_formula(d,2.1,r))==np.sign(m.tension_formula(d,4.2,r))
 tests+=6
 t=np.arange(5)*.7;q=np.exp(4*t+np.r_[0,np.cumsum(np.array([1,-2,3,-2])*.7)]);z=np.exp(4*t)
 s=m.scale_tension(np.exp(t),q,z)
 np.testing.assert_allclose(s['local'],[1,-2,3,-2],atol=1e-12)
 assert abs(s['cumulative'])<1e-12
 tests+=2
s=m.scale_tension([1,4],[1,64],[1,256]);assert abs(s['cumulative']+math.log(4))<1e-12 and 64>1
assert m.tension_formula(4,100) ==0.
for bad in [([1,1],[1,2],[1,2]),([0,1],[1,1],[1,1]),([1,2],[1,0],[1,1]),([1,2],[1,1],[1,np.inf])]:
 try:m.scale_tension(*bad)
 except ValueError:pass
 else:raise AssertionError(bad)
print(json.dumps({'checks':tests+6,'max_powerlaw_absolute_error':maximum,'note':'Conditional identity, non-adoption. Derivative refers to same typed positive observable and physical scale; not generic fractal estimator or sample count.'},indent=2))
