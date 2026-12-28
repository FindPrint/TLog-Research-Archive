#!/usr/bin/env python3
import argparse, hashlib, importlib.util, json, math, os, sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.spatial import cKDTree
ROOT=Path(__file__).resolve().parent
PROT=json.loads((ROOT/'PROTOCOL_A.json').read_text())
SHA=PROT['monolith_sha256']
MONO=Path(os.environ.get('TLOG_MONOLITH',ROOT.parent/'root'/'TLog_V3_2_5_Universel_Candidate.py'))
K=10; CAP=420; EPS=np.finfo(float).eps
SIZES=PROT['sizes']; DIMS=PROT['dimensions']
METHODS=['native_actual','hist_actual']+[f'{s}_{m}_{a}' for s in ('full','stride','canon') for m in ('raw','std') for a in ('median','pool')]
CALS=['affine','nominal_log','used_log','inverse_used']
MON=None
def hashfile(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,obj):Path(p).write_text(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def load(p):return json.loads(Path(p).read_text())
def engine():
    global MON
    if MON is None:
        assert hashfile(MONO)==SHA
        spec=importlib.util.spec_from_file_location('tlog80_frozen',MONO); MON=importlib.util.module_from_spec(spec);sys.modules[spec.name]=MON;sys.dont_write_bytecode=True;spec.loader.exec_module(MON)
    return MON
def specs(split):
    s=PROT['split'][split];i=s['seed_first'];out=[]
    for f in s['families']:
        for d in DIMS:
            for _ in range(s['groups_per_d_per_family']):out.append((f,d,i));i+=1
    return out
def cloud(spec):
    fam,d,seed=spec;r=np.random.default_rng(seed);n=max(SIZES);m=PROT['ambient']
    if fam=='uniform_linear':
        z=r.uniform(-1,1,(n,d));a=np.column_stack([z,np.zeros((n,m-d))])
    elif fam=='student_linear':
        z=r.standard_t(4,(n,d));A=.55*np.ones((d,d))+np.diag(np.linspace(.5,1.5,d));a=np.column_stack([z@A,np.zeros((n,m-d))])
    elif fam=='sphere':
        z=r.normal(size=(n,d+1));z/=np.linalg.norm(z,axis=1,keepdims=True);a=np.column_stack([z,np.zeros((n,m-d-1))])
    elif fam=='quadratic_graph':
        z=r.uniform(-1,1,(n,d));v=r.normal(0,.7,(d,m-d));a=np.column_stack([z,(z@v)**2+.3*np.sin(z@v)])
    elif fam=='separated_mixture':
        label=r.random(n)<.35;z=r.normal(size=(n,d))*np.where(label[:,None],.28,1.05)
        a=np.column_stack([z,4*label,np.zeros((n,m-d-1))])
    elif fam=='anisotropic_sine_graph':
        z=r.uniform(-1,1,(n,d))*np.geomspace(.28,2.0,d);v=r.normal(0,1,(d,m-d));a=np.column_stack([z,.6*np.sin(z@v)+.15*np.cos(2*z@v)])
    else:raise ValueError(fam)
    rot=np.linalg.qr(r.normal(size=(m,m)))[0]
    x=(a@rot)*float(r.choice([.5,1.,3.,10.]))+r.normal(0,.3,m)
    return np.ascontiguousarray(x,dtype='<f8')
def canonical(x,cap):
    x=np.array(x,dtype='<f8',order='C',copy=True);x[x==0]=0.
    keys=[(hashlib.sha256(row.tobytes()).digest(),row.tobytes(),i) for i,row in enumerate(x)]
    idx=[v[2] for v in sorted(keys,key=lambda q:(q[0],q[1]))[:cap]]
    return x[idx]
def dig(x):return hashlib.sha256(np.ascontiguousarray(x,dtype='<f8').tobytes()).hexdigest()
def std_cols(x):
    # same per-column scaling algebra as frozen f3_zscore_1d
    maxabs=np.max(np.abs(x),axis=0);keep=maxabs>0
    z=x[:,keep]/maxabs[keep];z-=np.mean(z,axis=0);s=np.std(z,axis=0);keep=s>0
    return z[:,keep]/s[keep]
def factorized(x,metric):
    m=x.shape[1];scale=float(np.ptp(x,axis=0).max())
    z=x if metric=='raw' else std_cols(x)
    out={}
    if not z.shape[1] or len(z)<K+3 or scale<=0:
        return {a:{'value':None,'status':'NON_ESTIMABLE_INPUT'} for a in ('median','pool')}
    dist=cKDTree(z).query(z,k=K+1)[0][:,1:]
    radius=64*EPS*scale if metric=='raw' else 0.0
    ok=np.isfinite(dist).all(1)&(dist[:,0]>radius)
    d=dist[ok]
    if len(d)>=1:
        lg=np.log(d[:,-1:])-np.log(d[:,:-1]);s=np.sum(lg,axis=1)
        tol=64*EPS*np.maximum(1.,np.max(np.abs(lg),axis=1))*(K-1)
    else:s=np.empty(0);tol=np.empty(0)
    for agg in ('median','pool'):
        if agg=='median':
            good=s>tol;v=s[good]/(K-1);valid=len(d)>=10 and len(v)>=5 and 2*len(v)>len(d)
            raw=float(np.median(1/v)) if valid else None; conflict=valid and raw>4*m and np.median(v)<1/(4*m)
        else:
            good=s>64*EPS*K;v=s[good];valid=len(v)>=max(8,math.ceil(len(z)/2))
            raw=float((K-1)/np.mean(v)) if valid else None;conflict=valid and raw>4*m and np.median(v)<(K-1)/(4*m)
        out[agg]={'value':raw if valid and not conflict and np.isfinite(raw) and raw>0 else None,
                 'status':'AVAILABLE_DESCRIPTIVE' if valid and not conflict and np.isfinite(raw) and raw>0 else 'NON_ESTIMABLE_MODEL_GUARD',
                 'eligible':int(len(d)), 'positive':int(len(v))}
    return out
def actual(x):
    mon=engine();a=mon.levina_bickel_cloud_detail(x,k=K);b=mon.s47_f3_levina_bickel_detail(x,k=K,theiler=0)
    return {'native_actual':{'value':a['value'],'status':a['status'],'used':len(x)},
            'hist_actual':{'value':b['value'],'status':b['status'],'used':int(b['points_after_subsampling'])}}
def measures(x):
    out=actual(x)
    subsets={'full':canonical(x,len(x)),'stride':x[::math.ceil(len(x)/CAP)],'canon':canonical(x,min(CAP,len(x)))}
    for s,p in subsets.items():
        for m in ('raw','std'):
            for a,r in factorized(p,m).items():
                out[f'{s}_{m}_{a}']={**r,'used':len(p)}
    return out
def one(spec):
    fam,d,seed=spec;x=cloud(spec);r=np.random.default_rng(seed+100000)
    views=[]
    for n in SIZES:
        p=x[:n];original=measures(p);orders={}
        for name,q in [('reverse',p[::-1]),('permute',p[r.permutation(n)])]:
            act=actual(q);can=canonical(q,min(n,CAP));full=canonical(q,n)
            order={'native_actual':act['native_actual'],'hist_actual':act['hist_actual'],'canon_digest':dig(can),'full_digest':dig(full)}
            for agg,v in factorized(can,'std').items():
                order[f'canon_std_{agg}']={**v,'used':len(can)}
            orders[name]=order
        views.append({'n':n,'cloud_sha256':dig(p),'original':original,'orders':orders,'canon_digest':dig(canonical(p,min(CAP,n))),'full_digest':dig(canonical(p,n))})
    p=x[:768];span=float(np.ptp(p,axis=0).max());q=p+np.random.default_rng(seed+300000).normal(0,.015*span,p.shape)
    return {'family':fam,'d_true':d,'seed':seed,'views':views,'noise_768':{'cloud_sha256':dig(q),'noise_sd':.015*span,'measurements':measures(q)}}
def groups(split,workers):
    jobs=specs(split)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(one,jobs))
