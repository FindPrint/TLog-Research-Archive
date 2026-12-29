"""S84-C: grouped holdout on UCI/NASA spectral response; not an acoustic design or D calibration."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='1'
import argparse, collections, hashlib, importlib.util, io, json, math, pathlib, sys, zipfile
import numpy as np
from sklearn import __version__ as sklearn_version
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import ExtraTreesRegressor
from scipy import __version__ as scipy_version

P=pathlib.Path(__file__).resolve().parent
PROTO=json.loads((P/'protocol.json').read_text())
REPS=('raw','st_chord','st_delta','placebo')
MODS=('ridge_poly2','extratrees')
HELD=('HELD_SETTING','HELD_CHORD')
ANCHOR=.1016
OUTS=pathlib.Path('dev'),pathlib.Path('held')

def sha(b):return hashlib.sha256(b).hexdigest()
def dump(path, obj):
    path=pathlib.Path(path);path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def read_json(path):return json.loads(pathlib.Path(path).read_text())
def gid(a,c,u):return f'{a:.1f}|{c:.4f}|{u:.1f}'
def dataset(source):
    bz=pathlib.Path(source).read_bytes()
    assert sha(bz)==PROTO['source_archive_sha256']
    with zipfile.ZipFile(io.BytesIO(bz)) as z:
        assert z.testzip() is None and z.namelist()==['airfoil_self_noise.dat']
        b=z.read('airfoil_self_noise.dat')
    assert sha(b)==PROTO['source_data_sha256']
    lines=[l.split() for l in b.splitlines() if l.strip()]
    assert len(lines)==1503 and all(len(l)==6 for l in lines)
    # Parse predictors alone before choosing split; y tokens remain opaque bytes.
    X=np.asarray([[float(t) for t in l[:5]] for l in lines])
    assert np.isfinite(X).all() and (X[:,[0,2,3,4]]>0).all()
    ids=np.asarray([gid(a,c,u) for f,a,c,u,d in X])
    groups={g:np.flatnonzero(ids==g) for g in sorted(set(ids))}
    assert len(groups)==106
    for g,ix in groups.items():
        assert len(set(X[ix,0]))==len(ix) and len(set(map(tuple,X[ix,1:])))==1
    labels={g:'HELD_CHORD' if X[ix[0],2] in (.0508,.3048) else 'DEV' for g,ix in groups.items()}
    elig=[g for g,ix in groups.items() if labels[g]=='DEV' and X[ix[0],1]!=0]
    ordered=sorted(elig,key=lambda g:sha(f'S84C-8413|{g}'.encode()))
    for g in ordered[:len(ordered)//4]:labels[g]='HELD_SETTING'
    return X,lines,groups,ids,labels

def split_ids(groups,labels,label):return [g for g in groups if labels[g]==label]
def select_ids(ids,labels,label):return np.flatnonzero(np.asarray([labels[g]==label for g in ids]))
def load_y(lines,ix):
    y=np.asarray([float(lines[i][5]) for i in ix])
    assert np.isfinite(y).all()
    return y

def features(X, rep):
    f,a,c,u,d=X.T
    lf,lc,lu,ld=np.log(f/1000),np.log(c/ANCHOR),np.log(u/39.6),np.log(d/.01)
    if rep=='raw':return np.column_stack([lf,a,lc,lu,ld])
    first={'st_chord':lf+lc-lu,'st_delta':lf+ld-lu,'placebo':lf+ld+lu}[rep]
    return np.column_stack([first,a,lc,lu,ld-lc])

def weights(ids):
    cnt=collections.Counter(ids)
    w=np.asarray([1/cnt[g] for g in ids])
    return w/w.mean()

def predict_frozen(model,X):
    if model['type']=='ridge_poly2':
        Z=(X-np.asarray(model['mean']))/np.asarray(model['scale'])
        Phi=np.prod(Z[:,None,:]**np.asarray(model['powers'])[None,:,:],axis=2)
        return Phi@np.asarray(model['coef'])+model['intercept']
    out=np.zeros(len(X))
    for tr in model['trees']:
        left,right,feat,th,val=(np.asarray(tr[k]) for k in ('left','right','feat','th','val'))
        # sklearn trees use float32 X and double thresholds.
        Z=X.astype(np.float32)
        idx=np.zeros(len(X),dtype=int)
        while True:
            active=np.flatnonzero(left[idx]!=right[idx])
            if not len(active):break
            node=idx[active]
            idx[active]=np.where(Z[active,feat[node]].astype(float)<=th[node],left[node],right[node])
        out+=val[idx]
    return out/len(model['trees'])

def fit_models(X,y,ids):
    w=weights(ids);frozen={};devscores={}
    for rep in REPS:
        xx=features(X,rep)
        scaler=StandardScaler().fit(xx,sample_weight=w)
        poly=PolynomialFeatures(2,include_bias=False)
        zz=poly.fit_transform(scaler.transform(xx))
        ridge=Ridge(alpha=10).fit(zz,y,sample_weight=w)
        rr={'type':'ridge_poly2','mean':scaler.mean_.tolist(),'scale':scaler.scale_.tolist(),
            'powers':poly.powers_.tolist(),'coef':ridge.coef_.tolist(),'intercept':float(ridge.intercept_)}
        et=ExtraTreesRegressor(n_estimators=128,min_samples_leaf=5,max_features=1.,
                               random_state=8411,n_jobs=1).fit(xx,y,sample_weight=w)
        tt={'type':'extratrees','trees':[]}
        for estimator in et.estimators_:
            tr=estimator.tree_
            tt['trees'].append({'left':tr.children_left.tolist(),'right':tr.children_right.tolist(),
                                 'feat':tr.feature.tolist(),'th':tr.threshold.tolist(),
                                 'val':tr.value[:,0,0].tolist()})
        for m,native in ((rr,ridge.predict(zz)),(tt,et.predict(xx))):
            mf=m['type']+'|'+rep
            m['xmin']=xx.min(axis=0).tolist();m['xmax']=xx.max(axis=0).tolist()
            yp=predict_frozen(m,xx)
            assert np.max(abs(native-yp))<1e-9
            frozen[mf]=m
            devscores[mf]={'equal_setting_MAE':float(np.average(abs(yp-y),weights=w)),
                           'export_max_abs_diff':float(np.max(abs(native-yp)))}
    return frozen,devscores

def evaluate(frozen,X,y,ids):
    res={};groupes=sorted(set(ids))
    for rep in REPS:
        xx=features(X,rep)
        for mod in MODS:
            key=mod+'|'+rep;m=frozen[key];yp=predict_frozen(m,xx)
            mask=np.any((xx<np.asarray(m['xmin'])-1e-12)|(xx>np.asarray(m['xmax'])+1e-12),axis=1)
            groupmae={g:float(np.mean(abs(yp[ids==g]-y[ids==g]))) for g in groupes}
            res[key]={'MAE_equal_group':float(np.mean(list(groupmae.values()))),'MAE_group':groupmae,
                      'marginal_outside_rows':int(mask.sum()),'marginal_outside_groups':int(sum(mask[ids==g].any() for g in groupes))}
    return res

def matched_rows(X,groups,labels,partition):
    # Build scale contrast, not physical coupling. Anchor is independently observed pressure
    # in DEV same incidence =0, same U/f, chord =0.1016 m.
    anchor={}
    for g,ix in groups.items():
        for i in ix:
            f,a,c,u,d=X[i]
            if a==0 and c==ANCHOR:
                assert labels[g]=='DEV'
                anchor[(f,u)]=i
    pairs=[]
    for g,ix in groups.items():
        if labels[g]!=partition:continue
        for i in ix:
            f,a,c,u,d=X[i]
            if a==0 and c!=ANCHOR and (f,u) in anchor:
                pairs.append((g,i,anchor[(f,u)],c/ANCHOR,float(u),float(c)))
    return pairs

def pair_data(pairs,lines):
    # Labels only for requested partition and DEV anchor rows.
    b=np.asarray([p[3] for p in pairs]);y=load_y(lines,[p[1] for p in pairs])-load_y(lines,[p[2] for p in pairs])
    w=weights(np.asarray([p[0] for p in pairs]))
    return b,y,w

def power_basis(b,p):return np.log(b) if p==0 else np.expm1(p*np.log(b))/p

def scaling_fit(pairs,lines):
    b,y,w=pair_data(pairs,lines)
    def fit(p):
        v=power_basis(b,p)
        beta=float(np.sum(w*v*y)/np.sum(w*v*v))
        return {'p':float(p),'beta_dB':beta,'dev_weighted_MSE':float(np.average((y-beta*v)**2,weights=w))}
    grid=[fit(i/10) for i in range(-30,31)]
    return {'zero':{'p':0.,'beta_dB':0.,'dev_weighted_MSE':float(np.average(y*y,weights=w))},
            'log':fit(0),'linear_ratio':fit(1),'free_shape':min(grid,key=lambda z:z['dev_weighted_MSE']),
            'free_grid':grid,'pair_count_train':len(pairs)}

def scaling_eval(fitted,pairs,lines):
    b,y,w=pair_data(pairs,lines);res={}
    conditions=sorted(set((p[4],p[5]) for p in pairs))
    speeds=sorted(set(p[4] for p in pairs));cs=np.asarray([(p[4],p[5]) for p in pairs])
    for name in ('zero','log','linear_ratio','free_shape'):
        m=fitted[name];pr=m['beta_dB']*power_basis(b,m['p']);err=abs(pr-y)
        cell=[{'speed':u,'chord':c,'n':int(np.all(cs==[u,c],axis=1).sum()),
              'MAE_dB':float(np.mean(err[np.all(cs==[u,c],axis=1)]))} for u,c in conditions]
        res[name]={'MAE_equal_setting':float(np.average(err,weights=w)),
                   'cells':cell,'MAE_by_speed':{str(u):float(np.mean([r['MAE_dB'] for r in cell if r['speed']==u])) for u in speeds}}
    return {'pair_count':len(pairs),'source_groups':len(set(p[0] for p in pairs)),'speed_count':len(speeds),
            'models':res,'status':'DESCRIPTIVE_ONLY_NO_D_NO_CAUSAL_INFERENCE'}

def load_engine(path):
    assert sha(pathlib.Path(path).read_bytes())==PROTO['engine_sha256']
    spec=importlib.util.spec_from_file_location('tlog_s84c',path)
    assert spec and spec.loader
    m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);return m

def metrology(engine,X,lines,groups,labels,label):
    counts=collections.Counter();records={}
    for g,ix in groups.items():
        if labels[g]!=label:continue
        ix=ix[np.argsort(X[ix,0])];y=load_y(lines,ix);axis=np.log(X[ix,0]/1000)
        r={'n':len(ix),'band_min_Hz':float(X[ix[0],0]),'band_max_Hz':float(X[ix[-1],0]),'bands_axis_is_time':False,'engine':{}}
        for backend in ('native','f3'):
            v=engine.s57_qualified_battery(y,backend=backend,order='undeclared')
            assert len(v['fields'])==29 and v['status']=='REFUSED_PREFLIGHT'
            assert all(rec['value'] is None and rec['status']=='REFUSED_PREFLIGHT' for rec in v['fields'].values())
            # The raw band count is below minimum support, no interpolation.
            r['engine'][backend]={'raw_status':v['status'],'field_count':len(v['fields']),
                                  'preflight':v['preflight']['status']}
            counts[backend+'|'+v['status']]+=1
        dt=engine.detrend_series(y,axis,method='retrospective_affine',axis_kind='scale',
             axis_unit='ln(f/1000Hz)',value_unit='dB scaled pressure level',order='ordered',
             min_support=8,gap_limit=math.log(2.01),battery=True,backend='native')
        r['detrend_status']=dt['status']
        # Record non-estimable battery regardless of descriptive trend availability.
        r['detrend_battery_status']=dt.get('battery',{}).get('status','NOT_RETURNED')
        for rep,rep_result in dt['battery']['representations'].items():
            assert rep_result['status']=='REFUSED_PREFLIGHT' and len(rep_result['fields'])==29
            assert all(x['value'] is None for x in rep_result['fields'].values())
        counts['detrend|'+dt['status']]+=1
        counts['detrend_battery|'+r['detrend_battery_status']]+=1
        records[g]=r
    return {'counts':dict(counts),'groups':records}

def flow_refusal(engine):
    # Truthful contract has no coupling or independently known D; no fake b/u/D rows.
    request={'schema':'tlog-flow-calibration-v1','contract':{'axis_kind':'length_ratio','axis_unit':'dimensionless',
        'measurement_representation':'scaled_sound_pressure_level_dB','geometry_independent':False,
        'coupling_unit':'dB scaled pressure level','coupling_source':'UCI measured acoustic level (not declared coupling)',
        'geometry_source':'chord and displacement thickness lengths, not external D anchors',
        'interaction':'acoustic wind tunnel response, no scalar renormalization declared',
        'split_provenance':'S84C grouped partition','bounds':{},
        'max_condition':None,'max_holdout_group_log_mae':None,'max_holdout_D_mae':None,'min_holdout_inverse_coverage':None},
        'train':[],'holdout':[]}
    try:engine.calibrate_scalar_flow(request)
    except ValueError as e:
        assert 'raw positive measured coupling' in str(e)
        return {'status':'REFUSED_TRUTHFUL_NON_COUPLING_CONTRACT','api_message':str(e)}
    raise AssertionError('Unexpected physical-flow acceptance')

def holm(pvals):
    ix=np.argsort(pvals);n=len(ix);adj=np.empty(n);ring=0.
    for j,k in enumerate(ix):
        ring=max(ring,min(1.,(n-j)*pvals[k]));adj[k]=ring
    return adj.tolist()

def primary(heldscores):
    arr=[]
    for part in HELD:
        for m in MODS:
            for ref,alt in PROTO['primary']['comparisons']:
                a=heldscores[part][m+'|'+ref]['MAE_group'];b=heldscores[part][m+'|'+alt]['MAE_group'];assert a.keys()==b.keys()
                v=np.asarray([a[g]-b[g] for g in sorted(a)])
                rng=np.random.default_rng(8414+len(arr))
                boot=v[rng.integers(len(v),size=(20000,len(v)))].mean(axis=1)
                sign=rng.integers(2,size=(50000,len(v)))*2-1
                observed=float(v.mean()); p=float((1+np.sum((sign*v).mean(axis=1)>=observed-1e-14))/50001)
                arr.append({'partition':part,'model':m,'reference':ref,'candidate':alt,'n_groups':len(v),
                            'MAE_gain_dB':observed,'CI95_percentile':np.quantile(boot,[.025,.975]).tolist(),
                            'p_signflip':p,'groups_improved':int((v>0).sum())})
    for item,p in zip(arr,holm([r['p_signflip'] for r in arr])):
        item['p_Holm']=p;item['gate_pass']=bool(item['MAE_gain_dB']>=.25 and item['CI95_percentile'][0]>0 and p<=.05)
    return arr

def manifest_check(base, file):
    for line in pathlib.Path(file).read_text().splitlines():
        hash_,rel=line.split('  ',1)
        assert sha((pathlib.Path(base)/rel).read_bytes())==hash_,rel

def main():
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=['dev','held'])
    ap.add_argument('--source',default=str(P/'source/airfoil.zip'))
    ap.add_argument('--engine',default=str(P/'../../s83/root/assets/TLog_V3_3_0_Universel_Candidate.py'))
    ap.add_argument('--out',type=pathlib.Path);ap.add_argument('--frozen',type=pathlib.Path,default=P/'dev/frozen.json')
    ap.add_argument('--manifest',type=pathlib.Path,default=P/'PRE_HELD.sha256')
    a=ap.parse_args();dest=a.out or P/a.phase;dest.mkdir(parents=True,exist_ok=True)
    X,lines,groups,ids,labels=dataset(a.source)
    engine=load_engine(a.engine)
    part_summary={p:{'n_groups':len(split_ids(groups,labels,p)),'n_rows':int(len(select_ids(ids,labels,p))),
                     'chords_m':sorted(set(X[select_ids(ids,labels,p),2].tolist()))} for p in ('DEV',*HELD)}
    if a.phase=='dev':
        ix=select_ids(ids,labels,'DEV');y=load_y(lines,ix);frozen,devscores=fit_models(X[ix],y,ids[ix])
        pairs=matched_rows(X,groups,labels,'DEV');scale=scaling_fit(pairs,lines)
        dump(dest/'frozen.json',{'fitted':frozen,'scaling':scale,'versions':{'python':sys.version.split()[0],'numpy':np.__version__,'scikit_learn':sklearn_version,'scipy':scipy_version},
                                'protocol_sha256':sha((P/'protocol.json').read_bytes()),
                                'script_sha256':sha(pathlib.Path(__file__).read_bytes())})
        dump(dest/'dev_summary.json',{'partition':part_summary,'group_split':labels,'training_scores':devscores,
                                      'scale_pair_counts_train':len(pairs),
                                      'metrology':metrology(engine,X,lines,groups,labels,'DEV'),
                                      'held_labels_parsed':0,'flow_contract_test':flow_refusal(engine),'physical_flow_status':'NON_ESTIMABLE_NO_RAW_COUPLING_OR_INDEPENDENT_D_LEVELS'})
    else:
        # Fail closed if preheld scripts/protocol/model bytes modified.
        manifest_check(P,a.manifest)
        fr=read_json(a.frozen)
        assert fr['script_sha256']==sha(pathlib.Path(__file__).read_bytes()) and fr['protocol_sha256']==sha((P/'protocol.json').read_bytes())
        heldscores={};met={}
        for part in HELD:
            ix=select_ids(ids,labels,part);y=load_y(lines,ix)
            heldscores[part]=evaluate(fr['fitted'],X[ix],y,ids[ix]);met[part]=metrology(engine,X,lines,groups,labels,part)
        gates=primary(heldscores)
        pairs=matched_rows(X,groups,labels,'HELD_CHORD')
        scale_eval=scaling_eval(fr['scaling'],pairs,lines)
        dump(dest/'results.json',{'partition':part_summary,'held_scores':heldscores,'primary':gates,
             'gates_pass':sum(g['gate_pass'] for g in gates),'gates_total':len(gates),
             'scale_contrasts_held':scale_eval,'metrology':met,
             'flow_contract_test':flow_refusal(engine),'flow_calibration':{'status':'NON_ESTIMABLE_NO_RAW_COUPLING_OR_INDEPENDENT_D_LEVELS','D_dyn':None,'dc':None,
              'ref4_test':'NOT_ESTIMABLE','why':'scalar positive raw coupling and independent D_anchor levels missing; frequency sweep and measured geometry != renormalization scale trajectory'},
             'physical_certification':False,'candidate_sha256':PROTO['engine_sha256'],'uses_holdout_refit':False})
    print(a.phase,part_summary,'ok')
if __name__=='__main__':main()
