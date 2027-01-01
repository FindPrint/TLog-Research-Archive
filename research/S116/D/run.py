#!/usr/bin/env python3
"""Source-pinned exploratory FRAP pilot, no raw data in public results."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
import argparse, hashlib, json, math, warnings, importlib.util, sys
from pathlib import Path
from collections import Counter
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from sklearn.linear_model import Ridge
from sklearn.ensemble import ExtraTreesRegressor
FAMILIES={
    'C2':['Higuchi','Katz','Petrosian','Sevcik','BoxCounting','DFA_Dim','PermutationEntropy'],
    'C3':['CorrelationD2','InformationD1','TwoNN','VisibilityGraph','FisherInfo'],
    'C5':['LevinaBickel','PCAIntrinsic95','LocalPCA','GraphDimension','MFA_Dim','LZ76_Witness'],
    'C6':['SpectralBeta','SpectralR2','SpectralDimension','SpectralDimensionBruteInfo','SpectralRegime','Hurst','HurstRS_Raw','SampleEn','MaxLyapunov','MultifractalDeltaAlpha','SingularityFmax']}
NAMES=sum(FAMILIES.values(),[])
SOURCE_SHA='072190027c71495ddd93fc852513642f1624c87621258058809530bb04c1cb45'
CORE_SHA='8c5293e6cbb758c1d6ed498fdcf310a94547f7009aaaf76e4727dd33066673be'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def export(p,x): Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def import_core(p):
    assert sha(p)==CORE_SHA
    spec=importlib.util.spec_from_file_location('tlog_s116',p)
    mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod)
    return mod
def lag(x):
    x=np.asarray(x); a=x[:-1]; b=x[1:]
    if np.std(a)==0 or np.std(b)==0:return None
    return float(np.corrcoef(a,b)[0,1])
def exponential(t,x,tt):
    # Optimize from a fixed deterministic initial scale; bounded rate avoids overflow.
    u=t-t[0]; span=max(float(u[-1]),1e-12)
    r=least_squares(lambda h:h[0]-h[1]*np.exp(-h[2]*u)-x,
                    [float(x[-1]),max(.001,float(x[-1]-x[0])),1/span],
                    bounds=([-np.inf,0,1e-9],[np.inf,np.inf,1e6]),max_nfev=3000)
    if not r.success or not np.isfinite(r.x).all(): return None,None,None
    c,a,k=r.x
    return float(c-a*np.exp(-k*(tt-t[0]))),float(k),float(a)
def gather(path,core):
    assert sha(path)==SOURCE_SHA
    df=pd.read_csv(path)
    rows=[]; refusals=Counter()
    for (condition,exp,cell),g in df.groupby(['carbonsource','experiment','cellno'],sort=True):
        g=g.sort_values('measurement_count'); t=g.recovery_time.to_numpy(float)
        key=f'{condition}|{exp}|{cell}'
        if len(g)!=100 or not np.array_equal(g.measurement_count,np.arange(1,101)):
            refusals['support_count']+=1; continue
        pre=t<0; post=t>=0
        if pre.sum()!=5 or post.sum()!=95 or np.any(np.diff(t)<=0):
            refusals['support_order']+=1;continue
        pt=t[post];dt=float(np.median(np.diff(pt)));jitter=float(np.max(np.abs(np.diff(pt)-dt))/dt)
        if jitter>.001:refusals['cadence']+=1;continue
        ni=(g.raw_int_nucleus-g.raw_int_background).to_numpy(float)
        re=(g.raw_int_reference-g.raw_int_background).to_numpy(float)
        b=float(np.mean(ni[pre]));r=float(np.mean(re[pre]))
        if not (np.isfinite(ni).all() and np.isfinite(re).all() and b>0 and r>0 and np.all(re>0)):
            refusals['raw_reference_support']+=1;continue
        x=(ni[post]/b)/(re[post]/r)
        if not np.isfinite(x).all():refusals['normalization']+=1;continue
        xx=x[:48];tx=pt[:48];tt=float(np.median(pt[-15:]))
        target=float(np.median(x[-15:]))
        # Forecast target only from prefix and acquisition schedule; no global correction.
        pred,k,a=exponential(tx,xx,tt)
        area_cell=float(np.median(g.area_cell[pre]));area_n=float(np.median(g.area_nucleus[pre]))
        ratio=(area_n/area_cell if np.isfinite(area_cell) and area_cell>0 and np.isfinite(area_n) else None)
        slope,inter=np.polyfit(tx,xx,1)
        base={'condition':str(condition),'dt':dt,'target_time':tt,'area_ratio':ratio,
              'last':float(xx[-1]),'first':float(xx[0]),'median5':float(np.median(xx[-5:])),
              'mean':float(np.mean(xx)),'sd':float(np.std(xx,ddof=1)),
              'acf1':lag(xx),'acf1_residual':lag(xx-(slope*tx+inter)),
              'linear_slope':float(slope),'difference_mean':float(np.mean(np.diff(xx))),
              'monoexp_forecast':pred}
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            battery=core.s57_qualified_battery(xx,backend='f3',order='ordered_time',
                     dt=dt,clock_provenance='author measured recovery_time seconds; cadence jitter < 0.001; no interpolation')
        assert len(battery['fields'])==29 and set(battery['fields'])==set(NAMES)
        f={n:v['value'] if v['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY') else None
           for n,v in battery['fields'].items()}
        status={n:v['status'] for n,v in battery['fields'].items()}
        rows.append(dict(key=key,experiment=int(exp),condition=str(condition),base=base,features=f,status=status,
                         target=target,exp_rate=k,exp_amplitude=a,battery_status=battery['status'],jitter=jitter,
                         cadence=dt))
    return rows,dict(refusals)
def features(rows,train,test,cols):
    trainx=[];testx=[];diag={'numeric_retained':0,'categorical_retained':0,'unavailable':[],'constant':[],'clipped_held_values':0}
    def val(r,c):return r['base'].get(c,r['features'].get(c))
    for c in cols:
        aa=[val(rows[i],c) for i in train];bb=[val(rows[i],c) for i in test]
        av=[v for v in aa if v is not None]
        if not av:diag['unavailable'].append(c);continue
        if isinstance(av[0],str):
            cats=sorted(set(av));diag['categorical_retained']+=1
            for cat in cats:
                trainx.append([float(v==cat) for v in aa]);testx.append([float(v==cat) for v in bb])
            trainx.append([float(v not in cats) for v in aa]);testx.append([float(v not in cats) for v in bb]);continue
        a=np.array([np.nan if v is None else v for v in aa],float)
        b=np.array([np.nan if v is None else v for v in bb],float)
        a[~np.isfinite(a)]=np.nan;b[~np.isfinite(b)]=np.nan
        af=a[np.isfinite(a)]
        if len(af)==0:diag['unavailable'].append(c);continue
        center=float(np.median(af));span=float(np.quantile(af,.75)-np.quantile(af,.25))
        ulp=float(np.spacing(np.max(np.abs(af))))
        if span<=32*ulp:
            diag['constant'].append(c)
        else:
            az=(np.nan_to_num(a-center,nan=0))/span;bz=(np.nan_to_num(b-center,nan=0))/span
            diag['clipped_held_values']+=int(np.count_nonzero(np.abs(bz)>8))
            trainx.append(np.clip(az,-8,8));testx.append(np.clip(bz,-8,8));diag['numeric_retained']+=1
        # Masks are separate features, only if nonconstant in DEV.
        if np.isnan(a).any() and not np.isnan(a).all():
            trainx.append(np.isnan(a).astype(float));testx.append(np.isnan(b).astype(float))
    return np.asarray(trainx,float).T,np.asarray(testx,float).T,diag
def score(rows,train,held):
    y=np.array([r['target'] for r in rows]);bb=list(rows[0]['base'])
    variants={'BASE':bb,'BASE_PLUS_29':bb+NAMES}
    variants.update({'BASE_PLUS_'+k:bb+v for k,v in FAMILIES.items()})
    variants.update({'BASE_PLUS_'+n:bb+[n] for n in NAMES})
    aggregate={};predout={}
    for name,cols in variants.items():
        x,z,d=features(rows,train,held,cols)
        aggregate[name]={'design':d}
        for modelname,model in [('Ridge',Ridge(alpha=10)),('ExtraTrees',ExtraTreesRegressor(n_estimators=128,min_samples_leaf=3,max_features=1.0,random_state=116,n_jobs=1))]:
            model.fit(x,y[train]);p=model.predict(z)
            aggregate[name][modelname]={'MAE':float(np.mean(np.abs(y[held]-p))),
                                        'RMSE':float(np.sqrt(np.mean((y[held]-p)**2)))}
            predout[name+'_'+modelname]=[float(x) for x in p]
    for n,v in aggregate.items():
        for model in ('Ridge','ExtraTrees'):
            baseline=aggregate['BASE'][model]['MAE']
            v[model]['delta_MAE_vs_BASE']=float(baseline-v[model]['MAE'])
    for k in ('median5','monoexp_forecast'):
        ix=[i for i in held if rows[i]['base'][k] is not None]
        p=np.array([rows[i]['base'][k] for i in ix]);aggregate[k]={'n':len(ix),'MAE':float(np.mean(abs(p-y[ix])))}
    return aggregate,predout
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--source',required=True);ap.add_argument('--core',required=True);ap.add_argument('--output',required=True);ap.add_argument('--private-output');args=ap.parse_args()
    core=import_core(args.core)
    rows, refusals=gather(args.source,core)
    train=[i for i,r in enumerate(rows) if r['experiment'] in (231205,231207)]
    held=[i for i,r in enumerate(rows) if r['experiment']==231215]
    assert set(r['experiment'] for r in rows)=={231205,231207,231215}
    results,predout=score(rows,train,held)
    counts=Counter((r['experiment'],r['condition']) for r in rows)
    agg={'source_sha256':SOURCE_SHA,'core_sha256':CORE_SHA,'protocol_sha256':sha(Path(__file__).with_name('PROTOCOL_S116_D.md')),
         'qualified':len(rows),'refusals':refusals,'groups_by_experiment_and_condition':{str(k):v for k,v in sorted(counts.items())},
         'train_cells':len(train),'held_cells':len(held),'train_experiments':[231205,231207],'held_experiments':[231215],
         'batteries':len(rows),'requested_fields':29*len(rows),
         'available_per_estimator':{n:sum(r['features'][n] is not None for r in rows) for n in NAMES},
         'battery_status_counts':dict(Counter(r['battery_status'] for r in rows)),
         'median_cadence_sec':float(np.median([r['cadence'] for r in rows])),
         'max_relative_cadence_jitter':max(r['jitter'] for r in rows),
         'held_target_median':float(np.median([rows[i]['target'] for i in held])),
         'descriptive_early_fitted_rate_by_condition':{c:float(np.median([r['exp_rate'] for r in rows if r['condition']==c and r['exp_rate'] is not None])) for c in sorted(set(r['condition'] for r in rows))},
         'results':results,'no_CSD_validation':True,'no_reference4_test':True,
         'scope':'single independent held experiment, same-event future endpoint; descriptive exploratory. No independent diffusion coefficient or physical geometry dimension.'}
    export(args.output,agg)
    if args.private_output:export(args.private_output,{'rows':rows,'held_keys':[rows[i]['key'] for i in held],'predictions':predout})
if __name__=='__main__':main()
