"""S100-B independent finite-size hypothesis competition. All inputs are synthetic model simulations."""
from pathlib import Path
import csv,math,json,hashlib,sys
import numpy as np
from scipy.optimize import minimize_scalar
import flow_core as core

HERE=Path(__file__).resolve().parent
MODELS=['constant','power','logpower','marginal','marginal_signed','plateau_L1','plateau_L2','plateau_log']
SHARED=['fixed2','fixed3','fixed4','fixed5','free','exp','cubic','polyk','fixed4_aD']
BASES=['constant','power','logpower','marginal','plateau_L1','plateau_L2','plateau_log']
EXPS=[0,2,3,4,5]
BOOT=100
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def csvrows(p):
    with open(p,newline='') as f:return list(csv.DictReader(f))
def fl(x):
    try:
        a=float(x);return a if math.isfinite(a) else None
    except (TypeError,ValueError):return None
def truth(x):return str(x).strip().lower() in ('1','true','yes','qualified','pass','ok','1.0')
def pkey(r):return (float(r['beta_ratio']),int(r['D']),int(r['L']))
def verify_plan(plan,old_plan):
    old=csvrows(old_plan);p=csvrows(plan)
    old_pairs={(int(r['D']),int(r['L'])) for r in old}; oldseeds={int(r['seed']) for r in old}
    seeds=[int(r['seed']) for r in p]
    assert len(seeds)==len(set(seeds)) and not set(seeds)&oldseeds
    assert not old_pairs&{(int(r['D']),int(r['L'])) for r in p}
    expected={}
    for reg in sorted({float(r['beta_ratio']) for r in p}):
        dmap={}
        for d in (2,3,4,5):
            r=[x for x in p if float(x['beta_ratio'])==reg and int(x['D'])==d]
            ls=sorted({int(x['L']) for x in r})
            assert len(ls)==4,(reg,d,ls)
            for l,spl in zip(ls,['DEV','DEV','CAL','HELD']):
                rc=[x for x in r if int(x['L'])==l]
                assert len(rc)>=4 and len({x['chain'] for x in rc})==len(rc)
                assert {x['split'] for x in rc}=={spl}
            dmap[d]=ls
        expected[reg]=dmap
    return p,expected
def load(plan,summary,agg):
    all_rows=csvrows(summary);acsv=csvrows(agg)
    pids={(pkey(r),r['chain']):r for r in plan}
    got={}
    for r in all_rows:
        k=(pkey(r),r['chain']);assert k not in got and k in pids
        assert r['split']==pids[k]['split'] and r['seed']==pids[k]['seed']
        got[k]=r
    assert set(got)==set(pids)
    cells={}
    for (k,c),r in got.items(): cells.setdefault(k,[]).append(r)
    cells={k:sorted(v,key=lambda r:r['chain']) for k,v in cells.items()}
    ag={}
    for r in acsv:
        k=pkey(r); assert k not in ag
        ag[k]=r
    assert set(ag)==set(cells)
    return cells,ag
def moments(k,rs):
    _,d,L=k;w=np.asarray([float(r['n']) for r in rs])
    if len(rs)<4 or not np.isfinite(w).all() or np.any(w<=0):return dict(U=None,Z=None,g4=None)
    a=np.array([[float(r[f]) for f in ('m2_mean','m4_mean','sk_mean')] for r in rs])
    m2,m4,sk=np.average(a,axis=0,weights=w)
    U=float(1-m4/(3*m2*m2)) if m2>0 else None
    Z=float(math.sqrt(L**d*m2/sk-1)/(2*math.sin(math.pi/L)*L)) if sk>0 and L**d*m2/sk>1 else None
    g4=3*U*Z**(-d) if U is not None and Z is not None else None
    out=dict(U=U,Z=Z,g4=float(g4) if g4 is not None else None)
    for r in EXPS:out['r'+str(r)]=3*U*Z**(-r) if U is not None and Z is not None else None
    return out
