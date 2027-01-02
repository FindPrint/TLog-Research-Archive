#!/usr/bin/env python3
"""S117-F: controlled nearest-neighbor metrology. No modification of the core."""
import os
for n_ in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[n_] = '1'
import argparse, collections as co, gzip, hashlib, importlib.util, json, math, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import brier_score_loss, balanced_accuracy_score

HERE = Path(__file__).resolve().parent
PROTOCOL = json.loads((HERE/'protocol.json').read_text())
BASE = PROTOCOL['seed']
CORE = Path(os.getenv('TLOG_V351', str(HERE.parent.parent.parent/'s116/E/public/TLog_V3_5_1_Universel_Candidate.py'))).resolve()
assert hashlib.sha256(CORE.read_bytes()).hexdigest() == PROTOCOL['monolith_sha256']
spec = importlib.util.spec_from_file_location('tlog351_s117f',CORE)
core = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = core
spec.loader.exec_module(core)
EPS = np.finfo(float).eps
CHECKS = co.Counter()

def ck(key, condition):
    CHECKS[key] += 1
    assert condition, key

def f(x):
    if x is None:
        return None
    return float(x) if np.isfinite(x) else None

def equal(a,b):
    a,b=f(a),f(b)
    return a is None and b is None or (a is not None and b is not None and np.isclose(a,b,rtol=2e-12,atol=2e-12))

def stats(x):
    x=np.asarray(x,float);x=x[np.isfinite(x)]
    if len(x)==0:
        return dict(count=0,minimum=None,q10=None,median=None,q90=None,maximum=None,mean=None)
    return dict(count=int(len(x)),minimum=f(np.min(x)),q10=f(np.quantile(x,.1)),median=f(np.median(x)),q90=f(np.quantile(x,.9)),maximum=f(np.max(x)),mean=f(np.mean(x)))

def rot(d,m,rng):
    q,_=np.linalg.qr(rng.normal(size=(m,d)),mode='reduced')
    return q.T

def embed_coords(x,m,rng):
    return np.asarray(x) @ rot(np.asarray(x).shape[1],m,rng)

def geometry(n,m,g,s,rng):
    if g in ('line','circle'):
        u=np.arange(n,dtype=float)/n
        if s=='iid':
            u=np.sort(rng.uniform(size=n))
        elif s.startswith('jitter'):
            amp=float(s.split('_')[1]);u=(u+rng.uniform(-amp,amp,n)/n)%1;u=np.sort(u)
        elif s=='density':
            u=u**2.5
        x=u[:,None] if g=='line' else np.column_stack((np.cos(2*np.pi*u),np.sin(2*np.pi*u)))
    elif g=='plane':
        nr=int(round(np.sqrt(n)));assert nr*nr==n
        a=np.arange(nr,dtype=float)/nr
        u=np.column_stack(np.meshgrid(a,a,indexing='ij')).reshape(nr,-1) if False else np.stack(np.meshgrid(a,a,indexing='ij'),axis=-1).reshape(-1,2)
        if s=='iid':
            u=rng.uniform(size=(n,2))
        elif s.startswith('jitter'):
            amp=float(s.split('_')[1]);u=u+rng.uniform(-amp,amp,u.shape)/nr
        elif s=='density':
            u=u**2.5
        x=u
    elif g=='full':
        x=rng.uniform(size=(n,m))
    else:
        raise ValueError(g)
    return embed_coords(x,m,rng)

def support(P):
    Q=P-P.mean(axis=0)
    ss=np.linalg.svd(Q,compute_uv=False)
    rank=int(np.sum(ss > max(P.shape)*EPS*ss[0])) if len(ss) and ss[0]>0 else 0
    p=ss**2
    if p.sum()>0:
        p=p[p>0]/p.sum();erank=float(np.exp(-np.sum(p*np.log(p))))
    else:erank=0.
    return dict(rank=rank,effective_rank=erank,active=int(np.sum(np.ptp(P,axis=0)>0)),duplicate_fraction=1-len(np.unique(P,axis=0))/len(P),span=float(np.max(np.ptp(P,axis=0))))

