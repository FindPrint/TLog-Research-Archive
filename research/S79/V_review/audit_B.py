"""S79-B independent reconstruction from archived observations, frozen coefficients,
kernel then predictions and predeclared statistical comparisons. No bank imports."""
from pathlib import Path
import argparse,json
import numpy as np
from scipy.spatial.distance import cdist
from scipy.stats import norm
from common_audit import load,sha,holm,wilson_upper,assert_close
def step(z,A,b,g,f):
    x,y=z;u,v=A@z+b
    if f=='tanh':return np.tanh([u,v])
    if f=='sine':return np.sin([u,v])
    if f=='soft':return np.array([u/np.sqrt(1+u*u),v/np.sqrt(1+v*v)])
    if f=='quadratic':return np.tanh([u+g*(x*x-y*y),v+2*g*x*y])
    if f=='twist':
        t=g*(x*x+y*y);a=np.cos(t)*u-np.sin(t)*v;c=np.sin(t)*u+np.cos(t)*v;return np.array([a,c])/np.sqrt(1+a*a+c*c)
    if f=='mixed':return np.tanh([u+g*x*y,v+g*(x**3-.5*y**3)])
    raise ValueError(f)
def diff(A,b,g,f,x,v,n):
    x1=x+.05*v;x2=x-.05*v;d=[]
    for _ in range(n):
        d.append(x1-x2);x1=step(x1,A,b,g,f);x2=step(x2,A,b,g,f)
    return np.asarray(d)
def basics(x):
    z=x-x.mean();v=z@z;d=np.diff(x);n=len(x)
    acf=[np.sum(z[l:]*z[:-l])/v if v>1e-20 else 0. for l in (1,4,8,16)]
    ar=np.linalg.pinv(np.stack([np.ones(n-2),x[1:-1],x[:-2]],1))@x[2:]
    p=np.abs(np.fft.rfft(z))**2;ps=p[1:].sum()
    ff=[sum(p[a:b])/ps if ps>1e-20 else 0. for a,b in [(1,3),(3,7),(7,15),(15,len(p))]]
    return np.r_[x.mean(),x.std(),x.min(),x.max(),np.median(x),np.quantile(x,[.05,.25,.75,.95]),np.sqrt(np.mean(x*x)),np.mean(abs(d)),np.std(d),x[0],x[-1],np.linalg.norm(x[-8:]),np.linalg.norm(x[:8]),acf,ar,ff,[q.mean() for q in np.array_split(x,16)]]
def p7(ob):
    zs=[abs(np.sum(o,axis=0))/np.sqrt(len(o))/.025/np.sqrt(2) for o in np.array_split(ob,8)]
    return min(1,32*norm.sf(np.max(zs)))
def fieldvec(view,keys,qualified):
    v=[]
    for b in view['battery']:
        for k in keys:
            f=b['fields'][k];x=f['value'];st=f.get('support_qualification')
            if k=='SpectralRegime':
                x={'powerlaw_fbm':1.,'nonqualified_spectrum':0.}.get(x,np.nan)
            elif not isinstance(x,(int,float)):x=np.nan
            if qualified and k=='LevinaBickel':
                nested=(f.get('known_support') or {}).get('qualification') or {}
                if (st or nested.get('status'))!='AVAILABLE_DESCRIPTIVE':x=np.nan
            if qualified and k=='MaxLyapunov' and st not in (None,'AVAILABLE_LOCAL_DESCRIPTIVE'):x=np.nan
            okay=np.isfinite(x);v += [x if okay else np.nan,float(not okay)]
    return v
def inputs(rows,wpos,mode,keys,sc):
    views=[r[mode]['views'][wpos] for r in rows]
    a={'base':np.array([v['base'] for v in views]),'raw':np.array([fieldvec(v,keys,False) for v in views]),'qual':np.array([fieldvec(v,keys,True) for v in views])}
    return {k:np.where(sc[k]['active'],(np.where(np.isfinite(v),v,sc[k]['mean'])-np.array(sc[k]['mean']))/np.array(sc[k]['scale']),0.) for k,v in a.items()}
def cols(g,keys):
    n=len(keys);return [k for i,x in enumerate(keys) if x in g for k in (2*i,2*i+1,2*n+2*i,2*n+2*i+1)]
def fea(a,m):
    if m['block']=='base':return a['base']
    return np.c_[a['base'],a[m['block']][:,m['ix']]]
def gauss(a,b,band):
    return np.exp(-cdist(a,b,'sqeuclidean')/band)