def positive(x):return x is not None and np.isfinite(x) and x>0
def qualify(cells,ag):
    qual={};ob={};qc=[]
    for k,rs in sorted(cells.items()):
        a=ag[k];o=moments(k,rs);ob[k]=o
        for x,lab in [('U','binder'),('Z','xi_over_L'),('g4','g4')]:
            ref=fl(a.get(lab));v=o[x]
            assert (v is None)==(ref is None),(k,x,v,ref)
            if v is not None:assert math.isclose(v,ref,rel_tol=1e-10,abs_tol=1e-11),(k,x,v,ref)
        ess=[fl(r.get(f)) for r in rs for f in ['ess_E','ess_m2','ess_S']]
        rh=[fl(a.get(f)) for f in ['rhat_E','rhat_m2','rhat_S']]
        n=int(a['n_chains'])
        conv=n==len(rs) and len(rs)>=4 and all(x is not None and x>=30 for x in ess) and all(x is not None and x<=1.1 for x in rh)
        Uok=conv and positive(o['U']) and positive(fl(a.get('binder_ci_lo')))
        Zok=conv and positive(o['Z']) and positive(fl(a.get('xi_over_L_ci_lo')))
        Gok=conv and truth(a.get('qualified')) and positive(o['g4']) and positive(fl(a.get('g4_ci_lo')))
        qual[k]={'U':Uok,'Z':Zok,'g4':Gok,**{'r'+str(r):Uok and Zok and positive(o['r'+str(r)]) for r in EXPS}}
        qc.append(dict(regime=k[0],D=k[1],L=k[2],split=a['split'],n_chains=len(rs),convergence=bool(conv),qualified_A=truth(a.get('qualified')),minimum_ess=min(x for x in ess if x is not None),rhat_max=max(x for x in rh if x is not None),U_IC=[fl(a.get('binder_ci_lo')),fl(a.get('binder_ci_hi'))],Z_IC=[fl(a.get('xi_over_L_ci_lo')),fl(a.get('xi_over_L_ci_hi'))],g4_IC=[fl(a.get('g4_ci_lo')),fl(a.get('g4_ci_hi'))],observations=o,qualified=qual[k]))
    return qual,ob,qc
def zpredict(model,p,ls,L0,y0,ellmax):
    ell=np.log(np.asarray(ls,float)/L0);z0=math.log(y0)
    if model=='constant':return np.full_like(ell,z0)
    if model=='power':return z0+p*ell
    if model=='logpower':return z0+p*np.log(np.log(ls)/math.log(L0))
    if model in ('marginal','marginal_signed'):
        a=(p/(y0*ellmax) if p<0 else math.expm1(p))
        return z0-np.log1p(a*y0*ell)
    if model=='plateau_L1':w=np.exp(-ell)
    elif model=='plateau_L2':w=np.exp(-2*ell)
    else:w=math.log(L0)/np.log(ls)
    return z0+np.log(np.exp(p)*(1-w)+w)
def fit1(model,ls,ys,L0,y0,last):
    ellmax=math.log(last/L0);ls=np.asarray(ls,float);ys=np.asarray(ys,float)
    if model=='constant':return 0.,False
    if model in ('power','logpower'):
        x=np.log(ls/L0) if model=='power' else np.log(np.log(ls)/math.log(L0))
        p=float(np.clip(np.dot(x,np.log(ys/y0))/np.dot(x,x),-8,8))
        return p,abs(p)>=8-1e-7
    if model.startswith('marginal'):
        lo=0. if model=='marginal' else -.95;hi=math.log1p(1e4)
    else:lo,hi=-10.,10.
    def loss(p):
        rr=zpredict(model,p,ls,L0,y0,ellmax)-np.log(ys)
        return float(np.dot(rr,rr)) if np.isfinite(rr).all() else math.inf
    z=minimize_scalar(loss,bounds=(lo,hi),method='bounded',options={'xatol':1e-10,'maxiter':100})
    p=min([float(z.x),lo,hi],key=loss)
    return p,abs(p-lo)<1e-7 or abs(p-hi)<1e-7