def base_features(P,Dsorted,kmax):
    q=support(P);scale=q['span']
    if scale<=0:scale=1.
    r1=Dsorted[:,0];rk=Dsorted[:,kmax-1]
    good=r1[np.isfinite(r1)];gk=rk[np.isfinite(rk)]
    step=np.linalg.norm(np.diff(P,axis=0),axis=1)
    ri=(np.quantile(good,.75)-np.quantile(good,.25))/scale if len(good) else None
    return dict(rank=q['rank'],effective_rank=q['effective_rank'],active=q['active'],
        r1_relative_median=f(np.median(good)/scale) if len(good) else None,r1_relative_iqr=f(ri),
        rk_relative_median=f(np.median(gk)/scale) if len(gk) else None,
        step_relative_median=f(np.median(step)/scale),step_cv=f(np.std(step)/np.mean(step)) if np.mean(step)>0 else None,
        duplicate_fraction=q['duplicate_fraction'])

def twonn_diag(R,backend,span):
    r1,r2=R[:,0],R[:,1];good=np.isfinite(r1)&np.isfinite(r2)&(r1>(64*EPS*span if backend=='native' else 0))
    ties=good&(r2==r1);ok=good&(r2>r1)
    # Native computes log of ratio; F3 subtracts logarithms.
    v=np.log(r2[ok]/r1[ok]) if backend=='native' else np.log(r2[ok])-np.log(r1[ok])
    v=np.sort(v); nv=len(v); x=y=np.array([])
    if nv:
        if backend=='native':
            keep=max(10,int(round(.9*nv))) if nv>=15 else 0
            if keep:
                x=v[:keep];y=-np.log(1-np.arange(1,keep+1)/(nv+1))
        else:
            ranks=(np.arange(nv)+.5)/nv;keep=(ranks>=.1)&(ranks<=.9)
            x=v[keep];y=-np.log1p(-ranks[keep])
    den=float(np.sum(x*x));num=float(np.sum(x*y))
    return dict(valid=int(nv),ties=int(ties.sum()),unresolved_first=int((~good).sum()),retained=len(x),log_ratio=stats(v),numerator=num,denominator=den,
                counterfactual_raw_unqualified=f(num/den) if den else None)

def lb_diag(R,k,backend,span):
    rr=R[:,:k]
    ok=np.isfinite(rr).all(axis=1)&(rr[:,0]>(64*EPS*span if backend=='native' else 0))
    d=rr[ok]
    if not len(d):
        return dict(eligible=0,positive=0,inv_d=stats([]),positive_inv_d=stats([]),counterfactual_raw_unqualified=None)
    if backend=='native':
        logs=np.log(d[:,-1,None]/d[:,:-1]);inv=np.mean(logs,axis=1)
        pos=np.isfinite(inv)&(inv>64*EPS*np.maximum(1.,np.max(abs(logs),axis=1)))
        val=np.median(1/inv[pos]) if pos.sum()>0 else np.nan
    else:
        logs=np.log(d[:,-1,None])-np.log(d[:,:-1]);sums=np.sum(logs,axis=1);inv=sums/(k-1)
        pos=sums>64*EPS*k
        val=(k-1)/np.mean(sums[pos]) if pos.sum()>0 else np.nan
    return dict(eligible=int(ok.sum()),positive=int(pos.sum()),inv_d=stats(inv),positive_inv_d=stats(inv[pos]),counterfactual_raw_unqualified=f(val))

def measure(P,backend,W,kmax,ks):
    n,m=P.shape; sup=support(P);span=sup['span']
    if backend=='native':
        R=cKDTree(P).query(P,k=kmax+1)[0][:,1:]
        prod=core.two_nn_points_detail(P)
        two_val=f(prod.get('value'));two_raw=f(prod.get('raw_regression'));two_status=prod['status']; two_meta=prod
    else:
        D=core.f3_pairwise_distances_with_theiler(P,W,max_points=420)
        R=np.sort(D,axis=1)[:,:kmax]
        two_val=f(core.f3_twonn_dimension(P,W,max_points=420))
        two_raw=None;two_status='AVAILABLE_DESCRIPTIVE' if two_val is not None else 'NON_ESTIMABLE_F3_SCALAR_NAN'
        two_meta={}
    tw=twonn_diag(R,backend,span)
    if backend=='native':
        ck('native_valid_ratio',tw['valid']==prod['valid_ratios'])
        ck('native_ties',tw['ties']==prod['tied_positive_radii'])
        ck('native_raw_if_offered',two_raw is None or equal(two_raw,tw['counterfactual_raw_unqualified']))
    else:
        ck('f3_raw_if_offered',two_val is None or equal(two_val,tw['counterfactual_raw_unqualified']))
    lb=[]
    for k in ks:
        detail=(core.levina_bickel_cloud_detail(P,k=k) if backend=='native' else core.s47_f3_levina_bickel_detail(P,k=k,theiler=W,max_points=420))
        val=f(detail['value']);raw=f(detail.get('raw_dimension_before_model_guard'))
        di=lb_diag(R,k,backend,span)
        ck('lb_raw_if_offered',raw is None or equal(raw,di['counterfactual_raw_unqualified']))
        ck('lb_positive_if_offered',raw is None or di['positive']==detail.get('positive_log_neighborhoods',detail.get('positive_neighborhoods')))
        lb.append(dict(k=k,value=val,raw_core=raw,status=detail['status'],diag=di,above_m=val is not None and val>m,raw_above_m=di['counterfactual_raw_unqualified'] is not None and di['counterfactual_raw_unqualified']>m,detail=detail))
    return dict(backend=backend,W=W,n=n,m=m,n_used=len(R),support=sup,base=base_features(P,R,kmax),
                TwoNN=dict(value=two_val,raw_core=two_raw,status=two_status,diag=tw,detail=two_meta,above_m=two_val is not None and two_val>m,raw_above_m=tw['counterfactual_raw_unqualified'] is not None and tw['counterfactual_raw_unqualified']>m),LevinaBickel=lb)

