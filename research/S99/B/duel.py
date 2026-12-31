"""Independent S99-B model comparison. No monolith code imported."""
from __future__ import annotations
from pathlib import Path
import math, hashlib, json, csv, sys
import numpy as np
from scipy.optimize import least_squares

HERE=Path(__file__).resolve().parent
EXPECTED={2:[8,12,16,20],3:[6,8,10,12],4:[4,6,8,10],5:[4,5,6,7]}
REGIMES=[.97,1.,1.03]
CROSS=['constant','powerD','marginalD','fixed2','fixed3','fixed4','fixed5','free','exp','cubic','polyk','fixed4_aD']
FOUR=['constant','powerD','marginalD','logpower','marginal_signed']
BOOT=100
EPS=1e-12

def finite_float(x):
    try:
        y=float(x)
        return y if math.isfinite(y) else None
    except (TypeError,ValueError):return None
def truth(x):
    return str(x).strip().lower() in ('1','true','yes','qualified','pass','ok','1.0')

def protocol_hash():
    exp=(HERE/'PROTOCOL.sha256').read_text().split()[0]
    act=hashlib.sha256((HERE/'PROTOCOL.md').read_bytes()).hexdigest()
    assert exp==act
    return exp

def load_csv(path):
    with path.open(newline='') as f:return list(csv.DictReader(f))

def adapt(raw,agg):
    """Explicit adapter uses ratio/regime field, D,L, split, chain, qualified; moments only if all present."""
    cells={};meta=dict(columns=list(raw[0]) if raw else [], rejected=[])
    for r in raw:
        d,L=int(r['D']),int(r['L']); split=str(r['split']).upper()
        assert d in EXPECTED and L in EXPECTED[d]
        assert split==['DEV','DEV','CAL','HELD'][EXPECTED[d].index(L)]
        keyr=r.get('beta_ratio',r.get('ratio',r.get('regime')))
        mapping={'low':.97,'sub':.97,'hot':.97,'critical':1.,'crit':1.,'high':1.03,'super':1.03,'cold':1.03}
        try: reg=float(keyr)
        except (ValueError,TypeError):reg=mapping[str(keyr).lower()]
        assert any(abs(reg-t)<1e-6 for t in REGIMES)
        reg=min(REGIMES,key=lambda x:abs(x-reg))
        key=(reg,d,L)
        q=truth(r.get('qualified'))
        identity=r.get('chain')
        c=dict(chain=identity,n=int(float(r.get('n','1024'))),qualified=q,
          g4=finite_float(r.get('g4')),chi=finite_float(r.get('chi')),binder=finite_float(r.get('binder')),xi=finite_float(r.get('xi')),
          m2=finite_float(r.get('m2_mean',r.get('mean_m2'))),m4=finite_float(r.get('m4_mean',r.get('mean_m4'))),
          sk=finite_float(r.get('sk_mean',r.get('mean_sk'))))
        cells.setdefault(key,[]).append(c)
    for k,cs in cells.items():
        assert len({x['chain'] for x in cs})==len(cs),k
    acells={}
    for r in agg:
        key=(float(r['beta_ratio']),int(r['D']),int(r['L']))
        assert key not in acells
        acells[key]=dict(qualified=truth(r['qualified']),g4=finite_float(r['g4']),xi=finite_float(r['xi']),n_chains=int(r['n_chains']))
    assert set(cells)==set(acells)
    return cells,acells,meta

def cell_measure(key,chains):
    """Recompute moments from equally weighted independent-chain time averages (sample n weights)."""
    _,d,L=key
    cs=chains
    if len(cs)<3:return None,'INSUFFICIENT_CHAINS'
    if not all(r['n']>0 for r in cs):return None,'BAD_COUNT'
    if all(r['m2'] is not None and r['m4'] is not None and r['sk'] is not None for r in cs):
        weights=np.array([r['n'] for r in cs],float)
        m2,m4,sk=[float(np.average([r[k] for r in cs],weights=weights)) for k in ('m2','m4','sk')]
        chi=L**d*m2  # m=M/N in A; S(k) in A is |M_k|²/N.
        if not (m2>0 and m4>0 and sk>0 and chi/sk>1):return None,'XI_UNAVAILABLE'
        U=1-m4/(3*m2*m2)
        xi=math.sqrt(chi/sk-1)/(2*math.sin(math.pi/L))
        g=3*(L/xi)**d*U
        if not math.isfinite(g) or g<=0:return None,'G4_NONPOSITIVE'
        return g,'POOLED_MOMENTS'
    return None,'MOMENTS_NOT_AVAILABLE'

