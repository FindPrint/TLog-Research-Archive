"""Independent S77-D auditor: no source/import of run_s77d. Recomputes known-model inputs and scores."""
import json,hashlib,math,sys
from pathlib import Path
import numpy as np
from scipy.special import expit
ROOT=Path(__file__).resolve().parent
P=json.loads((ROOT/'protocol.json').read_text())
out=Path(sys.argv[1] if len(sys.argv)>1 else 'held')
groups=json.loads((out/'groups.json').read_text());summary=json.loads((out/'summary.json').read_text())
checks=0;max_input=0.;max_prob=0.;max_response_error=0.
def ck(x,what='check'):
 global checks
 if not x:raise AssertionError(what)
 checks+=1
def numeric(a,b,tol=1e-11):
 global max_input
 a=np.asarray(a,float);b=np.asarray(b,float)
 ck(a.shape==b.shape)
 err=float(np.max(np.abs(a-b),initial=0));max_input=max(max_input,err)
 ck(err<=tol)
def sg(x):return int(x>0)-int(x<0)
def lpdf(y,C,mean):
 v=y-mean; s,l=np.linalg.slogdet(C);ck(s>0)
 return -.5*(l+v@np.linalg.solve(C,v))
gains=[];gp=[];gq=[];simple=[];rs={k:[] for k in ('TwoNN','LevinaBickel')};stable={k:[] for k in rs};valid={k:0 for k in rs};orders=0;nb=0
specs=[(D,L,m,r) for D in P['dimensions'] for L in P['sizes'] for m in P['mass'] for r in range(P['replicates'])]
ck(len(groups)==len(specs)==72);ck(hashlib.sha256((ROOT/'monolith.py').read_bytes()).hexdigest()==P['source_sha256'])
for gid,(g,(D,L,mass,rep)) in enumerate(zip(groups,specs)):
 ck((g['gid'],g['D'],g['L'],g['mass'],g['replicate'])==(gid,D,L,mass,rep))
 q1=2-2*np.cos(2*np.pi/L); q=np.array([q1,D*q1]); K=mass+q;rate=np.vstack([K,K*q]); var=1/K
 numeric(g['q'],q);numeric(g['K'],K);ck(g['full_spatial_dimension']==D and g['observed_mode_dimension']==2)
 # Generate precise coupled source using original known input expression, verify paired identical equilibrium samples.
 q_orig=4*math.sin(math.pi/L)**2*np.array([1.,D]); vo=1/(mass+q_orig)
 rng=np.random.default_rng([P['seed_namespace'],gid]); iid=rng.normal(size=(256,2))*np.sqrt(vo)
 digest=hashlib.sha256(iid.tobytes()).hexdigest();ck(g['iid_pair_sha']==[digest,digest] and g['static_pair_identical'])
 start=rng.normal(size=2)*np.sqrt(vo); innov=rng.normal(size=(P['points_fine']-1,2)); err=.05*np.sqrt(vo[0]);sensor=rng.normal(size=P['points_fine'])*err
 delta=4/math.sqrt(K[0]);t=np.arange(128)*.25;dist=abs(t[:,None]-t[None,:])
 C=[sum(c*v*np.exp(-l*dist) for c,v,l in zip([1.,.25],var,r))+np.eye(128)*err**2 for r in rate]
 mu=[delta*np.exp(-r[0]*t) for r in rate]
 rhos=[sum(c*v*np.exp(-.25*l) for c,v,l in zip([1.,.25],var,r))/(var[0]+var[1]/4+err**2) for r in rate]
 gpp=[];gqq=[]
 for label,row in enumerate(g['rows']):
    rr=rate[label];numeric(row['rates'],rr);numeric(row['susceptibility'],var);numeric(row['delta'],delta)
    dt=P['dt_fine']; a=np.exp(-rr*dt); sd=np.sqrt(var*(1-a*a)); X=np.empty((P['points_fine'],2));X[0]=start
    for i,e in enumerate(innov,1):X[i]=a*X[i-1]+sd*e
    y=X[:,0]+X[:,1]*.5+sensor;numerical_response=delta*np.exp(-rr[0]*np.arange(len(X))*dt)
    numeric(row['dense_passive'],y); numeric(row['base_y'],y[::2][:128]); numeric(row['pulse_y'],(y+numerical_response)[::2][:128])
    max_response_error=max(max_response_error,row['response_error']);ck(row['response_error']<5e-12)
    for t0,val in row['response_samples']:numeric(val,delta*np.exp(-rr[0]*t0))
    lag=float(np.corrcoef(np.asarray(row['base_y'])[:-1],np.asarray(row['base_y'])[1:])[0,1]);numeric(row['rho_empirical'],lag)
    ck(row['simple_pred']==int(abs(lag-rhos[1])<abs(lag-rhos[0])))
    for field,YY,means in [('prob_passive',np.array(row['base_y']),[0.,0.]),('prob_pulse',np.array(row['pulse_y']),mu)]:
        p=float(expit(lpdf(YY,C[1],means[1])-lpdf(YY,C[0],means[0])));de=abs(p-row[field]);max_prob=max(max_prob,de);ck(de<2e-10,(gid,label,field,de))
    gpp.append((row['prob_passive']-label)**2);gqq.append((row['prob_pulse']-label)**2);simple.append((row['simple_pred']-label)**2)
    for nm,n,stride,m,tau,unit in P['views']:
        v=row['views'][nm];ck((v['n'],v['dt'],v['w_slots'],v['m'],v['tau'],v['unit'])==(n,stride*dt,n*stride*dt,m,tau,unit))
        for k,d in v['d'].items():
            ck(v['sign4'][k]==(None if d is None else sg(d-4)))
            for ref in P['references']:
                old=v['tlog'][k][str(ref)]
                if d is None:ck(old is None)
                else:numeric(old,(d-ref)*math.log(n))
    for k in rs:
        base=row['views']['base']['sign4'][k]
        z=[row['views'][nm]['sign4'][k] for nm in ('n_half','n_double','w_half','w_double','m_half','m_double','tau_half','tau_double')]
        stable[k].append(base is not None and all(v==base for v in z))
 gp.append(np.mean(gpp));gq.append(np.mean(gqq));gains.append(np.mean(gpp)-np.mean(gqq))
 for k in rs:
    va,vb=[r['views']['base']['d'][k] for r in g['rows']]
    if va is None or vb is None:rs[k].append(0.)
    else:
        valid[k]+=1;faster=rate[1,0]>rate[0,0];rs[k].append(.5 if va==vb else float((vb>va)==faster))
        for ref in P['references']:
            for scale in [1.,math.log(128),math.sqrt(128),128.]:
                ck(sg((vb-ref)*scale-(va-ref)*scale)==sg(vb-va));orders+=1
 ck(len(g['batteries'])==(2 if rep==0 else 0))
 for bb in g['batteries']:
    nb+=1;ck(bb['gid']==gid);ck(len(bb['result']['fields'])==29);numeric(bb['y'],g['rows'][bb['label']]['base_y'])