def fit_score(models,ls,obs,cal=True):
    ls=np.asarray(ls,float);obs=np.asarray(obs,float);L0,y0=ls[0],obs[0];ellmax=math.log(ls[-1]/L0)
    out={}
    for name in models:
        p,b=fit1(name,ls[1:3],obs[1:3],L0,y0,ls[-1])
        fitlog=zpredict(name,p,ls,L0,y0,ellmax)
        err=float(abs(fitlog[-1]-math.log(obs[-1])))
        d=dict(p_internal=p,boundary=bool(b),loss_held=err,RMSE_log=err,pred_held=float(math.exp(fitlog[-1])),held_true=float(obs[-1]),logresid_held=float(fitlog[-1]-math.log(obs[-1])))
        if name in ('marginal','marginal_signed'):d['a']=float(p/(y0*ellmax) if p<0 else math.expm1(p))
        if cal:
            p0,b0=fit1(name,ls[1:2],obs[1:2],L0,y0,ls[-1])
            d['DEV_p_internal']=p0;d['DEV_boundary']=bool(b0)
            d['CAL_pred']=float(np.exp(zpredict(name,p0,np.array([ls[2]]),L0,y0,ellmax)[0]))
            d['CAL_loss']=float(abs(math.log(d['CAL_pred']/obs[2])))
        out[name]=d
    return out
def shared(reg,ex,obs,cal=True):
    ds=[2,3,4,5];ks=[(reg,d,l) for d in ds for l in ex[d]]
    core.EXPECTED=ex
    obs1={k:obs[k]['g4'] for k in ks}
    sdev={d:ex[d][1:2] for d in ds};scal={d:ex[d][2:3] for d in ds};sf={d:ex[d][1:3] for d in ds};sh={d:ex[d][3:] for d in ds}
    a,b,c,q=[core.data(ks,obs1,s) for s in (sdev,scal,sf,sh)]
    res={}
    for m in SHARED:
        f=core.fit(m,c,ds);r=core.info(m,f,ds);h=core.score(m,f,q,ds)
        r['loss_held']=h['MAE_log'] if h else None;r['HELD']=h
        if cal:
            f0=core.fit(m,a,ds);r['CAL']=core.score(m,f0,b,ds)
        res[m]=r
    for name in BASES:
        by={str(d):fit_score([name],ex[d],[obs1[(reg,d,l)] for l in ex[d]],cal)[name] for d in ds}
        res['D_specific_'+name]=dict(loss_held=float(np.mean([x['loss_held'] for x in by.values()])),by_D=by)
    return res
def terms(ex,d,reg,obs):
    a=obs[(reg,d,ex[d][0])];b=obs[(reg,d,ex[d][-1])]
    if not all(positive(v[x]) for v in (a,b) for x in ('U','Z','g4')):return None
    A=math.log(b['U']/a['U']);B=-d*math.log(b['Z']/a['Z']);G=math.log(b['g4']/a['g4'])
    assert abs(A+B-G)<1e-10
    return dict(log_U_change=A,minus_D_log_Z_change=B,log_g4_change=G,abs_term_U=abs(A),abs_term_Z=abs(B),cancellation=bool(A*B<0),identity_residual=A+B-G)
def ci(x):
    return np.percentile(np.asarray(x,float),[2.5,97.5]).tolist() if len(x)>=80 else None
def gain_stats(x):
    return {k:dict(n=len(v),ci=ci(v)) for k,v in x.items()}
def qualified_path(reg,ds,ex,qual,metric):
    return all(qual[(reg,d,L)][metric] for d in ds for L in ex[d])
