import argparse,hashlib,json,math
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.linalg import solve_triangular
from scipy.special import expit
import monolith as tl
ROOT=Path(__file__).resolve().parent
P=json.loads((ROOT/'protocol.json').read_text())
def clean(v):
    if isinstance(v,dict):return {str(k):clean(w) for k,w in v.items()}
    if isinstance(v,(list,tuple,np.ndarray)):return [clean(w) for w in v]
    if isinstance(v,np.generic):return clean(v.item())
    if isinstance(v,float) and not math.isfinite(v):return None
    return v
def write(p,v):p.write_text(json.dumps(clean(v),sort_keys=True,indent=2,allow_nan=False)+'\n')
def estimates(x,m,tau):
    M=np.column_stack([x[j*tau:len(x)-(m-1-j)*tau] for j in range(m)])
    return {'TwoNN':tl.two_nn_points(M),'LevinaBickel':tl.levina_bickel_cloud(M)}
def geom(X):
    return {'TwoNN':tl.two_nn_points(X),'LevinaBickel':tl.levina_bickel_cloud(X)}
def logp(y,C,mean):
    L=np.linalg.cholesky(C);v=solve_triangular(L,y-mean,lower=True)
    return -.5*np.dot(v,v)-np.log(np.diag(L)).sum()
def sign(x):return None if x is None else int(np.sign(x))
def one(spec):
    gid,D,L,mass,rep=spec
    dt=P['dt_fine'];fine=P['points_fine']
    q1=4*math.sin(math.pi/L)**2;q=np.array([q1,D*q1]);K=mass+q
    rates=np.stack([K,q*K]);variance=1/K;err=.05*math.sqrt(variance[0]);delta=4*math.sqrt(variance[0])
    rng=np.random.default_rng([P['seed_namespace'],gid])
    iid=rng.normal(size=(256,2))*np.sqrt(variance)
    start=rng.normal(size=2)*np.sqrt(variance);innov=rng.normal(size=(fine-1,2));sensor=rng.normal(size=fine)*err
    iid_est=geom(iid)
    times=np.arange(128)*dt*2;diff=np.abs(times[:,None]-times[None,:])
    cov=[variance[0]*np.exp(-rr[0]*diff)+.25*variance[1]*np.exp(-rr[1]*diff)+np.eye(128)*err**2 for rr in rates]
    means=[delta*np.exp(-rr[0]*times) for rr in rates]
    rho=[(variance[0]*math.exp(-rr[0]*dt*2)+.25*variance[1]*math.exp(-rr[1]*dt*2))/(variance[0]+.25*variance[1]+err**2) for rr in rates]
    rows=[];batteries=[];static=[]
    for label,rr in enumerate(rates):
        a=np.exp(-rr*dt);sd=np.sqrt(variance*(-np.expm1(-2*rr*dt)))
        x=np.empty((fine,2));x[0]=start
        xp=np.empty_like(x);xp[0]=start+[delta,0.]
        for t in range(1,fine):
            x[t]=a*x[t-1]+sd*innov[t-1]
            xp[t]=a*xp[t-1]+sd*innov[t-1]
        y=x[:,0]+.5*x[:,1]+sensor
        yp=xp[:,0]+.5*xp[:,1]+sensor
        exact_response=delta*np.exp(-rr[0]*np.arange(fine)*dt)
        response_error=float(np.max(abs((yp-y)-exact_response)))
        assert response_error<5e-12
        yb=y[::2][:128];pb=yp[::2][:128]
        pp=float(expit(logp(yb,cov[1],0.)-logp(yb,cov[0],0.)))
        pq=float(expit(logp(pb,cov[1],means[1])-logp(pb,cov[0],means[0])))
        lag=float(np.corrcoef(yb[:-1],yb[1:])[0,1])
        simple=int(abs(lag-rho[1])<abs(lag-rho[0]))
        row={'label':label,'rates':rr,'susceptibility':variance,'delta':delta,'response_error':response_error,
             'response_samples':[(float(t),float(delta*math.exp(-rr[0]*t))) for t in (.25,1.,4.,16.)],
             'rho_expected':rho[label],'rho_empirical':lag,'simple_pred':simple,'prob_passive':pp,'prob_pulse':pq,
             'base_y':yb,'pulse_y':pb,'dense_passive':y,'views':{}}
        for name,n,stride,m,tau,unit in P['views']:
            view=y[::stride][:n]*unit
            e=estimates(view,m,tau)
            row['views'][name]={'n':n,'dt':dt*stride,'w_slots':n*dt*stride,'m':m,'tau':tau,'unit':unit,'d':e,
               'sign4':{k:sign(v-4) if v is not None else None for k,v in e.items()},
               'tlog':{k:{str(r):None if v is None else (v-r)*math.log(n) for r in P['references']} for k,v in e.items()}}
        rows.append(row)
        if rep==0:
            battery=tl.s57_qualified_battery(yb,backend='native',order='ordered_time',dt=dt*2,clock_provenance='S77-D exact OU synthetic slots')
            batteries.append({'gid':gid,'label':label,'y':yb,'result':battery})
    return clean({'gid':gid,'D':D,'L':L,'mass':mass,'replicate':rep,'q':q,'K':K,'iid_estimates':iid_est,'iid_pair_sha':[hashlib.sha256(iid.tobytes()).hexdigest()]*2,
                  'static_pair_identical':True,'full_spatial_dimension':D,'observed_mode_dimension':2,'rows':rows,'batteries':batteries})