numeric(summary['brier_passive'],np.mean(gp));numeric(summary['brier_pulse'],np.mean(gq));numeric(summary['brier_lag_simple_hard'],np.mean(simple))
gain=np.array(gains);rng=np.random.default_rng(7730421);boot=np.array([gain[rng.integers(0,len(groups),len(groups))].mean() for _ in range(5120)])
ci=np.quantile(boot,[.025,.975]);numeric(summary['pulse_gain'],gain.mean());numeric(summary['pulse_gain_ci'],ci)
ck(summary['ordering_equal_checks']==orders and summary['native_batteries']==nb)
for k in rs:
 numeric(summary['ranking'][k]['concordance'],np.mean(rs[k]));ck(summary['ranking'][k]['valid_pairs']==valid[k])
 numeric(summary['stability'][k]['all_controls_same_fraction'],np.mean(stable[k]))
gates={'G1_static_identity':True,'G2_pulse_gain':bool(gain.mean()>=.02 and ci[0]>0),'G3_TwoNN_rank':bool(np.mean(rs['TwoNN'])>=.8),
       'G4_LB_rank':bool(np.mean(rs['LevinaBickel'])>=.8),'G5_TwoNN_stability':bool(np.mean(stable['TwoNN'])>=.95),'G6_LB_stability':bool(np.mean(stable['LevinaBickel'])>=.95)}
ck(gates==summary['gates']); ck(sum(gates.values())==summary['gates_pass'])
print(json.dumps({'checks':checks,'max_input_delta':max_input,'max_probability_delta':max_prob,'max_response_error':max_response_error,'gates':gates,'groups':len(groups),'auditor_imports_source':False,'passed':True},sort_keys=True))
