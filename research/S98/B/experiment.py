import json, math, hashlib
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares

HERE=Path(__file__).resolve().parent
MECHS=['R4','R3','R5','CUBIC','NONAFFINE','SHIFT_D','OFFSET']
DTRAIN=[1,2,4,6,8,10]
DHELD=[3,5,7,9]
MODELS=['free','fixed2','fixed3','fixed4','fixed5','fixed8','exp','cubic','polyk','constantk','constant']
RNGBOOT=980500
RNGPERM=980600

def exact(u0,ell,k,a,p=1):
    # du/dell = k*u - a*u^(1+p), transformed v=u^(-p).
    u0,ell,k=np.broadcast_arrays(np.asarray(u0,float),np.asarray(ell,float),np.asarray(k,float))
    z=p*k*ell
    # scaled expression avoids overflow, with stable expm1 near k=0
    f=np.ones_like(z)
    np.divide(-np.expm1(-z),z,out=f,where=z!=0)
    v=np.exp(-z)/u0**p + p*a*ell*f
    return v**(-1/p)

def generation(mech,dims,seed,long=False):
    rng=np.random.default_rng(seed); rows=[]
    ell=np.linspace(.3,3.3,11) if long else np.linspace(.15,1.5,10)
    for d in dims:
        for j in range(8):
            u0=float(np.exp(rng.uniform(np.log(.3),np.log(1.3))))
            r={'R3':3,'R5':5}.get(mech,4); k=.65*(r-d); p=2 if mech=='CUBIC' else 1
            if mech=='NONAFFINE': k=.65*(4-d)+.19*(d-5)**2
            if mech=='SHIFT_D':
                x=np.minimum(ell,.75); u=exact(u0,x,k,.42)
                u=exact(u,np.maximum(ell-.75,0),k+1.2,.42)
            else: u=exact(u0,ell,k,.42,p)
            if mech=='OFFSET': u0+=.12; u+=.12
            u*=np.exp(rng.normal(0,.015,len(ell)))
            rows.append((d,u0,u))
    return {'D':np.array([x[0] for x in rows]),'u0':np.array([x[1] for x in rows]),'u':np.array([x[2] for x in rows]),'ell':ell}
def subset(data,idx):
    return {k:(v[idx] if k!='ell' else v) for k,v in data.items()}
def predict(name,par,data):
    d=data['D'][:,None]; ell=data['ell'][None,:]; u0=data['u0'][:,None]
    if name=='constant': return np.broadcast_to(u0,data['u'].shape)
    if name in ('free','cubic','exp'):
        r,s=par[:2]; a=0 if name=='exp' else par[2]; k=s*(r-d)
    elif name.startswith('fixed'):
        r=float(name[5:]); s,a=par; k=s*(r-d)
    elif name=='polyk':
        x=(d-5.5)/4.5; k=par[0]+par[1]*x+par[2]*x*x+par[3]*x*x*x; a=par[4]
    elif name=='constantk': k,a=par
    return exact(u0,ell,k,a,2 if name=='cubic' else 1)
def params(name):
    if name in ('free','cubic'): return [4,.5,.3],([-2,.0001,0],[14,2,4])
    if name=='exp': return [4,.5],([-2,.0001],[14,2])
    if name.startswith('fixed'): return [.5,.3],([.0001,0],[2,4])
    if name=='polyk': return [-1,-2,0,0,.3],([-10,-10,-10,-10,0],[10,10,10,10,4])
    if name=='constantk': return [-1,.3],([-10,0],[10,4])
    return [],([],[])
def fit(name,data):
    p,b=params(name)
    if name=='constant': return np.array(p)
    def loss(par): return (np.log(predict(name,par,data))-np.log(data['u'])).ravel()
    sol=least_squares(loss,p,bounds=b,max_nfev=400,ftol=1e-10,xtol=1e-10,gtol=1e-10)
    if not sol.success or not np.all(np.isfinite(sol.x)): raise RuntimeError(name)
    return sol.x
