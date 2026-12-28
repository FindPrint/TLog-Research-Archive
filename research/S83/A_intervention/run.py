"""S83-A: prospective controlled excitation and independent scale proxy (synthetic)."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import argparse,math,json,hashlib
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares,minimize_scalar
R=Path(__file__).resolve().parent
THETA=(.8,4.,.55); OTHER=(.66,4.4,.75)
MODES=['O','I','OP','IP'];NOM=['nominal_equilibrium','nominal_active'];STRESS=['frozen_hard','frozen_reset','cubic','multicoupling','new_contract','hidden_offset','common_offset'];FAM=NOM+STRESS
D_BOUNDS=(2.1,5.7);DEV_SUPPORT=(2.7,4.8)
SPLIT_GRIDS={'DEV':{6:[0,.22,.52,.90,1.38,1.90]},'CAL':{6:[0,.19,.49,.84,1.30,1.83],5:[0,.35,.78,1.30,1.83]},'HELD':{6:[0,.17,.45,.81,1.27,2.02],5:[0,.33,.71,1.27,2.02]}}

def dump(obj,p):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def read(p):return json.loads(Path(p).read_text())
def verify(p):
    for row in Path(p).read_text().splitlines():
        d,n=row.split(maxsplit=1);f=Path(p).parent/n.lstrip('* ')
        if hashlib.sha256(f.read_bytes()).hexdigest()!=d:raise ValueError('manifest mismatch '+str(f))

def closed(ell,u0,D,c,r,a):
    e=np.asarray(ell,float);k=c*(r-D);z=k*e
    if np.max(np.abs(z))>300:raise ValueError('numeric contract')
    q=np.zeros_like(z);np.divide(-np.expm1(-z),k,out=q,where=np.abs(k)>1e-12);q=np.where(np.abs(k)>1e-12,q,e)
    return -np.log(np.exp(-z)/u0+a*q)

def physical(family,D,u0,base,ell):
    th=OTHER if family=='new_contract' else THETA;c,r,a=th
    d=D+.45 if family in ['hidden_offset','common_offset'] else D
    if family in ['frozen_hard','frozen_reset']:
        z=base if family=='frozen_hard' else u0
        return np.full(len(ell),np.log(z))
    def rhs(t,x):
        u,v=np.exp(np.clip(x,-100,100));k=c*(r-d)-a*u
        if family=='cubic':k-=.65*u*u
        if family=='multicoupling':return [k-.9*v,.9*(.08-v)+.7*(u-base)]
        return [k,0.]
    sol=solve_ivp(rhs,[0,ell[-1]],np.log([u0,.08]),t_eval=ell,method='DOP853',rtol=1e-11,atol=1e-12)
    if not sol.success:raise RuntimeError(sol.message)
    return sol.y[0]

def base_value(f,D,rng):
    if f=='nominal_active':return float(rng.uniform(.11,1.80))
    c,r,a=OTHER if f=='new_contract' else THETA;d=D+.45 if f in ['hidden_offset','common_offset'] else D
    v=c*(r-d)
    if f=='cubic':b=(-a+np.sqrt(a*a+4*.65*v))/(2*.65)
    elif f=='multicoupling':b=(v-.9*.08)/a
    else:b=v/a
    if b<=0:raise ValueError('nonpositive equilibrium')
    return float(b)

def sample_mode(f,D,base,mode,split,rng):
    proxy=mode.endswith('P');n=5 if proxy else 6;ell=SPLIT_GRIDS[split][n];factor=[.65,1.35] if mode.startswith('I') else [1.,1.];paths=[]
    for s in factor:
        u0=base*s;y=physical(f,D,u0,base,ell);obs=y+rng.normal(0,.012,n)
        paths.append({'command_factor':s,'ell':ell,'u0_command_true':u0,'log_u_true':y.tolist(),'log_u_obs':obs.tolist()})
    dd=D+.45 if f=='common_offset' else D
    return {'paths':paths,'proxy_obs':(dd+rng.normal(0,.055,2)).tolist() if proxy else [],'budget':n*2+(2 if proxy else 0)}

def sample_group(f,D,i,split,rng):
    base=base_value(f,D,rng)
    return {'id':f'{split}_{f}_{D:g}_{i:02d}','D':D,'family':f,'base':base,'modes':{m:sample_mode(f,D,base,m,split,rng) for m in MODES}}

def generate(part):
    rng=np.random.default_rng({'DEV':831101,'CAL':831102,'HELD':831104}[part]);out=[]
    if part=='DEV':
        for D in [2.7,3.1,3.6,4.2,4.8]:
            for i in range(16):
                paths=[];ell=SPLIT_GRIDS['DEV'][6]
                for j in range(2):
                    u0=float(rng.uniform(.10,2.05));y=physical('nominal_active',D,u0,u0,ell)
                    paths.append({'ell':ell,'u0_command_true':u0,'log_u_true':y.tolist(),'log_u_obs':(y+rng.normal(0,.012,len(ell))).tolist()})
                out.append({'id':f'DEV_{D:g}_{i:02d}','D':D,'paths':paths})
    elif part=='CAL':
        for f in NOM:
            for D in [3.07,3.23,3.44,3.62,3.82]:
                for i in range(12):out.append(sample_group(f,D,i,part,rng))
    else:
        for f in FAM:
            ds=[2.85,3.05,3.2,3.35,3.45] if f in ['hidden_offset','common_offset'] else [2.95,3.15,3.4,3.58,3.78]
            for D in ds:
                for i in range(20):out.append(sample_group(f,D,i,part,rng))
    return out

def aliases():
    rng=np.random.default_rng(831105);out=[]
    for i in range(32):
        d=float(rng.uniform(3.,3.75));base=base_value('nominal_equilibrium',d,rng);m={k:sample_mode('nominal_equilibrium',d,base,k,'HELD',rng) for k in MODES}
        out.append({'id':f'ALIAS_{i:02d}','a_D':d,'b_D':d-.45,'nominal_modes':m,'bias_modes':m})
    return out

def check_paths(m):
    if len(m['paths'])!=2:raise ValueError('two independent acquisitions required')
    for p in m['paths']:
        x=np.asarray(p['ell'],float);y=np.asarray(p['log_u_obs'],float)
        if not (x.ndim==1 and x.shape==y.shape and len(x) in (5,6) and x[0]==0 and np.all(np.isfinite(x)) and np.all(np.diff(x)>0) and np.all(np.isfinite(y)) and np.max(abs(y))<100):raise ValueError('invalid measured path')
    if not all(np.isfinite(m['proxy_obs'])) or len(m['proxy_obs']) not in (0,2):raise ValueError('invalid proxy')
    budget=sum(len(p['ell']) for p in m['paths'])+len(m['proxy_obs'])
    if budget!=12 or m.get('budget')!=12:raise ValueError('budget mismatch')

def fit(groups):
    if len(groups)<6 or len({g['D'] for g in groups})<3:raise ValueError('NON_IDENTIFIABLE: need >=3 known D levels')
    paths=[(g['D'],p) for g in groups for p in g['paths']];D=np.array([x[0] for x in paths])[:,None];y=np.asarray([x[1]['log_u_obs'] for x in paths]);ell=np.asarray([x[1]['ell'] for x in paths]);u0=np.exp(y[:,:1])
    if not (np.all(np.isfinite(D)) and np.all(np.isfinite(y)) and np.all(np.diff(ell,axis=1)>0) and np.all(ell[:,0]==0)):raise ValueError('invalid data')
    def rez(theta):return ((closed(ell[:,1:],u0,D,*theta)-y[:,1:])/np.sqrt(10)).ravel()
    opt=least_squares(rez,[.75,3.7,.5],bounds=([.05,2,0],[3,6,3]),ftol=1e-11,xtol=1e-11,gtol=1e-11);s=np.linalg.svd(opt.jac,compute_uv=False);cond=float(s[0]/s[-1]) if s[-1]>0 else None
    return dict(theta=opt.x.tolist(),condition=cond,active_bounds=opt.active_mask.tolist(),valid=bool(opt.success and not np.any(opt.active_mask) and cond is not None and cond<=1e5),loss=float(np.sum(opt.fun**2)))

def predict(m,theta):
    check_paths(m);ps=m['paths'];x=[np.asarray(p['ell']) for p in ps];y=[np.asarray(p['log_u_obs']) for p in ps];u=[float(np.exp(z[0])) for z in y]
    def loss(D):return float(sum(np.mean((closed(t[1:-2],u0,D,*theta)-q[1:-2])**2) for t,u0,q in zip(x,u,y))/2)
    sol=minimize_scalar(loss,bounds=D_BOUNDS,method='bounded',options={'xatol':1e-11});d=float(sol.x);valid=bool(sol.success and min(d-D_BOUNDS[0],D_BOUNDS[1]-d)>1e-5)
    preds=[closed(t,u0,d,*theta) for t,u0 in zip(x,u)];future=np.concatenate([p[-2:]-q[-2:] for p,q in zip(preds,y)]);resid=float(np.max(np.abs(future)));k=float(sum(np.dot(t[1:-2],q[1:-2]-q[0]) for t,q in zip(x,y))/sum(np.dot(t[1:-2],t[1:-2]) for t in x));weak=float(theta[1]-k/theta[0]);proxy=float(np.mean(m['proxy_obs'])) if m['proxy_obs'] else None
    anchor=float(abs((y[1][0]-y[0][0])-math.log(ps[1]['command_factor']/ps[0]['command_factor'])));exc=float(max(abs(q[-1]-q[0]) for q in y));parts={'residual':resid/.05,'anchor':anchor/.04,'absence_excitation':min(100.,.06/max(1e-6,exc))}
    if proxy is not None:parts['proxy_discrepancy']=abs(d-proxy)/.10
    scope=bool(valid and DEV_SUPPORT[0]<=d<=DEV_SUPPORT[1] and all(.07<=q<=2.6 for q in u));return dict(D_hat=d,inverse_valid=valid,weak_D=weak,proxy_D=proxy,scope=scope,anchor=anchor,excitation=exc,score_parts=parts,score=max(parts.values()),simple_anchor_score=parts['anchor'],future_mae=float(np.mean(abs(future))),future_constant_mae=float(np.mean(np.abs(np.concatenate([q[-2:]-q[0] for q in y])))),log_u_predictions=[p.tolist() for p in preds])

def conform(v,p=.95):
    k=math.ceil((len(v)+1)*p)
    if k>len(v):raise ValueError('CAL insufficient')
    return float(np.sort(v)[k-1])

def qualify(row,rad):
    return {**row,'admitted':bool(row['scope'] and row['score']<=rad['global']),'anchor_admitted':bool(row['simple_anchor_score']<=rad['anchor']),'D_interval':[row['D_hat']-rad['D'],row['D_hat']+rad['D']]}

def dev(out):
    dd=generate('DEV');cc=generate('CAL');dump(dd,out/'dev_groups.json');dump(cc,out/'cal_groups.json');fit0=fit(dd);rng=np.random.default_rng(831103);bs=[];invalid=0
    strata=[[g for g in dd if g['D']==d] for d in sorted({g['D'] for g in dd})]
    for _ in range(199):
        f=fit([s[int(i)] for s in strata for i in rng.integers(len(s),size=len(s))])
        if f['valid']:bs.append(f['theta'])
        else:invalid+=1
    calrows=[];rad={}
    for mode in MODES:
        rr=[{'id':g['id'],'D':g['D'],'family':g['family'],'mode':mode,**predict(g['modes'][mode],fit0['theta'])} for g in cc];calrows+=rr;rad[mode]=dict(global_=conform([r['score'] for r in rr]),anchor=conform([r['simple_anchor_score'] for r in rr]),D=conform([abs(r['D_hat']-r['D']) for r in rr]));rad[mode]['global']=rad[mode].pop('global_')
    dump(dict(fit=fit0,bootstrap=bs,bootstrap_invalid=invalid,CI95=np.quantile(bs,[.025,.975],axis=0).tolist(),rad=rad,cal_predictions=calrows),out/'fit.json');print('DEV/CAL frozen, await authorization')

def compare(d,seed):
    v=np.asarray(d,float);n=len(v);rng=np.random.default_rng(831106+seed);ci=np.quantile(v[rng.integers(n,size=(5000,n))].mean(axis=1),[.025,.975]);sg=rng.choice([-1.,1.],size=(9999,n));p=(1+np.count_nonzero((sg@v)/n>=v.mean()-1e-15))/10000
    return dict(gain=float(v.mean()),CI95=ci.tolist(),p=float(p),n=n)

def holm(p):
    order=sorted(range(len(p)),key=lambda i:p[i]);q=[0.]*len(p);v=0.
    for i,k in enumerate(order):v=min(1,max(v,(len(p)-i)*p[k]));q[k]=v
    return q

def summarize(rows):
    errs=[abs(r['D_hat']-r['D']) for r in rows];adm=[e for r,e in zip(rows,errs) if r['admitted']];pr=[abs(r['proxy_D']-r['D']) for r in rows if r['proxy_D'] is not None];cov=[r['D_interval'][0]<=r['D']<=r['D_interval'][1] for r in rows]
    return dict(n=len(rows),admitted=sum(r['admitted'] for r in rows),admission=float(np.mean([r['admitted'] for r in rows])),anchor_admission=float(np.mean([r['anchor_admitted'] for r in rows])),D_MAE=float(np.mean(errs)),D_MAE_admitted=float(np.mean(adm)) if adm else None,D_interval_coverage=float(np.mean(cov)),D_interval_coverage_admitted=float(np.mean([c for r,c in zip(rows,cov) if r['admitted']])) if adm else None,admitted_error_gt_015=sum(e>.15 for e in adm),weak_D_MAE=float(np.mean([abs(r['weak_D']-r['D']) for r in rows])),proxy_D_MAE=float(np.mean(pr)) if pr else None,future_mae=float(np.mean([r['future_mae'] for r in rows])),future_constant_mae=float(np.mean([r['future_constant_mae'] for r in rows])),mean_excitation=float(np.mean([r['excitation'] for r in rows])))

def held(out,fitpath):
    z=read(fitpath);h=generate('HELD');al=aliases();dump(h,out/'held_groups.json');dump(al,out/'alias_groups.json');theta=z['fit']['theta'];rad=z['rad'];rows=[]
    for g in h:
        for mode in MODES:rows.append({'id':g['id'],'family':g['family'],'D':g['D'],'mode':mode,**qualify(predict(g['modes'][mode],theta),rad[mode])})
    aliasrows=[]
    for g in al:
        for mode in MODES:
            aa=qualify(predict(g['nominal_modes'][mode],theta),rad[mode]);bb=qualify(predict(g['bias_modes'][mode],theta),rad[mode]);aliasrows.append(dict(id=g['id'],mode=mode,a_D=g['a_D'],b_D=g['b_D'],a=aa,b=bb,exact=aa==bb))
    dump(rows,out/'predictions.json');dump(aliasrows,out/'alias_predictions.json')
    by={(f,m):[r for r in rows if r['family']==f and r['mode']==m] for f in FAM for m in MODES};stats={f:{m:summarize(by[(f,m)]) for m in MODES} for f in FAM};comparisons={}
    for i,f in enumerate(['frozen_hard','frozen_reset']):
        aa=by[(f,'O')];bb=by[(f,'I')];comparisons[f]=compare([int(a['admitted'])-int(b['admitted']) for a,b in zip(aa,bb)],i)
    comparisons['hidden_offset']=compare([int(a['admitted'])-int(b['admitted']) for a,b in zip(by[('hidden_offset','I')],by[('hidden_offset','IP')])],2)
    comparisons['reset_vs_anchor']=compare([int(r['anchor_admitted'])-int(r['admitted']) for r in by[('frozen_reset','I')]],3)
    for k,p in zip(comparisons,holm([v['p'] for v in comparisons.values()])):comparisons[k]['p_holm']=p
    f=z['fit'];ci=z['CI95'];g1=bool(abs(f['theta'][1]-4)<=.1 and ci[0][1]<=4<=ci[1][1] and ci[1][1]-ci[0][1]<=.30 and len(z['bootstrap'])/199>=.95 and f['valid'])
    g2=[bool(stats[n][m]['D_MAE']<=.12 and stats[n][m]['D_interval_coverage']>=.90 and stats[n][m]['admission']>=.85) for n in NOM for m in ['I','IP']]
    ret=stats['nominal_equilibrium']['I']['admission']>=stats['nominal_equilibrium']['O']['admission']-.10-1e-12
    def cp(k,margin):return comparisons[k]['gain']>=margin and comparisons[k]['CI95'][0]>0 and comparisons[k]['p_holm']<=.05
    g3=[bool(1-stats[n]['I']['admission']>=.80-1e-12 and cp(n,.50) and ret) for n in ['frozen_hard','frozen_reset']]
    g4=bool(1-stats['hidden_offset']['IP']['admission']>=.8-1e-12 and cp('hidden_offset',.5) and all(stats[n]['IP']['admission']>=.85 for n in NOM))
    g5=bool(cp('reset_vs_anchor',.40) and stats['nominal_equilibrium']['I']['admission']>=.85)
    g6={n:1-stats[n]['IP']['admission']>=.80-1e-12 for n in ['cubic','multicoupling','new_contract','common_offset']}
    ctrl=selftest();budget=all(g['modes'][m]['budget']==12 for g in h for m in MODES);aliasok=all(a['exact'] for a in aliasrows);g7=bool(ctrl['passed'] and budget and aliasok)
    gate=dict(G1=g1,G2=all(g2),G3=all(g3),G4=g4,G5=g5,G6=all(g6.values()),G7=g7)
    dump(dict(groups=len(h),mode_rows=len(rows),alias_pairs=len(al),alias_mode_checks=len(aliasrows),fit_reference=f['theta'][1],stats=stats,comparisons=comparisons,gates=gate,details={'G2':g2,'G3':g3,'G3_retention':ret,'G6':g6,'G7':ctrl,'G7_budget':budget,'G7_alias':aliasok}),out/'summary.json');print(json.dumps(gate))

def selftest():
    x=np.log([1,1.2,1.7,2.6,4,6]);c,r,a=THETA;u=.6;D=3.4;ck={}
    ck['translation']=bool(np.max(abs(closed(x,u,D,c,r,a)-closed(x,u,D+3,c,r+3,a)))<1e-13)
    e=r-a*u/c;ck['stationary']=bool(np.max(abs(closed(x,u,e,c,r,a)-np.log(u)))<1e-13)
    c2=1.2;r2=D+c*(r-D)/c2;ck['constant_D_alias']=bool(np.max(abs(closed(x,u,D,c,r,a)-closed(x,u,D,c2,r2,a)))<1e-13)
    ck['unit_conversion']=bool(np.max(abs(closed(x,10*u,D,c,r,a/10)-closed(x,u,D,c,r,a)-np.log(10)))<1e-12)
    ck['ODE']=bool(np.max(abs(physical('nominal_active',D,u,u,x.tolist())-closed(x,u,D,c,r,a)))<1e-9)
    m={'paths':[{'ell':x.tolist(),'log_u_obs':closed(x,u,D,c,r,a).tolist(),'command_factor':1.},{'ell':x.tolist(),'log_u_obs':closed(x,1.3*u,D,c,r,a).tolist(),'command_factor':1.3}],'proxy_obs':[],'budget':12};p=predict(m,THETA);mod=json.loads(json.dumps(m));mod['paths'][0]['log_u_obs'][-2:]=[10,-10];q=predict(mod,THETA);ck['suffix_no_leak']=bool(p['D_hat']==q['D_hat'] and p['future_mae']<1e-6 and q['future_mae']>3)
    # Exhaustive sign-flip sanity: d=[1,1] has 1 of 4 at least observed mean.
    ss=np.array([[-1,-1],[-1,1],[1,-1],[1,1]]);vv=np.array([1.,1.]);ck['signflip']=bool(np.sum((ss@vv)/2>=vv.mean())==1)
    ck['bad_input_refused']=False;mod['budget']=11
    try:predict(mod,THETA)
    except ValueError:ck['bad_input_refused']=True
    return dict(passed=all(ck.values()),checks=ck)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('phase',choices=['selftest','dev','held']);p.add_argument('--out',type=Path);p.add_argument('--fit',type=Path);p.add_argument('--permit');a=p.parse_args();verify(R/'PRE_DEV.sha256')
    if a.phase=='selftest':print(json.dumps(selftest()));return
    if not a.out or a.out.exists():p.error('new output directory required')
    if a.phase=='dev':dev(a.out)
    else:
        if a.permit!='REMOTE_PREHELD_EXACT_READBACK_GO':p.error('held requires verified preheld GO')
        verify(R/'PRE_HELD.sha256');f=a.fit or R/'dev/fit.json'
        if hashlib.sha256(f.read_bytes()).hexdigest()!=hashlib.sha256((R/'dev/fit.json').read_bytes()).hexdigest():p.error('fit not sealed')
        held(a.out,f)
if __name__=='__main__':main()