def logexact(u0,t,k,a,p=1):
    """Positive branch of Bernoulli du/dt=k*u-a*u^(p+1), stable near k=0."""
    z=p*k*t
    v=np.ones_like(z)
    np.divide(-np.expm1(-z),z,out=v,where=z!=0)
    term=p*a*t*v
    if np.any(term<0):raise ValueError('negative term')
    with np.errstate(divide='ignore'):
        logterm=np.log(term)
    out=-np.logaddexp(-z-p*np.log(u0),logterm)/p
    return out

def data(keys,obs,train_sizes):
    """Anchor always smallest declared DEV; only include valid cell keys."""
    anchors={}
    for reg,d,L in keys:
        a=(reg,d,EXPECTED[d][0])
        if a not in obs:raise ValueError('missing anchor')
        anchors[d]=obs[a]
    ds=np.array([d for (r,d,L) in keys if L in train_sizes.get(d,[])],float)
    ls=np.array([L for (r,d,L) in keys if L in train_sizes.get(d,[])],float)
    us=np.array([obs[k] for k in keys if k[2] in train_sizes.get(k[1],[])],float)
    u0=np.array([anchors[int(d)] for d in ds])
    l0=np.array([EXPECTED[int(d)][0] for d in ds],float)
    return dict(D=ds,L=ls,u=us,ell=np.log(ls/l0),u0=u0,L0=l0,anchors=anchors)

def model_meta(name,ds):
    Amax=math.log1p(1e4)
    if name=='constant': return [],([],[])
    if name in ('powerD','marginalD'):
        n=len(ds)
        if name=='powerD':return [0.]*n,([-8.]*n,[8.]*n)
        return [math.log1p(.2)]*n,([0.]*n,[Amax]*n)
    if name=='logpower':return [0.],([-8.],[8.])
    # signed a parameter uses transformed ratio r in [-0.95, Amax] handled in predict
    if name=='marginal_signed':return [0.],([-.95],[Amax])
    if name=='exp':return [4.,.6],([0.,0.],[8.,4.])
    if name in ('free','cubic'):return [4.,.6,math.log1p(.2)],([0.,0.,0.],[8.,4.,Amax])
    if name=='polyk':return [0.,-.5,0.,math.log1p(.2)],([-30.,-30.,-30.,0.],[30.,30.,30.,Amax])
    if name=='fixed4_aD':return [.6]+[math.log1p(.2)]*len(ds),([0.]+[0.]*len(ds),[4.]+[Amax]*len(ds))
    if name.startswith('fixed'):return [.6,math.log1p(.2)],([0.,0.],[4.,Amax])
    raise ValueError(name)

def predict(name,p,dat,ds):
    u0=dat['u0']; t=dat['ell']; d=dat['D']; L=dat['L']; l0=dat['L0']
    ind=np.array([ds.index(int(x)) for x in d])
    if name=='constant':return np.log(u0)
    if name=='powerD':return np.log(u0)+p[ind]*t
    if name=='marginalD':return -np.log(1/u0+np.expm1(p[ind])*t)
    if name=='logpower':return np.log(u0)+p[0]*np.log(np.log(L)/np.log(l0))
    if name=='marginal_signed':
        # monotone transform maintaining positivity over declared grid (including held sizes).
        maxell=np.array([math.log(EXPECTED[int(x)][-1]/EXPECTED[int(x)][0]) for x in d])
        a=p[0]/(u0*maxell) if p[0]<0 else np.expm1(p[0])
        return -np.log(1/u0+a*t)
    if name in ('exp','free','cubic'):
        k=p[1]*(p[0]-d)
        a=0 if name=='exp' else np.expm1(p[2])
    elif name=='fixed4_aD':
        k=p[0]*(4-d); a=np.expm1(p[1:][ind])
    elif name=='polyk':
        q=(d-3.5)/1.5; k=p[0]+p[1]*q+p[2]*q*q; a=np.expm1(p[3])
    else:
        k=p[0]*(float(name[5:])-d); a=np.expm1(p[1])
    pwr=2 if name=='cubic' else 1
    return logexact(u0,t,k,a,pwr)

