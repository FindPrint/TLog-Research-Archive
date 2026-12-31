from pathlib import Path
import json,copy,hashlib,sys,subprocess,tempfile
import math
import numpy as np
from scipy.integrate import solve_ivp
EXPECTED='950df6e54188440b213aac04422df65b5bbff35cf59f1bbec550a01aa42e0b06'
def row(group,D,u0,cubic=False):
    t=np.array([0,.2,.5,1,1.5,2.])
    def fun(l,z):
        u=math.exp(z[0])
        return [.75*(4-D)-.35*u-(.8*u*u if cubic else 0.)]
    y=solve_ivp(fun,[0,2],[math.log(u0)],t_eval=t,rtol=1e-12,atol=1e-13,method='DOP853')
    assert y.success
    return dict(group=group,D=D,b=np.exp(t).tolist(),u=np.exp(y.y[0]).tolist())
def request(cubic=False,wide=False):
    p=dict(axis_kind='length_ratio',axis_unit='dimensionless',coupling_unit='dimensionless',coupling_source='independent synthetic coupling',measurement_representation='raw_positive_coupling',geometry_source='declared synthetic external D',geometry_independent=True,interaction='declared scalar law under test',split_provenance='synthetic groups disjoint',bounds=dict(c=[.1,2.],dc=[1.,8.],a=[0.,2.]),max_condition=1e6,max_holdout_group_log_mae=10. if wide else 1e-5,max_holdout_D_mae=1000. if wide else 1e-5,min_holdout_inverse_coverage=1/3 if wide else 1.)
    return dict(schema='tlog-flow-calibration-v1',contract=p,train=[row(f'T{D}_{u0}',D,u0,cubic) for D in [2,4,6] for u0 in [.2,.7]],holdout=[row(f'H{D}',D,u0,cubic) for D,u0 in [(3,.3),(4,.4),(5,.5)]])
def run(monolith,req):
    with tempfile.TemporaryDirectory() as d:
        f=Path(d)/'request.json';f.write_text(json.dumps(req,sort_keys=True))
        p=subprocess.run([sys.executable,str(monolith),'--calibrate-flow','--input',str(f)],capture_output=True,text=True,timeout=90)
        if p.returncode:
            # exclude ephemeral temp path, record last error message only
            return dict(rc=p.returncode,error=p.stderr.strip().splitlines()[-1])
        r=json.loads(p.stdout)
        assert r['physical_qualification']=='NOT_ESTABLISHED' and not r['physical_dimension_certified'] and not r['universal_physical_law_established']
        fit=r['fit'];held=r['holdout']
        return dict(rc=0,status=r['status'],params=fit.get('params') if fit else None,holdout_error=held['group_mean_log_mae'] if held else None,holdout_inverse_error=held['inverse_D_mae'] if held else None,failed_gates=held['failed_gates'] if held else None,physical=r['physical_qualification'])
def main():
    monolith=Path(sys.argv[1]).resolve();assert hashlib.sha256(monolith.read_bytes()).hexdigest()==EXPECTED
    base=request()
    offset=copy.deepcopy(base)
    for r in offset['train']+offset['holdout']:r['D']+=1
    dup=copy.deepcopy(base);dup['holdout'][0]=dict(dup['train'][0],group='new_label')
    fixed=copy.deepcopy(base);fixed['train']=[row(f'F{i}',4,u0) for i,u0 in enumerate([.21,.26,.33,.41,.59,.69])]
    no_indep=copy.deepcopy(base);no_indep['contract']['geometry_independent']=False
    reps={k:run(monolith,v) for k,v in [('nominal',base),('dimension_offset',offset),('duplicate_declared_different',dup),('dimension_fixed',fixed),('undeclared_independence',no_indep),('cubic_strict',request(cubic=True)),('cubic_permissive',request(cubic=True,wide=True))]}
    print(json.dumps(reps,indent=2,sort_keys=True,allow_nan=False))
    assert reps['nominal']['status']=='AVAILABLE_CONDITIONAL_PREDICTIVE_CALIBRATION'
    assert reps['dimension_offset']['status']=='AVAILABLE_CONDITIONAL_PREDICTIVE_CALIBRATION'
    for name,dc in [('nominal',4),('dimension_offset',5)]:
        r=reps[name];assert abs(r['params']['dc']-dc)<1e-5 and abs(r['params']['c']-.75)<1e-5 and abs(r['params']['a']-.35)<1e-5 and r['holdout_error']<1e-5
    assert reps['duplicate_declared_different']['rc']==2 and 'duplicate' in reps['duplicate_declared_different']['error']
    assert reps['dimension_fixed']['status']=='NON_IDENTIFIABLE_INSUFFICIENT_EXTERNAL_DIMENSION_LEVELS'
    assert reps['undeclared_independence']['rc']==2
    assert reps['cubic_strict']['status']=='REFUSED_HOLDOUT'
    assert reps['cubic_permissive']['physical']=='NOT_ESTABLISHED'
if __name__=='__main__':main()