def design(v,n,used,kind):
    if kind=='affine':return [1.,v]
    term={'nominal_log':math.log(n/CAP),'used_log':math.log(used/CAP),'inverse_used':CAP/used}[kind]
    return [1.,v,term]
def fit(groups):
    out={}
    for m in METHODS:
        out[m]={}
        for k in CALS:
            rows=[(design(e['value'],v['n'],e['used'],k),g['d_true']) for g in groups for v in g['views'] if (e:=v['original'][m])['value'] is not None]
            X=np.array([s[0] for s in rows]);y=np.array([s[1] for s in rows]);coef,_,rank,_=np.linalg.lstsq(X,y,rcond=None)
            out[m][k]={'coef':coef.tolist() if rank==X.shape[1] and coef[1]>0 else None,'rank':int(rank),'n_views':len(y)}
    return out
def predict(e,n,co,k):
    if e['value'] is None or co[k]['coef'] is None:return None
    return float(np.dot(co[k]['coef'],design(e['value'],n,e['used'],k)))
def loss(v,d):return 2.0 if v is None else abs(v-d)
def stats(v):
    v=np.asarray(v);r=np.random.default_rng(8008101)
    boots=r.choice(v,size=(20000,len(v)),replace=True).mean(1);s=r.choice([-1.,1.],size=(19999,len(v)))*v
    return {'gain':float(v.mean()),'ci95':np.quantile(boots,[.025,.975]).tolist(),'p':float((1+np.count_nonzero(s.mean(1)>=v.mean()))/20000),'groups':len(v)}