def run_cases():
    rows=[];pred=[]
    def add(P,meta,Ws,ks):
        kmax=max(ks)
        rr=[measure(P,'native',0,kmax,ks)]
        rr+= [measure(P,'f3',w,kmax,ks) for w in Ws]
        for m in rr:rows.append(dict(meta=meta,**m))
        return rr
    pr=PROTOCOL['analytic']
    for m in pr['m']:
        for e in pr['epsilon']:
            gaps=1+e*(np.arange(pr['n']-1)%2)
            u=np.r_[0.,np.cumsum(gaps)]
            # Exact linear embedding, repeated columns. Same affine rank=1.
            P=np.tile(u[:,None],(1,m))
            add(P,dict(arm='analytic',epsilon=e,true_dim=1),pr['theiler'],pr['k'])
    pr=PROTOCOL['geometry']
    for rep in range(pr['replicates']):
      for m in pr['m']:
       for j,g in enumerate(pr['families']):
        for i,s in enumerate(pr['samplers']):
         rng=np.random.default_rng(BASE+1000*rep+100*j+i+10000*m)
         P=geometry(pr['n'],m,g,s,rng)
         for q in pr['quantization']:
          Q=P.copy() if not q else q*np.round(P/q)
          add(Q,dict(arm='geometry',rep=rep,family=g,sampler=s,quantization=q,true_dim=2 if g=='plane' else 1,truth_underlying_pre_quantization=True),pr['theiler'],pr['k'])
    pr=PROTOCOL['full_dim']
    for rep in range(pr['replicates']):
     for m in pr['m']:
        P=geometry(pr['n'],m,'full','iid',np.random.default_rng(BASE+300000+rep+100*m))
        add(P,dict(arm='full_dim',rep=rep,true_dim=m,sampler='iid'),pr['theiler'],pr['k'])
    pr=PROTOCOL['order_control']
    for rep in range(pr['replicates']):
     for n in pr['n']:
        rng=np.random.default_rng(BASE+400000+rep+n*100)
        P=geometry(n,pr['m'],'circle','jitter_0.08',rng)
        for order in pr['orders']:
            Q=P if order=='original' else P[rng.permutation(n)]
            add(Q,dict(arm='order_control',rep=rep,order=order,n_declared=n,true_dim=1),pr['theiler'],pr['k'])
    pr=PROTOCOL['scalar']
    for rep in range(pr['replicates']):
     for n in pr['n']:
      rng0=np.random.default_rng(BASE+600000+rep+n*100)
      jitter=rng0.uniform(-.35,.35,n)
      noise=rng0.normal(size=n)
      logi=np.empty(n);logi[0]=rng0.uniform(.1,.9)
      for j in range(1,n):logi[j]=4*logi[j-1]*(1-logi[j-1])
      for fam in pr['families']:
       for tmode in pr['time_modes']:
        q=np.arange(n,dtype=float)+(jitter if tmode=='jittered' else 0)
        if fam=='linear':x=q/n
        elif fam=='sinusoid':x=np.sin(.12*q+rep*.13)
        elif fam=='return':x=np.exp(-(0.004+rep*.001)*q)*(1+q*.1)**(-(1.+rep*.4))
        elif fam=='logistic': x=logi.copy()
        else: x=noise.copy()
        for m in pr['m']:
         for tau in pr['tau']:
            # Explicit embedding; same representation fed to both distance contracts for isolate comparison.
            P,actual_m,actual_tau=core.f3_takens_embed(x,m=m,tau=tau)
            ck('fixed_embed_geometry',actual_m==m and actual_tau==tau and len(P)==n-(m-1)*tau)
            # Jittered time is not meaningful for the discrete map / iid; don't falsely label an altered observation.
            add(P,dict(arm='scalar',rep=rep,family=fam,n_series=n,time_mode=tmode if fam not in ('logistic','iid') else 'regular_alias',
                  tau=tau,true_dim_underlying=(None if fam=='iid' else 1),truth_embedding_dim_certified=(tmode=='regular' and fam in ('linear','sinusoid','return','logistic'))),
                  pr['theiler'],pr['k'])
    # Predictive arm: matched acquisition and support in independently generated worlds.
    pr=PROTOCOL['predictive']
    for split,count in [('dev',pr['groups_dev']),('held',pr['groups_held'])]:
      for group in range(count):
        rng=np.random.default_rng(BASE+2000000+group+(pr['split_seed_increment'] if split=='held' else 0))
        n,m=pr['n'],pr['m']
        R=rot(2,m,rng);offset=rng.uniform(0,2*np.pi);stretch=np.exp(rng.uniform(-.4,.4,size=2));width=np.exp(rng.uniform(np.log(.035),np.log(.7)))
        angle_grid=(np.arange(n)+rng.uniform(-.06,.06,n))*2*np.pi/n+offset
        angle_iid=np.sort(rng.uniform(0,2*np.pi,n))+offset
        radius=rng.uniform(1-width/2,1+width/2,n)
        for d in [1,2]:
         for acq in [0,1]:
            a=angle_grid if acq==0 else angle_iid
            rad=np.ones(n) if d==1 else radius
            P=np.column_stack((rad*np.cos(a),rad*np.sin(a)))*stretch
            P=P@R
            meta=dict(arm='prediction',split=split,group=group,true_dim=d,acq=acq)
            rr=add(P,meta,[pr['theiler']],[pr['k']])
            for row in rr:pred.append(dict(meta=meta,**row))
    return rows,pred

