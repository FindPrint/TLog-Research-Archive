"""Independent S82-A read-only audit: alternative analytic flow and recomputed statistics."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import hashlib
import json
import math
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar

ROOT=Path(__file__).resolve().parent
N=0

def ok(condition,label):
    global N
    if not bool(condition): raise AssertionError(label)
    N+=1

def close(a,b,label,tol=2e-10):
    ok(np.allclose(a,b,atol=tol,rtol=tol),label)

def read(p): return json.loads((ROOT/p).read_text())

def manifest(p):
    for line in (ROOT/p).read_text().splitlines():
        h,f=line.split(maxsplit=1); ok(hashlib.sha256((ROOT/f.strip('* ')).read_bytes()).hexdigest()==h,f)


def independent_log(x,u,D,p):
    c,dc,a=p;k=c*(dc-D); x=np.asarray(x); s=np.exp(k*x)
    if abs(k)<1e-12: return np.log(u/(1+a*u*x))
    # Different algebra from closed() (u0*exp / [1+a*u0*expm1/k]).
    return np.log(u*s/(1+a*u*np.expm1(k*x)/k))


def interval(values):
    i=math.ceil(.95*(len(values)+1))-1
    return sorted(values)[i]


def calc_summary(rows):
    return dict(n=len(rows),D_MAE=np.mean([abs(r['D_hat']-r['D']) for r in rows]),coverage=np.mean([r['covered'] for r in rows]),admissibility=np.mean([r['admissible'] for r in rows]),prediction_qualified=np.mean([r['prediction_qualified'] for r in rows]),within_D=np.mean([r['within_D'] for r in rows]),within_u0=np.mean([r['within_u0'] for r in rows]),within_strict_D_interval=np.mean([r['admissible_strict_D_interval'] for r in rows]),forward_MAE={m:np.mean([r['forward_scores'][m] for r in rows]) for m in rows[0]['forward_scores']},future_MAE={m:np.mean([r[m] for r in rows]) for m in ['future_mae','future_mae_local_linear','future_mae_constant']})


def compare(v,seed):
    v=np.asarray(v); rng=np.random.default_rng(seed); n=len(v)
    b=rng.integers(n,size=(10000,n)); means=v[b].mean(axis=1)
    signs=rng.choice([-1.,1.],size=(19999,n)); null=(signs*v).mean(axis=1)
    return v.mean(),np.quantile(means,[.025,.975]),(1+np.count_nonzero(null>=v.mean()))/20000


def audit():
    manifest('PRE_DEV.sha256');manifest('PRE_HELD.sha256')
    dev=read('dev/dev_groups.json');cal=read('dev/cal_groups.json');fits=read('dev/fit.json');held=read('held/held_groups.json');rows=read('held/predictions.json');sm=read('held/summary.json'); data={r['group_id']:r for r in held}; truths={'F4':(.82,4,.40),'F335':(.77,3.35,.32)}
    ok(len(dev)==len(cal)==96,'train count');ok(len(data)==len(held)==len(rows)==528,'held count');ok(len({g['group_id'] for g in dev+cal+held})==720,'no overlap identifiers')
    for f,t in truths.items():
        z=fits[f]; vv=z['cal_predictions'];ok(len(vv)==48,'CAL count');cal_g={g['group_id']:g for g in cal if g['family']==f};
        residual=[];err=[]
        for v in vv:
            g=cal_g[v['group_id']]; pred=independent_log(g['ell'],g['u0_obs'],v['D_hat'],z['models']['free']['theta']); close(pred,v['prediction'],'CAL predictor'); resid=max(np.abs(pred[4:]-np.asarray(g['log_u_obs'])[4:]));close(resid,v['future_residual'],'CAL residual');residual.append(resid);err.append(abs(v['D_hat']-g['D']))
        close(interval(residual),z['radius_residual'],'CAL radius');close(interval(err),z['radius_D'],'CAL D radius')
        close(np.quantile(z['bootstrap_samples'],[.025,.975],axis=0),z['ci95'],'CI bootstrap')
        ok(len(z['bootstrap_samples'])+z['bootstrap_invalid']==199,'bootstrap count')
        for name,model in z['models'].items():
            ds=[g for g in dev if g['family']==f]; score=np.mean([np.mean(np.abs(independent_log(g['ell'],g['u0_obs'],g['D'],model['theta'])-g['log_u_obs'])) for g in ds]);close(score,z['dev_scores'][name],'DEV score')
    max_truth=0.; max_inverse=0.; truth_count=0
    for r in rows:
        g=data[r['group_id']];z=fits[r['fit_family']];f=g['family'];D=g['D'];y=np.asarray(g['log_u_obs']);x=np.asarray(g['ell']);u=g['u0_obs'];theta=z['models']['free']['theta']; dh=r['D_hat']
        ok(g['family']==r['family'] and g['D']==r['D'] and r['extra']==g['extra'],'matched group')
        close(np.exp(np.mean(g['log_anchor'])),u,'anchor')
        c,dc,a=truths.get(f,truths['F4'])
        def rhs(t,z):
            uu,v=z
            if f=='F_NULL':return [0,0]
            b=c*(dc-D)-a*uu
            if f=='F_CUBIC':b-=.85*uu*uu
            if f=='F_MULTI':b-=1.1*v
            return [b*uu,v*(.58-.55*v-.42*uu) if f=='F_MULTI' else 0]
        # Independent RK45 solving u directly rather than log(u).
        result=solve_ivp(rhs,[0,x[-1]],[g['u0_true'],g['v0_true']],rtol=1e-11,atol=1e-13,t_eval=x,method='RK45')
        raw=np.log(result.y[0]); err=max(abs(raw-np.asarray(g['log_u_true'])));max_truth=max(max_truth,float(err));truth_count+=1;ok(err<2e-8,'independent RK45')
        pred=independent_log(x,u,dh,theta);close(pred,r['prediction'],'held predictions');resid=max(abs(pred[4:]-y[4:]));close(resid,r['future_residual'],'held residual')
        def objective(q):return np.mean((independent_log(x[:4],u,q,theta)-y[:4])**2)
        inv=minimize_scalar(objective,bounds=(1.5,6.2),method='bounded',options={'xatol':1e-10});max_inverse=max(max_inverse,abs(inv.x-dh));ok(abs(inv.x-dh)<1e-6,'inverse')
        err=np.abs(pred[4:]-y[4:]);close(err.mean(),r['future_mae'],'future MAE')
        log0=np.log(u); k=np.dot(x[:4],y[:4]-log0)/np.dot(x[:4],x[:4]);close(np.mean(np.abs(log0+k*x[4:]-y[4:])),r['future_mae_local_linear'],'local MAE');close(np.mean(abs(log0-y[4:])),r['future_mae_constant'],'null MAE')
        for m,mod in z['models'].items():
            close(np.mean(abs(independent_log(x,u,D,mod['theta'])-y)),r['forward_scores'][m],'forward')
        rad=z['radius_D'];lo,hi=z['support_D'];lu,hu=z['support_u0'];within=lo<=dh<=hi;wu=lu<=u<=hu;qp=resid<=z['radius_residual'];strict=lo<=dh-rad and dh+rad<=hi
        ok(r['covered']==(abs(dh-D)<=rad) and r['within_D']==within and r['within_u0']==wu and r['prediction_qualified']==qp and r['interval_in_support']==strict,'qualification');ok(r['admissible']==(r['inverse_valid'] and within and wu and qp),'admissibility');ok(r['admissible_strict_D_interval']==(r['inverse_valid'] and strict),'strict support')
    for name,summary in sm['summary'].items():
        extra=name.endswith('_EXTRA');fam=name.removesuffix('_EXTRA');rs=[r for r in rows if r['family']==fam and r['extra']==extra]; cs=calc_summary(rs)
        for k,v in cs.items():
            if isinstance(v,dict):
                for key,num in v.items():close(num,summary[k][key],'aggregate '+name+' '+k+' '+key)
            else:close(v,summary[k],'aggregate '+name+' '+k)
    g1=[];g2=[];g3=[];g4=[];g5=[]; pp=[];cc=[]
    for i, f in enumerate(truths):
        z=fits[f];s=sm['summary'][f];rf=z['models']['free'];dc=rf['theta'][1];ic=z['ci95']; truth=truths[f][1]
        g1.append(abs(dc-truth)<=.12 and ic[0][1]<=truth<=ic[1][1] and ic[1][1]-ic[0][1]<=.35 and z['bootstrap_valid']/199>=.95 and rf['valid'])
        g2.append(s['D_MAE']<=.1 and s['coverage']>=.9 and s['admissibility']>=.8)
        cp=sm['comparisons'][f]; rival=cp['rival'];g=[r for r in rows if r['family']==f and not r['extra']];vals=[r['forward_scores'][rival]-r['forward_scores']['free'] for r in g];score,ci,p=compare(vals,830216+i);close(score,cp['gain'],'comparison');close(ci,cp['CI95'],'comparison CI');close(p,cp['p'],'p');pp.append(p);cc.append((score,ci,p));g5.append(sm['summary'][f+'_EXTRA']['within_strict_D_interval']==0)
    order=np.argsort(pp);adjusted=np.zeros(2);adjusted[order[0]]=min(2*pp[order[0]],1);adjusted[order[1]]=max(adjusted[order[0]],pp[order[1]])
    for j,(score,ci,p) in enumerate(cc):
        f=list(truths)[j];close(adjusted[j],sm['comparisons'][f]['p_holm'],'Holm');g3.append(score>=.02 and ci[0]>0 and adjusted[j]<=.05)
    for f in ['F_CUBIC','F_MULTI','F_NULL']:g4.append(1-sm['summary'][f]['admissibility']>=.8)
    gates={'G1':all(g1),'G2':all(g2),'G3':all(g3),'G4':all(g4),'G5':all(g5),'G6':sm['details']['G6']['all_passed']};ok(gates==sm['gates'],'gates exact')
    return dict(pass_all=True,assertions=N,traces=truth_count,max_direct_ODE_error=max_truth,max_inverse_difference=max_inverse,gates=gates)

if __name__=='__main__':print(json.dumps(audit(),sort_keys=True,indent=2,allow_nan=False))
