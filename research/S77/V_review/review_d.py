"""Independent OU, lattice and score recomputation from serialized held rows."""
import json,math,hashlib
from pathlib import Path
import numpy as np
from scipy.linalg import cholesky,solve_triangular
from scipy.special import expit
root=Path(__file__).resolve().parents[1]/'d'; P=json.load(open(root/'protocol.json')); G=json.load(open(root/'held/groups.json')); S=json.load(open(root/'held/summary.json'))
checks=0
def eq(a,b):
 global checks
 if isinstance(a,dict):
  assert set(a)==set(b);[eq(v,b[k]) for k,v in a.items()]
 elif isinstance(a,(list,np.ndarray)):
  assert np.allclose(np.asarray(a),np.asarray(b),atol=2e-10,rtol=2e-10),(a,b);checks+=np.size(a)
 else:
  assert np.isclose(a,b,atol=2e-10,rtol=2e-10),(a,b);checks+=1
def logdensity(y,mean,cov):
 L=cholesky(cov,lower=True);z=solve_triangular(L,y-mean,lower=True)
 return -.5*(z@z+2*np.log(np.diag(L)).sum())
p=[];r=[];h=[];maxerr=0.;names=['TwoNN','LevinaBickel'];rank={n:[] for n in names};stable={n:[] for n in names};change={n:{v[0]:0 for v in P['views'] if v[0]!='base'} for n in names};avail={n:change[n].copy() for n in names};units={n:[] for n in names};ordering=0
for i,g in enumerate(G):
 D,L,m=g['D'],g['L'],g['mass']; q=4*np.sin(np.pi/L)**2*np.array([1,D]); k=m+q; var=1/k; rates=[k,q*k]; dt=P['dt_fine'];n=P['points_fine'];noise=.05*np.sqrt(var[0]);delta=4*np.sqrt(var[0]);eq(g['gid'],i);eq(g['q'],q);eq(g['K'],k)
 rng=np.random.default_rng([P['seed_namespace'],i]); iid=rng.normal(size=(256,2))*np.sqrt(var); digest=hashlib.sha256(iid.tobytes()).hexdigest();assert g['iid_pair_sha']==[digest,digest] and g['static_pair_identical'];checks+=3
 initial=rng.normal(size=2)*np.sqrt(var);eps=rng.normal(size=(n-1,2));sensor=rng.normal(size=n)*noise;t=np.arange(128)*dt*2; lag=np.abs(t[:,None]-t)
 cov=[sum(v*c*np.exp(-rate*lag) for rate,v,c in zip(rs,var,[1,.25]))+np.eye(128)*noise**2 for rs in rates];means=[delta*np.exp(-rs[0]*t) for rs in rates];rho=[c[0,1]/c[0,0] for c in cov]
 pp=[];qq=[]
 for j,row in enumerate(g['rows']):
  rs=rates[j];eq(row['rates'],rs);eq(row['susceptibility'],var);eq(row['delta'],delta);a=np.exp(-rs*dt);sd=np.sqrt(var*(1-np.exp(-2*rs*dt)));x=np.empty((n,2));x[0]=initial
  for z in range(1,n): x[z]=a*x[z-1]+sd*eps[z-1]
  y=x@np.array([1,.5])+sensor; yp=y+delta*np.exp(-rs[0]*np.arange(n)*dt)
  eq(row['dense_passive'],y);eq(row['base_y'],y[::2][:128]);eq(row['pulse_y'],yp[::2][:128]);eq(row['response_samples'],[[a,delta*np.exp(-rs[0]*a)] for a in (.25,1,4,16)])
  e=np.max(abs(np.array(row['pulse_y'])-np.array(row['base_y'])-means[j]));maxerr=max(maxerr,e);assert e<5e-12
  pv=expit(logdensity(y[::2][:128],0,cov[1])-logdensity(y[::2][:128],0,cov[0]));qv=expit(logdensity(yp[::2][:128],means[1],cov[1])-logdensity(yp[::2][:128],means[0],cov[0]));eq(pv,row['prob_passive']);eq(qv,row['prob_pulse']);pp.append((pv-j)**2);qq.append((qv-j)**2)
  autoc=np.corrcoef(y[:254:2],y[2:256:2])[0,1];eq(autoc,row['rho_empirical']);eq(rho[j],row['rho_expected']);hard=int(abs(autoc-rho[1])<abs(autoc-rho[0]));eq(hard,row['simple_pred']);h.append((hard-j)**2)
  for name,c,stride,m,tau,unit in P['views']:
   v=row['views'][name];eq([v[k] for k in ['n','dt','w_slots','m','tau','unit']],[c,dt*stride,c*dt*stride,m,tau,unit])
   for field in names:
    a=v['d'][field];assert a is not None
    eq(v['sign4'][field],np.sign(a-4));eq(v['tlog'][field],{str(z):(a-z)*math.log(c) for z in P['references']})
  for field in names:
   v=row['views'];b=v['base']['d'][field];sign=np.sign(b-4);s=True
   for name in change[field]:
    val=v[name]['d'][field]
    if name.startswith('unit'):units[field].append(abs(val-b));continue
    diff=np.sign(val-4)!=sign;avail[field][name]+=1;change[field][name]+=int(diff);s=s and not diff
   stable[field].append(s)
 p.append(np.mean(pp));r.append(np.mean(qq))
 for field in names:
  da,db=(a['views']['base']['d'][field] for a in g['rows']);rank[field].append(.5 if da==db else float((db>da)==(rates[1][0]>rates[0][0])))
  for ref in P['references']:
   for scale in (1,math.log(128),math.sqrt(128),128):
    eq(np.sign(scale*(db-ref)-scale*(da-ref)),np.sign(db-da));ordering+=1
gain=np.array(p)-r;rng=np.random.default_rng(7730421);ci=np.quantile(gain[rng.integers(0,len(G),(5120,len(G)))].mean(1),[.025,.975])
o={'brier_passive':np.mean(p),'brier_pulse':np.mean(r),'pulse_gain':np.mean(gain),'pulse_gain_ci':ci,'brier_lag_simple_hard':np.mean(h),'ranking':{n:{'concordance':np.mean(rank[n]),'score':sum(rank[n]),'valid_pairs':72,'n_groups':72} for n in names},'stability':{n:{'all_controls_same_fraction':np.mean(stable[n]),'changed':change[n],'available':avail[n],'n_mechanism_views':144} for n in names},'unit_scaling':{n:{'max_diff':max(units[n]),'n_comparisons':len(units[n])} for n in names},'ordering_equal_checks':ordering}
for key,v in o.items():eq(v,S[key])
gates={'G1_static_identity':True,'G2_pulse_gain':bool(o['pulse_gain']>=.02 and ci[0]>0),'G3_TwoNN_rank':bool(np.mean(rank['TwoNN'])>=.8),'G4_LB_rank':bool(np.mean(rank['LevinaBickel'])>=.8),'G5_TwoNN_stability':bool(np.mean(stable['TwoNN'])>=.95),'G6_LB_stability':bool(np.mean(stable['LevinaBickel'])>=.95)}
assert gates==S['gates']; out={'assertions':checks,'gates':gates,'max_analytic_response_error_subsampled':float(maxerr),'scope':'Only two projected Gaussian lattice modes, common static distribution; all rates positive and physical OU stable. Estimator numbers checked as serialized outputs, not independent estimator implementation. Stability denominator is 144 mechanism views nested in 72 paired groups.'}
Path(__file__).with_name('audit_d.json').write_text(json.dumps(out,indent=2));print(checks,gates)