def features(row,variant):
    tw,lb=row['TwoNN'],row['LevinaBickel'][0]
    base=row['base']
    # Raw independent diagnostic before guard, availability, and above-m conflict separate.
    est=dict(two_raw=tw['diag']['counterfactual_raw_unqualified'],two_value=tw['value'],two_above=float(tw['above_m']),two_raw_above=float(tw['raw_above_m']),
             lb_raw=lb['diag']['counterfactual_raw_unqualified'],lb_value=lb['value'],lb_above=float(lb['above_m']),lb_raw_above=float(lb['raw_above_m']))
    x=tw['diag'];y=lb['diag'];stats1=x['log_ratio'];stats2=y['positive_inv_d']
    rat=dict(two_count=x['valid']/row['n_used'],two_tie=x['ties']/row['n_used'],two_num=x['numerator'],two_den=x['denominator'],
             two_q10=stats1['q10'],two_med=stats1['median'],two_q90=stats1['q90'],
             lb_positive=y['positive']/row['n_used'],lb_eligible=y['eligible']/row['n_used'],
             lb_med=stats2['median'],lb_mean=stats2['mean'],lb_q10=stats2['q10'],lb_q90=stats2['q90'])
    use=dict(base)
    if 'ratio' in variant:use.update(rat)
    if 'est' in variant:use.update(est)
    return [float(v) if v is not None else np.nan for v in use.values()]

