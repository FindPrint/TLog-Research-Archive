import numpy as np,json
from scipy.integrate import solve_ivp
from run import dump,P,DT
rng=np.random.default_rng(749702);rows=[]
for mu in [-.7,-.08,-.04,-.01,0.,.01,.27]:
 for w in [.8,1.6]:
  for j in range(3):
   z=rng.normal(size=2);a,b=z;rad=z@z;den=np.sqrt(1+rad*(np.expm1(2*mu*DT)/mu if mu!=0 else 2*DT));scale=np.exp(mu*DT)/den;co,si=np.cos(w*DT),np.sin(w*DT);exact=scale*np.array([co*a-si*b,si*a+co*b])
   def f(q,x):u,v=x;rr=x@x;return [(mu-rr)*u-w*v,w*u+(mu-rr)*v]
   numerical=solve_ivp(f,(0,DT),z,rtol=1e-11,atol=1e-13).y[:,-1]
   err=np.max(abs(numerical-exact));assert err<1e-9
   euler_radius=np.hypot(1+mu*DT,w*DT);r=np.exp(mu*DT);assert np.sign(np.log(r))==np.sign(mu)
   rows.append(dict(mu=mu,w=w,err=err,euler_radius=euler_radius,exact_radius=r))
dump(P/'R1_EXACT_AUDIT.json',rows)
