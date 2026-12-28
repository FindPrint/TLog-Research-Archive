"""Independent serialized feature ordering, oracle, fits and gates audit; no s76a import."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import ast,bisect,hashlib,json,math,pathlib
import numpy as np
HERE=pathlib.Path(__file__).resolve().parent
P=json.loads((HERE/'protocol.json').read_text())
W=P['windows'];H=P['horizons'];S=P['sensor_views']
SIMPLE=('mean','std','median','mad','range','q10','q90','diff_std','lag1','diff_abs','net_change','half_level_shift','positive_fraction','finite_fraction')
STATUSES=('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY','NON_ESTIMABLE','REFUSED_PREFLIGHT')
def load(n):return json.loads((HERE/n).read_text())
def sha(n):return hashlib.sha256((HERE/n).read_bytes()).hexdigest()
def registry():
    for node in ast.parse((HERE/'monolith.py').read_text()).body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='V25_BATTERY_CLASSES' for t in node.targets):
            return list(ast.literal_eval(node.value).values())
    raise AssertionError
GROUPS=registry();NAMES=sum([list(g) for g in GROUPS],[])
assert len(NAMES)==29
def v(r,w,s):return r['views'][S.index(s)*len(W)+W.index(w)]
def cols(view,spec):
    d=dict(zip(('S:'+n for n in SIMPLE),view['simple']))
    for n,f in view['qualified']['fields'].items():
        vv=f['value'];raw=[vv,vv is None] if f['kind']=='numeric' else [vv==c for c in spec['categories']]+[vv is None]
        for i,c in enumerate(raw):d[f'RAW:{n}:{i}']=c
        if f['kind']=='numeric':
            for family in P['ref_families']:
                pool=spec['refs'][view['sensor']][family][n]
                lo=bisect.bisect_left(pool,vv) if vv is not None else 0;hi=bisect.bisect_right(pool,vv) if vv is not None else 0
                d[f'C7:{n}:{family}']=(.5*(lo+hi)+.5)/(len(pool)+1) if pool and vv is not None else None
        sup=f['known_support'] if isinstance(f['known_support'],dict) else {}
        first=lambda keys:next((sup[k] for k in keys if isinstance(sup.get(k),(int,float)) and math.isfinite(sup[k])),None)
        a=[f['status']==st for st in STATUSES]+[first(ks) for ks in [('n_used','n_observations','n_raw'),('vectors','n_vectors','n_embedded'),('m','m_embed'),('tau',)]]+[f.get('support_qualification') in ('AVAILABLE_LOCAL_DESCRIPTIVE','AVAILABLE_POINT')]
        for i,c in enumerate(a):d[f'C8:{n}:{i}']=c
    d['C8:input_pass']=view['quality_pass']
    return d
def schema(spec):
    s=['S:'+n for n in SIMPLE];raw={n:[f'RAW:{n}:{i}' for i in range(len(spec['categories'])+1 if n=='SpectralRegime' else 2)] for n in NAMES}
    ranks={n:[f'C7:{n}:{fam}' for fam in P['ref_families']] if n!='SpectralRegime' else [] for n in NAMES}
    qual=[f'C8:{n}:{i}' for n in NAMES for i in range(10)]+['C8:input_pass']
    return s,raw,ranks,qual,s+sum(raw.values(),[])+sum(ranks.values(),[])+qual
def mode_keys(s,raw,ranks,qual,w):
    rr=sum(raw.values(),[]);r7=sum(ranks.values(),[]);c6=sum([raw[n] for n in GROUPS[3]],[]);rank6=sum([ranks[n] for n in GROUPS[3]],[])
    modes=dict(SIMPLE=s,RAW29=s+rr,C6=s+c6,DROP_C6=s+[k for k in rr if k not in c6],C6_RANK=s+c6+rank6,C7=s+rr+r7,C8=s+rr+qual,H8=s+rr+r7+qual)
    for n in NAMES:modes['FIELD_'+n]=s+raw[n]
    for i,g in enumerate(GROUPS):
        sub=sum([raw[n] for n in g],[]);modes['CLASS_'+str([2,3,5,6][i])]=s+sub;modes['DROP_'+str([2,3,5,6][i])]=s+[k for k in rr if k not in sub]
    rng=np.random.default_rng([7610117,45,w])
    for i in range(16):modes[f'PSEUDO_{i:02}']=s+sum([raw[n] for n in rng.choice(NAMES,len(GROUPS[3]),replace=False)],[])
    return modes
def oracle(row):
    fam=row['family'];gid=row['gid'];split=row['split'];p=row['params'];expected_label=int(P['mechanisms_'+split].index(fam)<2)
    assert row['truth']==expected_label
    if fam.startswith('skew'):
        z=p['p'];value=-z*math.log(z)-(1-z)*math.log(1-z);assert math.isclose(value,row['exact_lyap'],abs_tol=1e-13)
        rng=np.random.default_rng([P['namespaces'][split],gid]);rng.uniform(.30,.45) if fam=='skew_left' else rng.uniform(.55,.70);state=rng.uniform(.015,.985)
        logs=[]
        for i in range(512):
            if state<z:logs.append(math.log(1/z));state=state/z
            else:logs.append(math.log(1/(1-z)));state=(1-state)/(1-z)
        expected=[sum(logs[256:256+h])/h for h in H]
    elif fam=='beta_map':
        val=math.log(p['beta']);assert row['exact_lyap']==val;expected=[val]*3
    elif fam=='chebyshev3':
        assert row['exact_lyap']==math.log(3);rng=np.random.default_rng([P['namespaces'][split],gid]);state=math.cos(rng.uniform(0,np.pi));logs=[]
        for i in range(512):
            logs.append(math.log(max(abs(12*state*state-3),np.finfo(float).tiny)));state=min(1.,max(-1.,4*state**3-3*state))
        expected=[sum(logs[256:256+h])/h for h in H]
    elif fam.startswith('rotation'):assert row['exact_lyap']==0.;expected=[0.]*3
    elif fam.startswith('nonnormal'):
        mat=np.array(p['matrix']);assert math.isclose(row['exact_lyap'],math.log(max(abs(np.linalg.eigvals(mat)))),abs_tol=1e-13)
        expected=[math.log(np.linalg.svd(np.linalg.matrix_power(mat,h),compute_uv=False)[0])/h for h in H]
    else:
        assert row['exact_lyap'] is None and row['finite_future_expansion'] is None;return
    assert np.allclose(expected,row['finite_future_rate'],rtol=1e-12,atol=1e-12)
    assert [int(z>1e-10) for z in expected]==row['finite_future_expansion']
def checks():
    fit=load('fit.json');dev,ref,held=[load(n+'.json') for n in ['DEV','REF','HELD']];pred=load('predictions.json');report=load('results.json')
    assert sha('monolith.py')==P['source_sha256'];assert fit['source_sha']==sha('monolith.py') and fit['protocol_sha']==sha('protocol.json') and fit['script_sha']==sha('s76a.py')
    for bank in (dev,held):
        for row in bank:oracle(row)
    maxerr=0.;maxkkt=0.;models=0;count=0
    y=np.array([r['truth'] for r in dev for s in S]);ok=np.array([r['finite_future_expansion'] is not None for r in dev for s in S])
    z=np.array([r['finite_future_expansion'] for r in dev for s in S if r['finite_future_expansion'] is not None])
    heldtruth=np.array([r['truth'] for r in held]);heldok=np.array([r['finite_future_expansion'] is not None for r in held]);heldfinite=np.array([r['finite_future_expansion'] for r in held if r['finite_future_expansion'] is not None])
    for w in W:
        q=fit['windows'][str(w)];spec=q['spec'];s,raw,ranks,qual,keys=schema(spec);assert keys==q['keys']
        cats=sorted({v(r,w,j)['qualified']['fields']['SpectralRegime']['value'] for r in dev for j in S}-{None});assert cats==spec['categories']
        for sensor in S:
            for family in P['ref_families']:
                for n in NAMES:
                    pool=sorted([v(r,w,sensor)['qualified']['fields'][n]['value'] for r in ref if r['family']==family and n!='SpectralRegime' and v(r,w,sensor)['qualified']['fields'][n]['value'] is not None])
                    assert pool==spec['refs'][sensor][family][n]
        def raw_matrix(bank):
            mat=[]
            for r in bank:
                for sensor in S:
                    data=cols(v(r,w,sensor),spec);assert set(data)==set(keys);mat.append([float(data[k]) if data[k] is not None else np.nan for k in keys])
            return np.array(mat)
        DEV=raw_matrix(dev);HELD=raw_matrix(held);pp=q['pp']
        for i,c in enumerate(DEV.T):
            a=c[np.isfinite(c)]
            if len(a)==0:assert pp['center'][i]==0 and pp['scale'][i]==1 and not pp['active'][i];continue
            sd=a.std();floor=max(64*np.spacing(max(1,float(np.max(abs(a))))),1e-10*max(1,float(np.max(abs(a)))))
            assert math.isclose(pp['center'][i],float(np.median(a)),abs_tol=1e-12,rel_tol=1e-12)
            assert pp['active'][i]==bool(sd>floor)
            assert math.isclose(pp['scale'][i],float(sd if sd>floor else 1.),abs_tol=1e-12,rel_tol=1e-12)
        def scaled(mat):
            ans=np.where(np.isfinite(mat),(mat-np.array(pp['center']))/np.array(pp['scale']),0.);ans[:,~np.array(pp['active'],bool)]=0.;return np.clip(ans,-12,12)
        X=scaled(DEV);T=scaled(HELD);modes=mode_keys(s,raw,ranks,qual,w);assert set(modes)==set(q['fits'])
        for n,ks in modes.items():
            idx=[keys.index(k) for k in ks]
            for target,Y,mask in [('chaos',y,np.ones(len(y),bool)),('expansion',z,ok)]:
                ff=q['fits'][n][target];assert ff['idx']==idx and ff['weights']==[1.]*len(idx)
                Xs=X[mask][:,idx];coef=np.array(ff['coef']);b=np.array(ff['intercept']);err=Xs@coef+b-Y
                kkt=float(np.max(np.abs(Xs.T@err+8*coef)));maxkkt=max(maxkkt,kkt);assert kkt<1e-7
                assert np.max(abs(err.mean(axis=0)))<1e-10
                observed=np.array(pred[str(w)][n][target]);got=np.clip(T[:,idx]@coef+b,1e-6,1-1e-6).reshape(observed.shape)
                delta=float(np.max(abs(observed-got)));maxerr=max(maxerr,delta);assert delta<1e-11;models+=1;count+=got.size
                if target=='chaos':
                    assert np.allclose(np.mean((got-heldtruth[:,None])**2,axis=0),report['scores'][str(w)][n]['chaos_brier_by_sensor'])
                    assert np.array_equal(np.sum((got>=.5)!=heldtruth[:,None],axis=0),report['scores'][str(w)][n]['chaos_errors_by_sensor'])
                else:
                    g=got[heldok];assert np.allclose(np.mean((g-heldfinite[:,None,:])**2,axis=0),report['scores'][str(w)][n]['expansion_brier_by_sensor_horizon'])
    q=pred[str(P['primary_window'])];loss={n:np.mean((np.array(p['chaos'])-heldtruth[:,None])**2,axis=1) for n,p in q.items()}
    for i,(left,right) in enumerate([('SIMPLE','RAW29'),('DROP_C6','RAW29'),('C6','C6_RANK')]):
        assert math.isclose(float(np.mean(loss[left]-loss[right])),report['gates'][i]['gain'],abs_tol=1e-13)
    quality=np.array([[v(r,P['primary_window'],s)['quality_pass'] for s in S] for r in held])
    pred8=np.array(q['H8']['chaos']);nx=int(quality.sum());c=np.zeros(pred8.size,bool);c[np.argsort(-np.abs(pred8-.5).ravel(),kind='stable')[:nx]]=True;c=c.reshape(pred8.shape)
    er=(pred8>=.5)!=heldtruth[:,None];assert report['gates'][3]['risk_confidence']==float(er[c].mean()) and report['gates'][3]['risk_metrology']==float(er[quality].mean())
    gain=float(np.mean((pred8-heldtruth[:,None])[c]**2)-np.mean((pred8-heldtruth[:,None])[quality]**2));assert math.isclose(gain,report['gates'][3]['gain'],abs_tol=1e-12)
    result=dict(passed=True,fit_sha256=sha('fit.json'),models_checked=models,predictions_checked=count,max_kkt=maxkkt,max_prediction_delta=maxerr,oracle_groups=len(dev)+len(held),primary_gains_recomputed=4,held_refit=False)
    (HERE/'audit.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(result)
if __name__=='__main__':checks()