def holm(ps):
    ix=sorted(range(len(ps)),key=lambda i:ps[i]);out=[0.]*len(ps);prev=0.
    for j,i in enumerate(ix):
        prev=max(prev,min(1.,ps[i]*(len(ps)-j)));out[i]=prev
    return out
def temporal():
    mon=engine();results=[]
    for n in (419,420,421,422,768):
        t=np.arange(n,dtype=float);x=np.column_stack([np.cos(.08*t),np.sin(.08*t),.4*np.cos(.051*t)])
        stride=math.ceil(n/CAP);sub=x[::stride];idx=np.arange(n)[::stride];z=std_cols(sub);ref=np.sqrt(np.sum((z[:,None,:]-z[None,:,:])**2,axis=2))
        th=9;mask=np.abs(idx[:,None]-idx[None,:])<=th;ref[mask]=np.inf
        got=mon.f3_pairwise_distances_with_theiler(x,theiler=th)
        # exact exclusions use original index differences
        same=np.array_equal(np.isinf(got),mask)
        err=float(np.max(np.abs(got[~mask]-ref[~mask])))
        kept=np.sort(got,axis=1)[:,:K]
        lb=mon.s47_f3_levina_bickel_detail(x,k=K,theiler=th)
        d=kept[np.isfinite(kept).all(1)&(kept[:,0]>0)]
        sums=np.sum(np.log(d[:,-1:])-np.log(d[:,:-1]),axis=1);sums=sums[sums>64*EPS*K]
        manual=float((K-1)/np.mean(sums))
        # full ordered trajectory with original sample times, not canonical unordered
        fullz=std_cols(x);fullmask=np.abs(np.arange(n)[:,None]-np.arange(n)[None,:])<=th
        fd=np.sqrt(np.sum((fullz[:,None]-fullz[None,:])**2,axis=2));fd[fullmask]=np.inf
        d=np.sort(fd,axis=1)[:,:K];d=d[np.isfinite(d).all(1)&(d[:,0]>0)];fs=np.sum(np.log(d[:,-1:])-np.log(d[:,:-1]),axis=1);fs=fs[fs>64*EPS*K]
        results.append({'n':n,'used':len(sub),'stride':stride,'theiler':th,'mask_exact':bool(same),'max_finite_distance_error':err,'historical_excluded_pairs':int(mask.sum()),'full_excluded_pairs':int(fullmask.sum()),'historical_lb':lb['value'],'independent_historical_lb':manual,'full_ordered_lb':float((K-1)/np.mean(fs)),'check':bool(same and err<1e-12 and lb['value'] is not None and abs(lb['value']-manual)<1e-12)})
    return results
