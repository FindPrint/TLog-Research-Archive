"""Independent reference via scipy ODE integration and audited output structure."""
import json, hashlib
from pathlib import Path
from itertools import product
import numpy as np
from scipy.integrate import solve_ivp
from experiment import exact, MODELS, MECHS
here=Path(__file__).resolve().parent
result=json.loads((here/'RESULTS.json').read_text())
count=0; maxrel=0.
for u0,k,a,p in product([.05,.7,2.],[-4.,-1.,-1e-12,0.,1e-12,1.,4.],[.05,.42,1.],[1,2]):
    tt=np.array([0.,.125,.4,.75,1.5,3.3])
    z=solve_ivp(lambda t,y:k*y-a*y**(1+p),(0,tt[-1]),[u0],t_eval=tt,rtol=2e-12,atol=1e-16)
    assert z.success
    true=z.y[0]; trial=exact(u0,tt,k,a,p)
    err=float(np.max(np.abs(trial-true)/np.maximum(abs(true),1e-15)))
    maxrel=max(maxrel,err); assert err<2e-7
    count+=len(tt)
for me in MECHS:
    r=result['mechanisms'][me]
    assert set(r['fit_params'])==set(MODELS)
    assert r['bootstrap']['n_success']+r['bootstrap']['n_fail']==120
    assert len(r['bootstrap']['percentiles_95'])==3
    for lo,hi in r['bootstrap']['percentiles_95']:
        assert np.isfinite(lo) and np.isfinite(hi) and lo<=hi
        count+=1
    for h in ['A','B_short','B_long']:
        assert set(r[h])==set(MODELS)
        for v in r[h].values():
            assert v['RMSE_log']>=0 and np.isfinite(v['RMSE_log'])
            assert v['MAE_u']>=0 and np.isfinite(v['MAE_u'])
            assert set(v['mean_log_bias_by_D'])==set(map(str,[1,2,4,6,8,10] if h=='A' else [3,5,7,9]))
            count+=3
    for p in ['perm_short','perm_long']:
        assert .005<=r[p]['p']<=1 and abs(r[p]['p']*200-round(r[p]['p']*200))<1e-9
        count+=1
assert result['exact_witness']['fixed_D_alias_max_abs']<1e-12
assert result['exact_witness']['joint_D_R_shift_max_abs']<1e-12
assert result['exact_witness']['marginal_max_abs']<1e-12
count+=3
record={'asserted_checks':count,'ode_paths':126,'max_ode_rel_err':maxrel,'results_sha256':hashlib.sha256((here/'RESULTS.json').read_bytes()).hexdigest()}
(here/'AUDIT.json').write_text(json.dumps(record,indent=2)+'\n')
print(record)