def fit(name,dat,ds):
    start,bnds=model_meta(name,ds)
    if not start:return dict(p=np.array([]),status='FITTED_NO_PARAMS',rank=0,condition=1.,boundary=False)
    if len(dat['u'])<len(start):return dict(p=None,status='NON_ESTIMABLE_UNDERDETERMINED',rank=0,condition=None,boundary=None)
    def residual(p):
        try:
            r=predict(name,np.asarray(p),dat,ds)-np.log(dat['u'])
            if np.isfinite(r).all():return r
        except (ValueError,FloatingPointError,OverflowError):pass
        return np.ones(len(dat['u']))*1e5
    starts=[np.array(start,float)]
    # fixed additional starting points for free parameter references (not selected on held).
    if name in ('free','cubic','exp'):
        starts += [np.array([r]+start[1:],float) for r in (2.,6.)]
    sols=[]
    for x in starts:
        try:
            z=least_squares(residual,x,bounds=bnds,max_nfev=220,xtol=1e-9,ftol=1e-9,gtol=1e-9)
            if z.success and np.isfinite(z.x).all():sols.append(z)
        except (ValueError,RuntimeError,FloatingPointError,OverflowError):pass
    if not sols:return dict(p=None,status='NON_ESTIMABLE_OPTIMIZER',rank=None,condition=None,boundary=None)
    z=min(sols,key=lambda q:q.cost); J=z.jac
    # condition relative to normalized declared parameter widths (as protocol).
    normJ=J*(np.asarray(bnds[1])-np.asarray(bnds[0]))[None,:]
    sv=np.linalg.svd(normJ,compute_uv=False)
    rank=int(np.sum(sv>1e-8*sv[0])) if len(sv) and sv[0]>0 else 0
    cond=float(sv[0]/sv[-1]) if len(sv) and sv[-1]>0 else None
    b=bool(np.min((z.x-np.array(bnds[0]))/(np.array(bnds[1])-np.array(bnds[0])))<1e-6 or np.min((np.array(bnds[1])-z.x)/(np.array(bnds[1])-np.array(bnds[0])))<1e-6)
    status='FITTED_IDENTIFIABLE' if rank==len(start) and cond is not None and cond<=1e8 and not b else 'FITTED_DESCRIPTIVE_BOUNDARY_OR_RANK'
    return dict(p=z.x,status=status,rank=rank,condition=cond,boundary=b)

def info(name,f,ds):
    v=f['p']; out={k:x for k,x in f.items() if k!='p'};out['params_internal']=v.tolist() if v is not None else None
    if v is None:return out
    p=v
    if name in ('free','cubic','exp'):
        out.update(R=float(p[0]),s=float(p[1]))
        out['a']=float(np.expm1(p[2])) if name!='exp' else 0.
    elif name=='marginalD':out['a_D']={str(d):float(np.expm1(x)) for d,x in zip(ds,p)}
    elif name=='powerD':out['k_D']={str(d):float(x) for d,x in zip(ds,p)}
    elif name=='logpower':out['p']=float(p[0])
    elif name=='marginal_signed':out['signed_internal']=float(p[0])
    elif name=='fixed4_aD':out.update(R=4.,s=float(p[0]),a_D={str(d):float(np.expm1(x)) for d,x in zip(ds,p[1:])})
    elif name=='polyk':out['k_polynomial']=p[:3].tolist();out['a']=float(np.expm1(p[3]))
    elif name.startswith('fixed'):out.update(R=float(name[5:]),s=float(p[0]),a=float(np.expm1(p[1])))
    return out