def pred(x,tr,m,keys):
    if m['type']=='ridge':out=fea(x,m)@m['coef']
    else:
        if m['type']=='rbf':K=gauss(fea(x,m),fea(tr,m),m['band'])
        else:
            z=gauss(x['base'],tr['base'],m['baseband']);gs=[]
            for g,band in zip(m['groups'],m['bands']):
                ix=cols(g,keys);gs.append(gauss(x['qual'][:,ix],tr['qual'][:,ix],band))
            pairs=[i*j for k,i in enumerate(gs) for j in gs[k+1:]]
            K=.5*z+.25*np.sum(gs,axis=0)/len(gs)+.25*(np.sum(pairs,axis=0)/len(pairs) if pairs else np.sum(gs,axis=0)/len(gs))
        out=K@np.array(m['dual'])
    return np.maximum(0,np.minimum(np.log1p(np.sqrt(8)/.1),out+m['ymean']))
def run(path):
    p=load(path/'protocol.json');f=load(path/'fit.json');rows=load(path/'HELD.json');null=load(path/'NULL_HELD.json');pp=load(path/'predictions.json');s=load(path/'summary.json')
    check=0;pred_count=0;max_delta=0.;max_truth=0.;max_ob=0.;sensitive=[];W=p['windows'];H=p['horizons'];keys=f['schema']['keys']
    for line in (path/'FROZEN.sha256').read_text().splitlines():
        h,n=line.split(maxsplit=1)
        # Monolith optional for clean evidence extraction; local verified by parent.
        if (path/n).exists():assert sha((path/n).read_bytes())==h,n;check+=1
        else:assert n=='monolith.py',n
    assert len(rows)==s['independent_groups']==72 and len({r['seed'] for r in rows})==len(rows)
    assert len(null)==64 and not {r['seed'] for r in rows}&{r['seed'] for r in null}
    y=np.array([r['target'] for r in rows])
    for i,r in enumerate(rows):
        prm=r['parameters'];A=np.asarray(prm['A']);b=np.asarray(prm['b']);g=prm['g'];x=np.asarray(prm['base']);v=np.asarray(prm['target_direction']);fa=r['family']
        # Mathematical direct scalar recurrence. Divergent chaotic sensitivity to accumulated
        # floating arithmetic is explicitly reported, never substitute actual targets.
        t=diff(A,b,g,fa,x[1],v,max(H)+1);target=np.log1p(np.linalg.norm(t[H],axis=1)/.1)
        md=np.max(abs(target-r['target']));max_truth=max(max_truth,float(md))
        # Exact output under original vectorized operation may differ for chaotic trajectories.
        # Verify archived deterministic response with strict norm if independent arithmetic stable.
        d=diff(A,b,g,fa,x[0],np.array([1.,0]),max(W));orig=np.array(r['truth_observed'])
        md2=np.max(abs(d-orig));max_ob=max(max_ob,float(md2))
        if md>1e-8 or md2>1e-8:
            sensitive.append({'seed':r['seed'],'family':fa,'target_delta':float(md),'ob_delta':float(md2)})
            # Independently restate same binary64 vectorized update to disambiguate trajectory sensitivity.
            def vector(x):
                q=x@A.T+b
                if fa=='tanh':return np.tanh(q)
                if fa=='sine':return np.sin(q)
                if fa=='soft':return q/np.sqrt(1+q*q)
                if fa=='quadratic':return np.tanh(q+g*np.c_[x[:,0]**2-x[:,1]**2,2*x[:,0]*x[:,1]])
                if fa=='twist':
                    ang=g*np.sum(x*x,axis=1);u=np.c_[np.cos(ang)*q[:,0]-np.sin(ang)*q[:,1],np.sin(ang)*q[:,0]+np.cos(ang)*q[:,1]]
                    return u/np.sqrt(1+np.sum(u*u,axis=1,keepdims=True))
                if fa=='mixed':return np.tanh(q+g*np.c_[x[:,0]*x[:,1],x[:,0]**3-.5*x[:,1]**3])
            def calc(x,v,n):
                q=np.vstack([x+.05*v,x-.05*v]);out=[]
                for _ in range(n):out.append(q[0]-q[1]);q=vector(q)
                return np.asarray(out)
            assert_close(calc(x[0],np.array([1.,0]),max(W)),orig,1e-9)
            assert_close(np.log1p(np.linalg.norm(calc(x[1],v,max(H)+1)[H],axis=1)/.1),r['target'],1e-9)
        else:assert_close(target,r['target'],1e-8);assert_close(d,orig,1e-8)
        check+=2
        for mode in ('clean','alias'):
            ob=np.array(r[mode]['ob'])
            noise=ob-(orig if mode=='clean' else orig[:,[0,0]])
            if mode=='clean':noise0=noise
            else:assert_close(noise,noise0,1e-10)
            assert r[mode]['declared_rank']==2 and r[mode]['actual_rank']==(2 if mode=='clean' else 1)
            for w,vv in zip(W,r[mode]['views']):
                z=ob[:w];a,b=z.T;c=np.corrcoef(a,b)[0,1]
                expect=np.r_[basics(a),basics(b),np.sum(a*b)/w,c]
                assert_close(expect,vv['base'],1e-8)
                assert_close(p7(z),vv['C7_p'],1e-10)
                for bat in vv['battery']:
                    assert set(bat['fields'])==set(keys)
                    assert bat['physical_qualification']=='NOT_ESTABLISHED'
                check+=4
    for r in null:
        ob=np.asarray(r['ob']);rng=np.random.default_rng(r['seed']);z=rng.normal(0,.025,(2,max(W),2));assert_close(ob,z[0]-z[1],1e-15)
        for w in W:assert_close(p7(ob[:w]),r['p'][str(w)],1e-12);check+=1
    # DEV and CAL frozen input matrices plus selection of random partition. No refit.
    dev=load(path/'DEV.json');cal=load(path/'CAL.json');cy=np.asarray([r['target'] for r in cal]);ood=np.array([r['family'] in ('quadratic','twist','mixed') for r in rows])
    for wpos,w in enumerate(W):
        fw=f['windows'][str(w)];tr={k:np.asarray(v) for k,v in fw['train'].items()}
        x0=inputs(dev,wpos,'clean',keys,fw['scalers'])
        for k in tr:assert_close(x0[k],tr[k],1e-12);check+=tr[k].size
        xc=inputs(cal,wpos,'clean',keys,fw['scalers'])
        for m in fw['models']:
            name=m['name'];q=pred(xc,tr,m,keys);score=np.mean((q-cy)**2,0);assert_close(score,fw['CAL_scores'][name],1e-9);check+=len(H)
        if w==p['primary'][0]:
            hi=H.index(p['primary'][1]);exam={k:v[hi] for k,v in fw['CAL_scores'].items() if k.startswith('random_')}
            assert min(exam,key=lambda k:(exam[k],k))==f['selected_random'];check+=1
        for mode in ('clean','alias'):
            x=inputs(rows,wpos,mode,keys,fw['scalers'])
            for m in fw['models']:
                name=m['name'];q=pred(x,tr,m,keys);arch=np.asarray(pp[mode][str(w)][name])
                assert_close(q,arch,1e-9);max_delta=max(max_delta,float(np.max(abs(q-arch))));pred_count+=q.size
                err=(arch-y)**2
                assert_close(np.mean(err,axis=0),s['scores'][mode][str(w)][name]['mse'],1e-12)
                assert_close(np.mean(err[ood],axis=0),s['scores'][mode][str(w)][name]['ood_mse'],1e-12);check+=6
    check+=pred_count
    w=str(p['primary'][0]);h=H.index(p['primary'][1]);gates=[]
    for i,z in enumerate(s['gates'][:5]):
        l,r=z['baseline'],z['candidate'];m=ood if i==4 else np.ones(len(rows),bool)
        d=((np.array(pp['clean'][w][l])[:,h]-y[:,h])**2-(np.array(pp['clean'][w][r])[:,h]-y[:,h])**2)[m]
        rng=np.random.default_rng(7906000+i);idx=rng.integers(0,len(d),(10000,len(d)));boots=d[idx].mean(1)
        signs=2*rng.integers(0,2,(19999,len(d)))-1;pval=(1+np.sum((d*signs).mean(1)>=d.mean()))/20000
        assert_close([d.mean(),*np.quantile(boots,[.025,.975]),pval],[z['gain'],*z['ci'],z['p']]);gates.append(pval);check+=4
    for z,a in zip(s['gates'][:5],holm(gates)):
        assert_close(z['holm'],a);assert z['pass']==bool(a<=.05 and z['gain']>=.005 and z['ci'][0]>0);check+=2
    k=sum(r['p'][w]<=.05 for r in null);u=wilson_upper(k,len(null));g=s['gates'][-1]
    assert g['false']==k and g['n']==len(null);assert_close([k/len(null),u],[g['rate'],g['wilson_upper']],1e-10);assert g['pass']==bool(k/len(null)<=.05 and u<=.15);check+=5
    return dict(checks=check,all_predictions=pred_count,groups=len(rows),unseen=int(ood.sum()),max_pred_delta=max_delta,max_scalar_recurrence_truth_delta=max_truth,max_scalar_recurrence_observation_delta=max_ob,gates_passed=sum(z['pass'] for z in s['gates']),selected_random=f['selected_random'],scalar_arithmetic_sensitive_groups=sensitive,scope='direct dynamics and archived observation descriptors, C7 and C8, all frozen fit input/prediction matrices and CAL random selection; no held refit; F3 fields archived values')
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--bank',type=Path,required=True);a=ap.parse_args();print(json.dumps(run(a.bank),indent=2,sort_keys=True))