def score(name,par,data):
    u=predict(name,par,data); residual=np.log(u)-np.log(data['u'])
    return {'RMSE_log':float(np.sqrt(np.mean(residual**2))), 'MAE_u':float(np.mean(abs(u-data['u']))),
            'mean_log_bias_by_D':{str(int(d)):float(residual[data['D']==d].mean()) for d in np.unique(data['D'])}}
def bootstrap(data,seed):
    rng=np.random.default_rng(seed); ps=[]; fails=0
    for _ in range(120):
        ix=np.concatenate([rng.choice(np.flatnonzero(data['D']==d),size=8,replace=True) for d in DTRAIN])
        try: ps.append(fit('free',subset(data,ix)))
        except RuntimeError: fails+=1
    p=np.array(ps); return {'n_success':len(p),'n_fail':fails,'percentiles_95': np.percentile(p,[2.5,97.5],axis=0).T.tolist()}
def permute(par,data,seed):
    rng=np.random.default_rng(seed); real=score('free',par,data)['RMSE_log']; null=[]
    for _ in range(199):
        dd=dict(data); dd['D']=rng.permutation(data['D']); null.append(score('free',par,dd)['RMSE_log'])
    return {'p':float((1+sum(x<=real for x in null))/200),'null_min':min(null),'null_median':float(np.median(null))}
def run():
    # verify before data generation
    expected=(HERE/'PROTOCOL.sha256').read_text().split()[0]
    assert hashlib.sha256((HERE/'PROTOCOL.md').read_bytes()).hexdigest()==expected
    report={'protocol_sha256':expected,'mechanisms':{},'exact_witness':{}}
    for i,mech in enumerate(MECHS):
        a=generation(mech,DTRAIN,980200+i)
        pars={m:fit(m,a) for m in MODELS}
        short=generation(mech,DHELD,980300+i); long=generation(mech,DHELD,980400+i,True)
        boot=bootstrap(a,RNGBOOT+i)
        res={'fit_params':{m:p.tolist() for m,p in pars.items()},'bootstrap':boot,
             'A':{m:score(m,p,a) for m,p in pars.items()},
             'B_short':{m:score(m,p,short) for m,p in pars.items()},
             'B_long':{m:score(m,p,long) for m,p in pars.items()},
             'perm_short':permute(pars['free'],short,RNGPERM+i),'perm_long':permute(pars['free'],long,RNGPERM+100+i)}
        gates={h:{'free_rmse_under_.025':res[h]['free']['RMSE_log']<.025,
                  'no_competitor_gain_more_10pct':min(v['RMSE_log'] for m,v in res[h].items() if m!='free')>=.90*res[h]['free']['RMSE_log']} for h in ('B_short','B_long')}
        res['criteria']={'R_ci_covers_4':boot['percentiles_95'][0][0]<=4<=boot['percentiles_95'][0][1],**gates}
        report['mechanisms'][mech]=res
        print(mech,'R',pars['free'][0], 'IC',boot['percentiles_95'][0], 'short',res['B_short']['free']['RMSE_log'],'long',res['B_long']['free']['RMSE_log'],'best long',min(res['B_long'],key=lambda m:res['B_long'][m]['RMSE_log']),flush=True)
    # aliases and marginal exact solution
    ell=np.array([0.,.01,.25,1.,3.]); d=4.; k=.4; u0=.7; a=.42
    base=exact(u0,ell,k,a)
    aliases=[exact(u0,ell,s*((d+k/s)-d),a) for s in (.1,.2,.4,.8,1.6)]
    shifts=[exact(u0,ell,.65*((4+c)-(d+c)),a) for c in (-10,-1,1,10)]
    marg=exact(u0,ell,0,a)
    report['exact_witness']={'fixed_D_alias_max_abs':max(float(max(abs(z-base))) for z in aliases),
      'joint_D_R_shift_max_abs':max(float(max(abs(z-exact(u0,ell,0,a)))) for z in shifts),
      'marginal_max_abs':float(max(abs(marg-u0/(1+a*u0*ell))))}
    (HERE/'RESULTS.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__': run()
