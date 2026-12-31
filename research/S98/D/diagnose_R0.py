"""Reproduce the unchanged R0 raw-u failure grid without stopping at first assertion."""
import math,json
from scipy.integrate import solve_ivp
from s98_d_exact import constant_flow
failures=[]
for R in (2,4,8):
    for D in list(range(1,11))+[R-1e-10,R+1e-10]:
        for t in (.01,.1,1,2,6):
            r=solve_ivp(lambda l,y:[(R-D)*y[0]-.5*y[0]**2,y[0]],[0,t],[.2,0],method='DOP853',rtol=2e-12,atol=2e-13)
            u,I=r.y[:,-1]
            err=abs(math.log(u/.2)+(D-R)*t+.5*I) if u>0 else None
            if err is None or err>=2e-9:
                failures.append(dict(R=R,D=D,ell=t,u_raw=float(u),u_positive_exact=constant_flow(t,D,R,1,.5,.2),error_log_R0=err))
print(json.dumps(dict(failed_count=len(failures),cases=failures),sort_keys=True,indent=2))
