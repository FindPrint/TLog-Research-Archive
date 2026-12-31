import json,hashlib,pathlib,math,csv
import numpy as np
R=pathlib.Path(__file__).resolve().parent
def read(n):
    with (R/n).open() as f:return list(csv.DictReader(f))
P=read('PILOT_PLAN.csv');C=read('CONFIRM_PLAN.csv');allp=P+C
assert len(set(p['seed'] for p in allp))==len(allp)
for prev in ['../../../s99/A/PLAN.csv','../../../s100/A/PLAN.csv','../PILOT_PLAN.csv','../CONFIRM_PLAN.csv']:
    if (R/prev).exists():
        assert set(x['seed'] for x in read(prev)).isdisjoint(p['seed'] for p in allp)
checks=0;sample=0
for p in allp:
    x=np.loadtxt(R/p['raw'],delimiter=',',skiprows=1);N=int(p['L'])**int(p['D'])
    assert x.shape==(int(p['n']),5) and np.isfinite(x).all()
    assert np.array_equal(x[:,0],np.arange(len(x)))
    assert np.max(abs(x[:,2]*N-np.rint(x[:,2]*N)))<1e-8 and np.max(abs(x[:,1]*N-np.rint(x[:,1]*N)))<1e-8
    assert np.all((np.rint(x[:,2]*N).astype(int)+N)%2==0)
    assert np.all(abs(x[:,1])<=int(p['D'])) and np.all(abs(x[:,2])<=1) and np.all(x[:,3]>=0)
    sample+=len(x)
for a in read('aggregate.csv'):
    if not a['xi_over_L']:continue
    D,L=int(a['D']),int(a['L']);b,h=float(a['beta']),float(a['h'])
    z,f=[np.concatenate([np.loadtxt(R/p['raw'],skiprows=1,delimiter=',') for p in C if p['D']==a['D'] and p['L']==a['L'] and p['idx']==idx]) for idx in ['ZERO','FIELD']]
    m2=np.mean(z[:,2]**2);m4=np.mean(z[:,2]**4);sk=np.mean(z[:,3]);q=np.sqrt(L**D*m2/sk-1)/(2*L*np.sin(np.pi/L));chi=b*L**D*m2;U=1-m4/(3*m2*m2);resp=np.mean(f[:,2])/h
    for k,v in zip(['xi_over_L','chi_fluct','binder','g4','response','response_ratio'],[q,chi,U,3*U/q**D,resp,resp/chi]):
        assert math.isclose(float(a[k]),v,rel_tol=1e-12,abs_tol=1e-12);checks+=1
    match = float(a['xi_over_L_ci_lo'])>=.55 and float(a['xi_over_L_ci_hi'])<=.75
    assert int(a['match'])==int(match)
    qualify = match and float(a['ess_min'])>=30 and float(a['rhat_max'])<=1.1 and int(a['boot_valid'])>=.95*2048 and float(a['response_ci_lo'])>0
    assert int(a['qualified'])==int(qualify)
out=dict(chains=len(allp),observations=sample,independent_moments_checks=checks,unique_seeds=True,raw_all_valid=True,qualified_cells=sum(int(x['qualified']) for x in read('aggregate.csv')))
(R/'AUDIT.json').write_text(json.dumps(out,indent=2)+'\n')
print(out)