def evaluate(gs,f):
    preds={};nmeta=[];order_rows=[];noisy=[]
    for g in gs:
        seed=str(g['seed']);d=g['d_true'];preds[seed]=[]
        for v in g['views']:
            n=v['n'];row={'n':n,'predictions':{}}
            for m in METHODS:
                e=v['original'][m];row['predictions'][m]={'raw':e['value'],**{k:predict(e,n,f[m],k) for k in CALS}}
            preds[seed].append(row)
            for name,o in v['orders'].items():
                rowo={'seed':g['seed'],'d_true':d,'family':g['family'],'n':n,'order':name,'canonical_digest_equal':o['canon_digest']==v['canon_digest'],'full_digest_equal':o['full_digest']==v['full_digest']}
                for m in ('native_actual','hist_actual','canon_std_pool','canon_std_median'):
                    a=v['original'][m];b=o[m];aa=a['value'];bb=b['value']
                    p=predict(a,n,f[m],'inverse_used');q=predict(b,n,f[m],'inverse_used')
                    rowo[m]={'same_status':a['status']==b['status'],'raw_delta':None if aa is None or bb is None else abs(aa-bb),'cal_delta':None if p is None or q is None else abs(p-q),'raw_ref4_flip':None if aa is None or bb is None else ((aa-4)*(bb-4)<0),'cal_band_flip':None if p is None or q is None else ((abs(p-4)<=.25)!=(abs(q-4)<=.25)),'used_original':a['used'],'used_order':b['used']}
                order_rows.append(rowo)
            nmeta.append({'n':n,'used_hist':v['original']['hist_actual']['used'],'used_canon':v['original']['canon_std_pool']['used'],'used_full':n})
        v=next(v for v in g['views'] if v['n']==768);nd=g['noise_768']['measurements']
        noisy.append({'seed':g['seed'],'d_true_latent':d,'families':g['family'],'original':{m:predict(v['original'][m],768,f[m],'inverse_used') for m in METHODS},'noisy':{m:predict(nd[m],768,f[m],'inverse_used') for m in METHODS}})
    return preds,order_rows,noisy,nmeta