def predict(pred):
    P=PROTOCOL['predictive'];out={}
    rng=np.random.default_rng(BASE+7777777)
    # fixed held group bootstrap, same groups across every comparison.
    draws=rng.integers(0,P['groups_held'],size=(P['bootstrap_reps'],P['groups_held']))
    for backend in ['native','f3']:
      R=[r for r in pred if r['backend']==backend]
      dev=[r for r in R if r['meta']['split']=='dev'];held=[r for r in R if r['meta']['split']=='held']
      ck('predictive_group_counts',len(dev)==4*P['groups_dev'] and len(held)==4*P['groups_held'])
      for target in ['geometry','acquisition']:
        y=lambda r:int(r['meta']['true_dim']==2) if target=='geometry' else r['meta']['acq']
        ydev=np.array([y(r) for r in dev]);yheld=np.array([y(r) for r in held]);gid=np.array([r['meta']['group'] for r in held])
        for model in P['models']:
            scores={};loss={}
            for variant in P['comparisons']:
                X=np.array([features(r,variant) for r in dev]);Z=np.array([features(r,variant) for r in held])
                # All fit/train only. Explicit missingness flags even when a field is never available.
                imp=SimpleImputer(strategy='median',keep_empty_features=True)
                X1=imp.fit_transform(X);Z1=imp.transform(Z)
                X1=np.column_stack((X1,np.isnan(X).astype(float)));Z1=np.column_stack((Z1,np.isnan(Z).astype(float)))
                sc=StandardScaler().fit(X1);X1=sc.transform(X1);Z1=sc.transform(Z1)
                clf=LogisticRegression(C=1,random_state=BASE,max_iter=1000) if model.startswith('logistic') else ExtraTreesClassifier(n_estimators=96,min_samples_leaf=4,random_state=BASE,n_jobs=1,max_features=1.0)
                clf.fit(X1,ydev);p=clf.predict_proba(Z1)[:,1]
                l=(p-yheld)**2;loss[variant]=np.array([l[gid==i].mean() for i in range(P['groups_held'])])
                scores[variant]=dict(brier=f(np.mean(l)),acc_balanced=f(balanced_accuracy_score(yheld,p>=.5)),
                     field_count=int(X.shape[1]),fit_group_count=P['groups_dev'],held_group_count=P['groups_held'])
            contrasts={}
            for a,b in [('base','base_est'),('base','base_ratio'),('base_ratio','base_ratio_est')]:
                dl=loss[a]-loss[b];draw_mean=dl[draws].mean(axis=1);alpha=1-P['primary_ci']
                ci=np.quantile(draw_mean,[alpha/2,1-alpha/2])
                contrasts[a+'__'+b]=dict(abs_brier_gain=f(dl.mean()),relative_gain=f(dl.mean()/loss[a].mean()),ci=[f(v) for v in ci],positive_held_groups=int((dl>0).sum()),pass_gate=bool(dl.mean()>=P['primary_margin_relative']*loss[a].mean() and ci[0]>0))
            out[backend+'__'+target+'__'+model]=dict(scores=scores,contrasts=contrasts)
    return out

def summarize(rows):
    # Counts of analytical/acquisition cells, not independent observations.
    grouped={};detail=[]
    for i,row in enumerate(rows):
        meta=row['meta'];arm=meta['arm'];m=row['m']
        for name,d,k in [('TwoNN',row['TwoNN'],0)]+[('LevinaBickel',a,a['k']) for a in row['LevinaBickel']]:
            key='__'.join(map(str,[arm,row['backend'],name,row['W'],k,meta.get('sampler',meta.get('family','all')),meta.get('quantization','none')]))
            g=grouped.setdefault(key,dict(total=0,available=0,above_m_count=0,raw_available=0,raw_above_m=0,values=[],raw_values=[],statuses=co.Counter()))
            g['total']+=1;g['statuses'][d['status']]+=1
            if d['value'] is not None:g['available']+=1;g['values'].append(d['value']);g['above_m_count']+=int(d['above_m'])
            raw=d['diag']['counterfactual_raw_unqualified']
            if raw is not None:g['raw_available']+=1;g['raw_values'].append(raw);g['raw_above_m']+=int(d['raw_above_m'])
            if d['above_m']:detail.append(dict(row_index=i,field=name,k=k,backend=row['backend'],meta=meta,value=d['value'],m=m,W=row['W'],rank=row['support']['rank']))
    for g in grouped.values():
        g['qualified_value_summary']=stats(g.pop('values'));g['raw_value_summary']=stats(g.pop('raw_values'));g['statuses']=dict(g['statuses'])
    return dict(grouped=grouped,above_examples=sorted(detail,key=lambda x:-x['value']/x['m'])[:50],total_backend_cells=len(rows),total_estimator_cells=sum(1+len(r['LevinaBickel']) for r in rows))

def save_json(path,x):
    path.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--outdir',default=str(HERE));args=ap.parse_args()
    out=Path(args.outdir);out.mkdir(parents=True,exist_ok=True)
    rows,p=run_cases()
    print('cells',len(rows),'predictive rows',len(p),flush=True)
    result=summarize(rows);result['prediction']=predict(p);result['checks']=dict(CHECKS);result['check_count']=sum(CHECKS.values())
    result['core_sha256']=PROTOCOL['monolith_sha256'];result['protocol_sha256']=hashlib.sha256((HERE/'protocol.json').read_bytes()).hexdigest()
    save_json(out/'results.json',result)
    data=(json.dumps(rows,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
    with (out/'cells.json.gz').open('wb') as fp:
        with gzip.GzipFile(filename='',mode='wb',fileobj=fp,mtime=0) as gz:gz.write(data)
    print('checks',result['check_count'],flush=True)

if __name__=='__main__':main()