def score(name,f,dat,ds):
    if f['p'] is None or not len(dat['u']):return None
    p=predict(name,f['p'],dat,ds); y=np.log(dat['u'])
    if not np.isfinite(p).all():return None
    r=p-y
    return dict(MAE_log=float(np.mean(abs(r))),RMSE_log=float(np.sqrt(np.mean(r*r))),mean_relative_abs=float(np.mean(abs(np.expm1(r)))),
      bias_log_by_D={str(int(d)):float(np.mean(r[dat['D']==d])) for d in np.unique(dat['D'])},
      predictions=[dict(D=int(d),L=int(L),true=float(u),pred=float(np.exp(q))) for d,L,u,q in zip(dat['D'],dat['L'],dat['u'],p)])

def cohort(keys,obs,ds,models,cal=True):
    sizes_dev={d:[EXPECTED[d][1]] for d in ds}
    sizes_cal={d:[EXPECTED[d][2]] for d in ds}
    sizes_held={d:[EXPECTED[d][3]] for d in ds}
    sizes_final={d:EXPECTED[d][1:3] for d in ds}
    a=data(keys,obs,sizes_dev);b=data(keys,obs,sizes_cal)
    c=data(keys,obs,sizes_final);q=data(keys,obs,sizes_held)
    out={}
    for m in models:
        f=fit(m,c,ds);a2=info(m,f,ds)
        a2['DEV_CAL_fit_score']=score(m,f,c,ds);a2['HELD']=score(m,f,q,ds)
        if cal:
            f0=fit(m,a,ds)
            a2['DEV_fit']=info(m,f0,ds);a2['CAL']=score(m,f0,b,ds)
        out[m]=a2
    return out

def summary_ci(x):
    return np.percentile(np.asarray(x,float),[2.5,97.5]).tolist() if len(x)>=80 else None

def bootstrap(cells,keys,ds,models,base,seed):
    rng=np.random.default_rng(seed)
    losses={m:[] for m in models}; diffs={m:[] for m in models if m!=base}
    Rs=[]; aa=[]; counts=0
    for b in range(BOOT):
        obs={}
        for k in keys:
            c=cells[k]
            take=[c[i] for i in rng.integers(len(c),size=len(c))]
            v,status=cell_measure(k,take)
            if v is None:break
            obs[k]=v
        if len(obs)!=len(keys):continue
        res=cohort(keys,obs,ds,models,cal=False);counts+=1
        for m in models:
            if res[m]['HELD'] is not None:
                losses[m].append(res[m]['HELD']['MAE_log'])
            if m!=base and res[m]['HELD'] is not None and res[base]['HELD'] is not None:
                diffs[m].append(res[m]['HELD']['MAE_log']-res[base]['HELD']['MAE_log'])
        if 'free' in res and res['free'].get('R') is not None:Rs.append(res['free']['R'])
        if 'marginalD' in res and len(ds)==1 and res['marginalD'].get('a_D'):aa.append(res['marginalD']['a_D'][str(ds[0])])
    return dict(n_requested=BOOT,n_valid_cell_draw=counts,
        model_MAE95={m:dict(n=len(v),ci=summary_ci(v)) for m,v in losses.items()},
        gain95_vs_base={m:dict(n=len(v),ci=summary_ci(v)) for m,v in diffs.items()},
        R95=dict(n=len(Rs),ci=summary_ci(Rs)),a95=dict(n=len(aa),ci=summary_ci(aa)))

