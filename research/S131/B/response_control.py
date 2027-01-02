"""Mechanism-specific independent impulse return control, not passive predictor."""
from pathlib import Path
import json, math, argparse
import numpy as np
from scipy.integrate import solve_ivp

def main():
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);a=p.parse_args()
 rows=[];checks=0
 # Same amplitude grid announced in protocol. Exact scalar cubic stable
 # relaxation, separately created controlled impulses.
 for lam in (.06,.15,.3,.6):
  for beta in (.08,.4,8.):
   for amp in (.01,.25,.75):
    tau=(1/(2*lam))*math.log1p(3/(1+beta*amp*amp/lam))
    times=np.linspace(0,2*tau,129)
    x=amp*np.exp(-lam*times)/np.sqrt(1+(beta*amp*amp/lam)*(-np.expm1(-2*lam*times)))
    y=solve_ivp(lambda t,u:-lam*u-beta*u**3,(0,2*tau),[amp],t_eval=times,rtol=1e-11,atol=1e-13).y[0]
    err=float(np.max(abs(x-y)));assert err<3e-10;checks+=1
    assert abs(x[64]-amp/2)<1e-14;checks+=1
    assert np.all(np.diff(x)<0) and np.all(x>0);checks+=2
    assert tau<math.log(2)/lam;checks+=1
    rows.append({'lambda':lam,'beta':beta,'amplitude':amp,'local_tau':1/lam,'linear_half_time':math.log(2)/lam,'finite_half_time':tau,'ode_max_absolute_error':err})
 # Known parameter change: local slowdown but nonlinear recovery can accelerate.
 def half(l,b,a):return math.log1p(3/(1+b*a*a/l))/(2*l)
 pair=[{'amplitude':a,'old_half':half(.6,.08,a),'new_half':half(.3,8.,a),'delta':half(.3,8.,a)-half(.6,.08,a)} for a in (.01,.25,.75)]
 assert pair[0]['delta']>0 and pair[-1]['delta']<0;checks+=2
 out={'scope':'independent simulated controlled impulse; no field fitting or passive score; no physical validation','assertions':checks,'rows':rows,'opposite_finite_response_example':pair}
 a.output.write_text(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':main()