def summarise(gs,preds,orders,noisy,nmeta):
    truth=np.array([g['d_true'] for g in gs]);families=np.array([g['family'] for g in gs])
    ag={};av={};raw={}
    for m in METHODS:
      for k in ['raw']+CALS:
        arr=np.array([[np.nan if (val:=v['predictions'][m][k]) is None else val for v in preds[str(g['seed'])]] for g in gs])
        ag[m+'|'+k]=np.where(np.isfinite(arr),np.abs(arr-truth[:,None]),2.).mean(1);av[m+'|'+k]=np.isfinite(arr)
        raw[m+'|'+k]=arr
    metrics={}
    for key,arr in raw.items():
        good=np.isfinite(arr);err=np.abs(arr-truth[:,None]);m=ag[key]
        metrics[key]={'mean_loss_refusal2':float(m.mean()),'coverage':float(good.mean()),'available_mae':float(err[good].mean()) if good.any() else None,
            'd2_loss':float(m[truth==2].mean()),'family_losses':{f:float(m[families==f].mean()) for f in sorted(set(families))},
            'size_loss':np.where(good,err,2.).mean(0).tolist()}
    g1=[('G1','native_actual|inverse_used','canon_std_pool|inverse_used',.05),('G2','hist_actual|inverse_used','canon_std_pool|inverse_used',.05),('G3','native_actual|inverse_used','full_std_pool|inverse_used',.05),('G4','canon_std_pool|nominal_log','canon_std_pool|inverse_used',.02)]
    gates={}
    pp=[stats(ag[l]-ag[r]) for _,l,r,_ in g1]
    for (k,l,r,margin),st,h in zip(g1,pp,holm([v['p'] for v in pp])):
        gates[k]={**st,'baseline':l,'candidate':r,'margin':margin,'holm':h,'pass':bool(st['ci95'][0]>margin and h<=.05)}
    key='canon_std_pool|inverse_used';base='native_actual|inverse_used';gain=ag[base]-ag[key];strata={f:families==f for f in sorted(set(families))};strata['d2']=truth==2
    famstats={f:stats(gain[mask]) for f,mask in strata.items()};gates['G5']={'strata':famstats,'pass':all(s['ci95'][0]>-.05 for s in famstats.values())}
    cs={f:{m:float(av[m][mask].mean()) for m in (key,base)} for f,mask in {'all':np.ones(len(gs),bool),**strata}.items()};gates['G6']={'coverage':cs,'pass':all(v>=.95 for a in cs.values() for v in a.values())}
    temp=temporal();viol=[o for o in orders if not(o['canonical_digest_equal'] and o['full_digest_equal'] and o['canon_std_pool']['same_status'] and o['canon_std_pool']['raw_delta'] in (0.,None) and o['canon_std_median']['same_status'] and o['canon_std_median']['raw_delta'] in (0.,None))]
    gates['G7']={'order_checks':len(orders),'violations':len(viol),'temporal_checks':len(temp),'pass':not viol and all(t['check'] for t in temp)}
    arr=raw[key];inside=np.isfinite(arr)&(abs(arr-4)<=.25);q=truth==4;gates['G8']={'true_d4_inside':int(inside[q].sum()),'true_d4_views':int(inside[q].size),'outside_d4_inside':int(inside[~q].sum()),'outside_d4_views':int(inside[~q].size),'pass':bool(inside[q].mean()>=.8 and inside[~q].mean()<=.05)}
    order_summary={}
    for n in SIZES:
      order_summary[str(n)]={}
      for m in ('native_actual','hist_actual','canon_std_pool'):
        a=[o[m] for o in orders if o['n']==n];deltas=[b['cal_delta'] for b in a if b['cal_delta'] is not None];rawdelta=[b['raw_delta'] for b in a if b['raw_delta'] is not None]
        order_summary[str(n)][m]={'compared':len(deltas),'max_cal_delta':float(max(deltas)) if deltas else None,'max_raw_delta':float(max(rawdelta)) if rawdelta else None,'median_cal_delta':float(np.median(deltas)) if deltas else None,'cal_delta_gt025':sum(x>.25 for x in deltas),'raw_sign_flips':sum(bool(x['raw_ref4_flip']) for x in a),'cal_band_flips':sum(bool(x['cal_band_flip']) for x in a),'used_hist_or_other':a[0]['used_original']}
    ns={}
    for m in METHODS:
        dd=np.array([abs(r['noisy'][m]-r['original'][m]) for r in noisy if r['noisy'][m] is not None and r['original'][m] is not None])
        ns[m]={'n_pairs':len(dd),'median_delta':float(np.median(dd)) if len(dd) else None,'max_delta':float(dd.max()) if len(dd) else None}
    return {'gates':gates,'pass_count':sum(bool(s['pass']) for s in gates.values()),'groups':len(gs),'observational_views':len(nmeta),'metrics':metrics,'order':order_summary,'noise_768_sensitivity':ns,'temporal_witness':temp,'adoption':all(s['pass'] for s in gates.values())}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=['dev','held','replay']);ap.add_argument('--workers',type=int,default=2);ap.add_argument('--out',type=Path);args=ap.parse_args()
    if args.phase=='dev':
        assert hashfile(MONO)==SHA
        p=args.out or ROOT/'dev';p.mkdir(parents=True,exist_ok=True);gs=groups('DEV',args.workers);f=fit(gs);dump(p/'groups.json',gs);dump(p/'fit.json',f);print('DEV',len(gs),'methods',len(METHODS),'calibrations',len(CALS))
    elif args.phase=='held':
        assert (ROOT/'PRIVATE_GO.txt').exists(), 'Explicit parent remote checkpoint GO required'
        p=args.out or ROOT/'held';p.mkdir(parents=True,exist_ok=True)
        f=load(ROOT/'dev'/'fit.json');gs=groups('HELD',args.workers)
        preds,orders,noisy,nmeta=evaluate(gs,f);s=summarise(gs,preds,orders,noisy,nmeta)
        for k,obj in [('groups',gs),('predictions',preds),('order',orders),('noise',noisy),('summary',s)]:dump(p/(k+'.json'),obj)
        print('HELD',len(gs),'gates',s['pass_count'],len(s['gates']))
    else:
        p=args.out or ROOT/'replay';p.mkdir(parents=True,exist_ok=True)
        # exact, independent re-render witnesses spanning all DEV/HELD families; not a refit
        gs0=load(ROOT/'dev'/'groups.json');gs1=load(ROOT/'held'/'groups.json')
        chosen=[next(g for g in gs0+gs1 if g['family']==f) for f in PROT['split']['DEV']['families']+PROT['split']['HELD']['families']]
        ss=[(g['family'],g['d_true'],g['seed']) for g in chosen]
        with ProcessPoolExecutor(max_workers=args.workers) as pool:rows=list(pool.map(one,ss))
        assert rows==chosen
        # independent re-evaluate frozen predictions & inference
        preds,orders,noisy,nmeta=evaluate(gs1,load(ROOT/'dev'/'fit.json'));s=summarise(gs1,preds,orders,noisy,nmeta)
        for k,obj in [('predictions',preds),('order',orders),('noise',noisy),('summary',s)]:
            dump(p/(k+'.json'),obj);assert hashfile(p/(k+'.json'))==hashfile(ROOT/'held'/(k+'.json'))
        dump(p/'replay_summary.json',{'exact_groups':len(rows),'exact_views':len(rows)*len(SIZES),'equal_result_files':4,'passed':True})
if __name__=='__main__':main()