def gates(result,boot,base,model_list,mode):
    bb=result[base]['HELD'];err=bb['MAE_log'] if bb else None
    g={'support_complete':True}
    g['all_losses_available']=err is not None and all(result[m]['HELD'] is not None for m in model_list)
    for m in model_list:
        x=result[m]['HELD']
        ci=boot['gain95_vs_base'][m]['ci']
        g['beat_'+m+'_10pct_and_CI']=bool(err is not None and x and err<=.9*x['MAE_log'] and ci and ci[0]>0)
    if mode=='D4':
        ci=boot['a95']['ci']
        g['a_identifiable_positive']=bool(result[base]['status']=='FITTED_IDENTIFIABLE' and ci and ci[0]>0)
    else:
        c=boot['R95']['ci'];fr=result['free']
        g['R_identifiable_and_CI_4_excludes_235']=bool(fr['status']=='FITTED_IDENTIFIABLE' and c and c[0]<=4<=c[1] and all(not c[0]<=r<=c[1] for r in [2,3,5]))
    g['passed']=all(g.values())
    return g

def run(path,aggpath,out):
    ph=protocol_hash(); raw=load_csv(path); cells,acells,meta=adapt(raw,load_csv(aggpath))
    measure={}; qc=[]
    for k,cs in sorted(cells.items()):
        v,s=cell_measure(k,cs);nq=sum(x['qualified'] for x in cs);a=acells[k]
        if v is not None and a['g4'] is not None:assert math.isclose(v,a['g4'],rel_tol=1e-10,abs_tol=1e-12),(k,v,a)
        if not a['qualified']:s='REFUSED_A_CELL_GATE'
        elif nq<3:s='REFUSED_TOO_FEW_QUALIFIED_CHAINS'
        elif len(cs)!=a['n_chains']:s='REFUSED_CHAIN_COVERAGE'
        qc.append(dict(regime=k[0],D=k[1],L=k[2],n=len(cs),qual=nq,u=v,status=s,qualified_A=a['qualified']))
        if v is not None and s=='POOLED_MOMENTS':measure[k]=v
    report=dict(scope='Independently simulated model data only, no universal claim',protocol_sha256=ph,source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),source_aggregate_sha256=hashlib.sha256(aggpath.read_bytes()).hexdigest(),adapter=meta,cell_qualification=qc,regimes={})
    for i,reg in enumerate(REGIMES):
        rr={}
        for j,(mode,ds,models,base) in enumerate([('D4',[4],FOUR,'marginalD'),('cross_D',[2,3,4,5],CROSS,'fixed4')]):
            keys=[(reg,d,L) for d in ds for L in EXPECTED[d]]
            missing=[k for k in keys if k not in measure]
            if missing:
                rr[mode]=dict(status='NON_ESTIMABLE_SUPPORT',missing=missing,gates={'support_complete':False,'passed':False})
                continue
            res=cohort(keys,measure,ds,models)
            boot=bootstrap(cells,keys,ds,models,base,990650+10*i+j)
            comps=[m for m in models if m!=base] if mode=='cross_D' else ['constant','powerD','logpower']
            # shared R=4 variant can only be established distinct if it improves all competitors incl free.
            gate=gates(res,boot,base,comps,mode)
            rr[mode]=dict(status='EVALUATED_CONDITIONAL',models=res,bootstrap=boot,gates=gate)
            print(reg,mode,'R',res.get('free',{}).get('R'), 'held', {m:res[m]['HELD']['MAE_log'] if res[m]['HELD'] else None for m in models},'pass',gate['passed'],flush=True)
        report['regimes'][str(reg)]=rr
    out.write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+'\n')

def analytic():
    t=np.array([0.,.1,.5,1.,5.]); u0=np.full_like(t,.8)
    p=logexact(u0,t,np.zeros_like(t),.6)
    assert np.max(abs(np.exp(p)-.8/(1+.6*.8*t)))<1e-14
    alias=[]
    for s in [.125,.25,.5,1.,2.,4.]:
        alias.append(logexact(u0,t,s*((4+.5/s)-4),.6))
    assert max(float(np.max(abs(a-alias[0]))) for a in alias)<1e-14
    return {'marginal_max_error':float(np.max(abs(np.exp(p)-.8/(1+.6*.8*t)))), 'fixed_D_R_shift_alias_max_error':max(float(np.max(abs(a-alias[0]))) for a in alias)}
if __name__=='__main__':
    if len(sys.argv)==2 and sys.argv[1]=='--analytic':
        print(json.dumps(analytic(),indent=2,sort_keys=True))
    else:run(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]))