def uni_path(reg,d,metric,ex,obs):
    vs=[obs[(reg,d,L)][metric] for L in ex[d]]
    return fit_score(MODELS,ex[d],vs) if all(positive(x) for x in vs) else None
def run(planpath,summary,aggpath,old,out):
    protocol=sha(HERE/'PROTOCOL.md')
    assert protocol==(HERE/'PRE_EXECUTION.sha256').read_text().split()[0]
    plan,expected=verify_plan(planpath,old);cells,ag=load(plan,summary,aggpath)
    qual,obs,qc=qualify(cells,ag)
    report=dict(protocol_sha256=protocol,input_sha256={n:sha(p) for n,p in [('plan',planpath),('summary',summary),('aggregate',aggpath),('old_plan',old)]},n_chains=sum(map(len,cells.values())),cell_qualification=qc,expected=expected,regimes={})
    for ii,(reg,ex) in enumerate(expected.items()):
        ud={};term_nom={};shared_nom=None
        keys=[k for k in cells if k[0]==reg]
        for d in (2,3,4,5):
            metrics=['g4','U','Z']+(['r'+str(r) for r in EXPS] if d==4 else [])
            for metric in metrics:
                tag=f'{d}:{metric}'
                if not qualified_path(reg,[d],ex,qual,metric):ud[tag]=dict(status='NON_ESTIMABLE_SUPPORT');continue
                res=uni_path(reg,d,metric,ex,obs)
                if res is None:ud[tag]=dict(status='NON_ESTIMABLE_VALUE');continue
                ud[tag]=dict(status='EVALUATED_CONDITIONAL',models=res)
            if all(qual[(reg,d,l)]['U'] and qual[(reg,d,l)]['Z'] for l in [ex[d][0],ex[d][-1]]):
                term_nom[str(d)]=terms(ex,d,reg,obs)
            else:term_nom[str(d)]=None
        if qualified_path(reg,[2,3,4,5],ex,qual,'g4'):
            shared_nom=shared(reg,ex,obs)
        valid_uni={k:v for k,v in ud.items() if v['status']=='EVALUATED_CONDITIONAL'}
        ub={k:dict(gain={m:[] for m in MODELS if m!='marginal'}, a=[],valid=0,loss={m:[] for m in MODELS}) for k in valid_uni}
        tb={d:{x:[] for x in ['log_U_change','minus_D_log_Z_change','log_g4_change']} for d,v in term_nom.items() if v is not None}
        sb={m:[] for m in shared_nom if m!='fixed4'} if shared_nom else None;Rdraw=[];sharedvalid=0;sharedidentcount=0
        rng=np.random.default_rng(1000650+ii)
        for i in range(BOOT):
            draw={}
            for k in keys:
                rs=cells[k];rr=[rs[j] for j in rng.integers(len(rs),size=len(rs))]
                draw[k]=moments(k,rr)
            for tag,b in ub.items():
                d,metric=tag.split(':',1);d=int(d)
                vals=[draw[(reg,d,l)][metric] for l in ex[d]]
                if not all(positive(v) for v in vals):continue
                res=fit_score(MODELS,ex[d],vals,False);b['valid']+=1
                b['a'].append(res['marginal']['a'])
                for m in MODELS:
                    b['loss'][m].append(res[m]['loss_held'])
                    if m!='marginal':b['gain'][m].append(res[m]['loss_held']-res['marginal']['loss_held'])
            for d,b in tb.items():
                v=terms(ex,int(d),reg,draw)
                if v is not None:
                    for x in b:b[x].append(v[x])
            if sb is not None and all(positive(draw[k]['g4']) for k in keys):
                sr=shared(reg,ex,draw,False);sharedvalid+=1
                if sr['free']['status']=='FITTED_IDENTIFIABLE':sharedidentcount+=1
                if sr['free'].get('R') is not None:Rdraw.append(sr['free']['R'])
                for m in sb:
                    if sr[m]['loss_held'] is not None and sr['fixed4']['loss_held'] is not None:sb[m].append(sr[m]['loss_held']-sr['fixed4']['loss_held'])
            if (i+1)%20==0:print(reg,'bootstrap',i+1,'/100',flush=True)
        for tag,b in ub.items():
            z=ud[tag];z['bootstrap']=dict(valid=b['valid'],a95=dict(n=len(b['a']),ci=ci(b['a'])),gain95=gain_stats(b['gain']),loss95=gain_stats(b['loss']))
            m=z['models']['marginal']; gates={'positive_a':bool(m['a']>0 and not m['boundary'] and ci(b['a']) and ci(b['a'])[0]>0)}
            for name in BASES:
                if name=='marginal':continue
                c=ci(b['gain'][name]);v=z['models'][name]['loss_held'];gates['beat_'+name]=bool(m['loss_held']<=.9*v and c and c[0]>0)
            gates['passed']=all(gates.values());z['gates']=gates
            # fractional gain of marginal vs own constant, explicit zero denominator refusal
            base=z['models']['constant']['loss_held'];z['normalized_gain_vs_constant']=1-m['loss_held']/base if base>1e-12 else None
        sharedout=dict(status='NON_ESTIMABLE_SUPPORT') if shared_nom is None else dict(status='EVALUATED_CONDITIONAL',models=shared_nom,bootstrap=dict(valid=sharedvalid,free_identifiable_count=sharedidentcount,R95=dict(n=len(Rdraw),ci=ci(Rdraw)),gain95=gain_stats(sb)))
        if shared_nom:
            ic=ci(Rdraw);sref=shared_nom['fixed4']['loss_held'];g={'R_free_qualified':bool(shared_nom['free']['status']=='FITTED_IDENTIFIABLE' and ic and ic[0]<=4<=ic[1] and all(not ic[0]<=x<=ic[1] for x in (2,3,5))), 'R4_identifiable':shared_nom['fixed4']['status']=='FITTED_IDENTIFIABLE'}
            for m,vals in sb.items():
                c=ci(vals);v=shared_nom[m]['loss_held'];g['beat_'+m]=bool(sref is not None and v is not None and sref<=.9*v and c and c[0]>0)
            g['passed']=all(g.values());sharedout['gates']=g
        tout={d:None if v is None else dict(nominal=v,bootstrap=gain_stats(tb[d])) for d,v in term_nom.items()}
        report['regimes'][str(reg)]=dict(univariate=ud,shared_flow=sharedout,coupling_decomposition=tout,primary_D4_g4_status=ud['4:g4']['status'],primary_D4_g4_passed=ud['4:g4'].get('gates',{}).get('passed',False),state_comparability='NOT_ESTABLISHED: EQ_BETA_RATIO_NEQ_MATCHED_RG_STATE')
    out.write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+'\n')
def analytic():
    L=np.array([4.,6.,8.,10.]);U=np.array([.48,.47,.465,.46]);Z=np.array([.6,.62,.64,.65]);y=3*U*Z**(-4)
    err=abs(math.log(y[-1]/y[0])-(math.log(U[-1]/U[0])-4*math.log(Z[-1]/Z[0])))
    u=.7/(1+.4*.7*np.log(L/L[0]));r=fit_score(MODELS,L,u)
    assert err<1e-14 and abs(r['marginal']['a']-.4)<1e-7 and r['marginal']['loss_held']<1e-8
    return dict(decomposition_abs_error=err,exact_marginal=audit_fit(r))
def audit_fit(r):return dict(a=r['marginal']['a'],held_loss=r['marginal']['loss_held'])
if __name__=='__main__':
    if len(sys.argv)==2 and sys.argv[1]=='--analytic':print(json.dumps(analytic(),sort_keys=True,indent=2))
    else:run(*(Path(x) for x in sys.argv[1:]))
