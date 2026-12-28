"""Independent audit of S83-A: direct-u RK45, alternate integrated solution, metrics.
Does not generate groups; uses archived measurements and predictions only.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar
from pathlib import Path
from collections import defaultdict
import hashlib,json,math
R=Path(__file__).resolve().parent;N=0
TH=(.8,4.,.55);OTHER=(.66,4.4,.75);MODES=['O','I','OP','IP'];NOM=['nominal_equilibrium','nominal_active'];FAM=NOM+['frozen_hard','frozen_reset','cubic','multicoupling','new_contract','hidden_offset','common_offset']

def ck(cond,lab):
    global N
    if not bool(cond):raise AssertionError(lab)
    N+=1

def close(a,b,lab,tol=1e-9):ck(np.allclose(a,b,atol=tol,rtol=tol),lab)
def read(f):return json.loads((R/f).read_text())
def manifest(f):
    for line in (R/f).read_text().splitlines():
        d,n=line.split(maxsplit=1);ck(hashlib.sha256((R/n.lstrip('* ')).read_bytes()).hexdigest()==d,'manifest')

def exact(t,u0,D,p):
    c,r,a=p;k=c*(r-D);t=np.asarray(t)
    if abs(k)<1e-12:return np.log(u0/(1+a*u0*t))
    num=np.exp(k*t);return np.log(u0*num/(1+a*u0*np.expm1(k*t)/k))

def validate_truth(row,base,D,f):
    t=np.asarray(row['ell']);v0=row['u0_command_true'];yt=np.asarray(row['log_u_true']);c,r,a=OTHER if f=='new_contract' else TH;dim=D+.45 if f in ['hidden_offset','common_offset'] else D
    if f in ['frozen_hard','frozen_reset']:
        yy=np.full(len(t),np.log(base if f=='frozen_hard' else v0))
    else:
        def ode(t,z):
            u,v=z;k=c*(r-dim)-a*u
            if f=='cubic':k-=.65*u*u
            if f=='multicoupling':return [(k-.9*v)*u,(.9*(.08-v)+.7*(u-base))*v]
            return [k*u,0.]
        sol=solve_ivp(ode,[0,t[-1]],[v0,.08],t_eval=t,method='RK45',rtol=1e-10,atol=1e-12);ck(sol.success,'ODE solver');yy=np.log(sol.y[0])
    er=float(max(abs(yy-yt)));ck(er<1e-7,'direct-u truth alternative');return er

def inverse(m,th):
    ts=[np.array(p['ell']) for p in m['paths']];ys=[np.array(p['log_u_obs']) for p in m['paths']];uu=[np.exp(y[0]) for y in ys]
    # Independent form objective as squared residual sum; two traversals equal size.
    def fn(D):return sum(np.sum((exact(t[1:-2],u,D,th)-y[1:-2])**2) for t,u,y in zip(ts,uu,ys))
    sol=minimize_scalar(fn,bounds=(2.1,5.7),method='bounded',options={'xatol':1e-10});return float(sol.x)

def diagnostics(m,row,th,strict_inverse=True):
    t=[np.asarray(p['ell']) for p in m['paths']];y=[np.asarray(p['log_u_obs']) for p in m['paths']];u=[float(np.exp(q[0])) for q in y];ds=row['D_hat'];inv=inverse(m,th);ck(abs(inv-ds)<2e-6,'inverse alternate');
    pp=[exact(z,u0,ds,th) for z,u0 in zip(t,u)];close(pp,row['log_u_predictions'],'predictions');e=np.concatenate([zz[-2:]-v[-2:] for zz,v in zip(pp,y)]);res=max(abs(e));close(abs(e).mean(),row['future_mae'],'future MAE');close(np.mean(np.abs(np.concatenate([q[-2:]-q[0] for q in y]))),row['future_constant_mae'],'constant comparator')
    ratio=float(np.log((m['paths'][1]['command_factor'])/(m['paths'][0]['command_factor'])));anchor=abs((y[1][0]-y[0][0])-ratio);exc=max(abs(q[-1]-q[0]) for q in y);proxy=float(np.mean(m['proxy_obs'])) if m['proxy_obs'] else None
    if proxy is None:ck(row['proxy_D'] is None,'proxy absent')
    else:close(proxy,row['proxy_D'],'proxy value')
    parts={'residual':res/.05,'anchor':anchor/.04,'absence_excitation':min(100,.06/max(1e-6,exc))}
    if proxy is not None:parts['proxy_discrepancy']=abs(ds-proxy)/.10
    for k,v in parts.items():close(v,row['score_parts'][k],'score part')
    close(max(parts.values()),row['score'],'score');close(anchor,row['anchor'],'anchor');close(exc,row['excitation'],'excitation');close(parts['anchor'],row['simple_anchor_score'],'simple score');
    k=sum(np.dot(z[1:-2],q[1:-2]-q[0]) for z,q in zip(t,y))/sum(np.dot(z[1:-2],z[1:-2]) for z in t);close(th[1]-k/th[0],row['weak_D'],'weak inverse')
    ck(row['scope']==(row['inverse_valid'] and 2.7<=ds<=4.8 and all(.07<=x<=2.6 for x in u)),'scope');ck(m['budget']==sum(len(p['ell']) for p in m['paths'])+len(m['proxy_obs'])==12,'budget')
    return abs(inv-ds)

def q95(v):return sorted(v)[math.ceil(.95*(len(v)+1))-1]

def calc_stats(rows):
    e=[abs(r['D_hat']-r['D']) for r in rows];ee=[v for v,r in zip(e,rows) if r['admitted']];p=[abs(r['proxy_D']-r['D']) for r in rows if r['proxy_D'] is not None];cov=[r['D_interval'][0]<=r['D']<=r['D_interval'][1] for r in rows];cova=[c for r,c in zip(rows,cov) if r['admitted']]
    m=lambda v:math.fsum(v)/len(v) if v else None
    return dict(n=len(rows),admitted=len(ee),admission=len(ee)/len(rows),anchor_admission=m([r['anchor_admitted'] for r in rows]),D_MAE=m(e),D_MAE_admitted=m(ee),D_interval_coverage=m(cov),D_interval_coverage_admitted=m(cova),admitted_error_gt_015=sum(x>.15 for x in ee),weak_D_MAE=m([abs(r['weak_D']-r['D']) for r in rows]),proxy_D_MAE=m(p),future_mae=m([r['future_mae'] for r in rows]),future_constant_mae=m([r['future_constant_mae'] for r in rows]),mean_excitation=m([r['excitation'] for r in rows]))

def main():
    manifest('PRE_DEV.sha256');manifest('PRE_HELD.sha256');dev=read('dev/dev_groups.json');cc=read('dev/cal_groups.json');z=read('dev/fit.json');theta=z['fit']['theta'];rad=z['rad'];h=read('held/held_groups.json');pr=read('held/predictions.json');al=read('held/alias_groups.json');ap=read('held/alias_predictions.json');s=read('held/summary.json');ck(len(dev)==80 and len(cc)==120 and len(h)==900 and len(pr)==3600,'counts');ck(len({g['id'] for g in dev+cc+h})==1100,'split distinct')
    maxode=0.;maxinv=0.;ntr=0
    for g in dev:
        for p in g['paths']:maxode=max(maxode,validate_truth(p,0,g['D'],'nominal_active'));ntr+=1
    # CAL and HELD independently regenerate all mathematical analyses, not new data.
    for gg,pp,phase in [(cc,z['cal_predictions'],'CAL'),(h,pr,'HELD')]:
        ix={(r['id'],r['mode']):r for r in pp};ck(len(ix)==4*len(gg),'unique rows')
        for g in gg:
            for mode in MODES:
                mm=g['modes'][mode];rr=ix[(g['id'],mode)];ck(rr['D']==g['D'] and rr['family']==g['family'],'truth mapping')
                for p in mm['paths']:maxode=max(maxode,validate_truth(p,g['base'],g['D'],g['family']));ntr+=1
                maxinv=max(maxinv,diagnostics(mm,rr,theta));q=rad[mode]
                if phase=='HELD':
                    ck(rr['admitted']==(rr['scope'] and rr['score']<=q['global']) and rr['anchor_admitted']==(rr['simple_anchor_score']<=q['anchor']),'gate qualification')
                    close(rr['D_interval'],[rr['D_hat']-q['D'],rr['D_hat']+q['D']],'interval')
    for m in MODES:
        t=[r for r in z['cal_predictions'] if r['mode']==m];q=rad[m];close(q['global'],q95([r['score'] for r in t]),'CAL score');close(q['anchor'],q95([r['simple_anchor_score'] for r in t]),'CAL simple');close(q['D'],q95([abs(r['D_hat']-r['D']) for r in t]),'CAL D radius')
    close(np.quantile(z['bootstrap'],[.025,.975],axis=0),z['CI95'],'bootstrap CI');ck(len(z['bootstrap'])+z['bootstrap_invalid']==199,'bootstrap count')
    by={(f,m):[r for r in pr if r['family']==f and r['mode']==m] for f in FAM for m in MODES}
    for (f,m),rows in by.items():
        calc=calc_stats(rows);old=s['stats'][f][m]
        for k,v in calc.items():
            if v is None:ck(old[k] is None,'missing stat')
            else:close(v,old[k],'summary '+k)
    vals={}
    for f in ['frozen_hard','frozen_reset']:vals[f]=[int(a['admitted'])-int(b['admitted']) for a,b in zip(by[(f,'O')],by[(f,'I')])]
    vals['hidden_offset']=[int(a['admitted'])-int(b['admitted']) for a,b in zip(by[('hidden_offset','I')],by[('hidden_offset','IP')])]
    vals['reset_vs_anchor']=[int(r['anchor_admitted'])-int(r['admitted']) for r in by[('frozen_reset','I')]];pvals=[]
    for i,(k,vec) in enumerate(vals.items()):
        vec=np.array(vec);n=len(vec);rng=np.random.default_rng(831106+i);ci=np.quantile(vec[rng.integers(n,size=(5000,n))].mean(axis=1),[.025,.975]);sign=rng.choice([-1.,1.],size=(9999,n));p=(1+np.count_nonzero((sign@vec)/n>=vec.mean()-1e-15))/10000;v=s['comparisons'][k];close(vec.mean(),v['gain'],'gain');close(ci,v['CI95'],'gain CI');close(p,v['p'],'gain p');pvals.append(p)
    order=np.argsort(pvals,kind='stable');q=np.zeros(4);old=0.
    for i,j in enumerate(order):old=max(old,min(1.,pvals[j]*(4-i)));q[j]=old
    for i,k in enumerate(vals):close(q[i],s['comparisons'][k]['p_holm'],'Holm')
    st=s['stats'];c=s['comparisons'];cnd=lambda k,m:c[k]['gain']>=m and c[k]['CI95'][0]>0 and c[k]['p_holm']<=.05;f=z['fit'];ci=z['CI95']
    g1=abs(f['theta'][1]-4)<=.10 and ci[0][1]<=4<=ci[1][1] and ci[1][1]-ci[0][1]<=.30 and len(z['bootstrap'])/199>=.95 and f['valid']
    g2=all(st[n][m]['D_MAE']<=.12 and st[n][m]['D_interval_coverage']>=.9 and st[n][m]['admission']>=.85 for n in NOM for m in ['I','IP'])
    rt=st['nominal_equilibrium']['I']['admission']>=st['nominal_equilibrium']['O']['admission']-.10-1e-12;g3=all(1-st[n]['I']['admission']>=.8-1e-12 and cnd(n,.5) and rt for n in ['frozen_hard','frozen_reset'])
    g4=1-st['hidden_offset']['IP']['admission']>=.8-1e-12 and cnd('hidden_offset',.5) and all(st[n]['IP']['admission']>=.85 for n in NOM);g5=cnd('reset_vs_anchor',.4) and st['nominal_equilibrium']['I']['admission']>=.85
    g6=all(1-st[n]['IP']['admission']>=.8-1e-12 for n in ['cubic','multicoupling','new_contract','common_offset'])
    ck(len(al)==32 and len(ap)==128,'alias count');index={g['id']:g for g in al}
    for a in ap:
        g=index[a['id']];ck(g['nominal_modes']==g['bias_modes'] and a['a']==a['b'] and abs(g['a_D']-g['b_D']-.45)<1e-12 and a['exact'],'alias exactly preserved')
        maxinv=max(maxinv,diagnostics(g['nominal_modes'][a['mode']],a['a'],theta))
    gates={'G1':g1,'G2':g2,'G3':g3,'G4':g4,'G5':g5,'G6':g6,'G7':s['details']['G7']['passed'] and s['details']['G7_budget'] and s['details']['G7_alias']};ck(gates==s['gates'],'all gates');print(json.dumps({'all_passed':True,'assertions':N,'independent_truth_trajectories':ntr,'max_ODE_log_difference':maxode,'max_inverse_D_difference':maxinv,'gates':gates},sort_keys=True,indent=2,allow_nan=False))
if __name__=='__main__':main()