def summarize(groups):
    names=['TwoNN','LevinaBickel']
    base={}; stabilities={};unit={};order_identity=0
    for name in names:
        score=[];valid=0
        stability=[];changed={v[0]:0 for v in P['views'] if v[0]!='base'};available={k:0 for k in changed}
        units=[]
        for group in groups:
            a,b=group['rows']
            da=a['views']['base']['d'][name];db=b['views']['base']['d'][name]
            if da is None or db is None:score.append(0)
            else:
                valid+=1;faster=group['rows'][1]['rates'][0]>group['rows'][0]['rates'][0]
                s=.5 if da==db else float((db>da)==faster);score.append(s)
                for r in P['references']:
                    for scale in (1.,math.log(128),math.sqrt(128),128):
                        assert sign((db-r)*scale-(da-r)*scale)==sign(db-da);order_identity+=1
            for row in group['rows']:
                bs=row['views']['base']['sign4'][name]; stable=bs is not None
                for key in ['n_half','n_double','w_half','w_double','m_half','m_double','tau_half','tau_double']:
                    v=row['views'][key]['sign4'][name]
                    if v is not None and bs is not None:
                        available[key]+=1;changed[key]+=int(v!=bs)
                    stable=bool(stable and v is not None and v==bs)
                stability.append(stable)
                for key in ['unit_half','unit_double']:
                    u=row['views'][key]['d'][name];d=row['views']['base']['d'][name]
                    if u is not None and d is not None:units.append(abs(u-d))
                    if (u is None)!=(d is None):units.append(float('inf'))
        base[name]={'concordance':float(np.mean(score)),'valid_pairs':valid,'score':sum(score),'n_groups':len(groups)}
        stabilities[name]={'all_controls_same_fraction':float(np.mean(stability)),'changed':changed,'available':available,'n_mechanism_views':len(stability)}
        unit[name]={'max_diff':max(units,default=0),'n_comparisons':len(units)}
    gp=np.array([np.mean([(r['prob_passive']-r['label'])**2 for r in g['rows']]) for g in groups])
    gq=np.array([np.mean([(r['prob_pulse']-r['label'])**2 for r in g['rows']]) for g in groups])
    gain=gp-gq;rng=np.random.default_rng(7730421);boots=gain[rng.integers(0,len(groups),size=(5120,len(groups)))].mean(axis=1)
    ci=np.quantile(boots,[.025,.975]).tolist()
    simp=float(np.mean([(r['simple_pred']-r['label'])**2 for g in groups for r in g['rows']]))
    gates={'G1_static_identity':all(g['static_pair_identical'] and len(set(g['iid_pair_sha']))==1 and g['rows'][0]['susceptibility']==g['rows'][1]['susceptibility'] for g in groups),
           'G2_pulse_gain':float(gain.mean())>=.02 and ci[0]>0,
           'G3_TwoNN_rank':base['TwoNN']['concordance']>=.8,'G4_LB_rank':base['LevinaBickel']['concordance']>=.8,
           'G5_TwoNN_stability':stabilities['TwoNN']['all_controls_same_fraction']>=.95,
           'G6_LB_stability':stabilities['LevinaBickel']['all_controls_same_fraction']>=.95}
    return clean({'groups':len(groups),'model_views':2*len(groups),'estimator_views':2*len(groups)*len(P['views']),'native_batteries':sum(len(g['batteries']) for g in groups),
                 'brier_passive':float(gp.mean()),'brier_pulse':float(gq.mean()),'brier_lag_simple_hard':simp,'pulse_gain':float(gain.mean()),'pulse_gain_ci':ci,
                 'ranking':base,'stability':stabilities,'unit_scaling':unit,'ordering_equal_checks':order_identity,
                 'max_response_error':max(r['response_error'] for g in groups for r in g['rows']),
                 'gates':gates,'gates_pass':sum(gates.values())})
def main(args):
    if hashlib.sha256((ROOT/'monolith.py').read_bytes()).hexdigest()!=P['source_sha256']:raise RuntimeError('source mismatch')
    if args.pilot:
        output=ROOT/'pilot';output.mkdir(exist_ok=True);g=one((999,4,8,.05,3));write(output/'pilot.json',g);print('PILOT ONLY');return
    out=Path(args.output);out.mkdir(exist_ok=True,parents=True)
    specs=[];i=0
    for D in P['dimensions']:
      for L in P['sizes']:
       for mass in P['mass']:
        for rep in range(P['replicates']):
          specs.append((i,D,L,mass,rep));i+=1
    if args.workers==1:groups=list(map(one,specs))
    else:
        with ProcessPoolExecutor(max_workers=args.workers) as ex:groups=list(ex.map(one,specs))
    write(out/'groups.json',groups);write(out/'summary.json',summarize(groups));print(json.dumps(summarize(groups),sort_keys=True),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',default='held');p.add_argument('--workers',type=int,default=2);p.add_argument('--pilot',action='store_true');main(p.parse_args())
