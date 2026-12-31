"""S99-B frozen model functions reused without numerical changes; EXPECTED provided by S100 sealed plan."""
import math
import numpy as np
from scipy.optimize import least_squares
EXPECTED={}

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
