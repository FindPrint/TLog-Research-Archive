#!/usr/bin/env python3
"""Independent biological replication and inverse sensitivity on author FRAPdata."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
import argparse,itertools,json,hashlib,importlib.util,sys,warnings
from pathlib import Path
from collections import Counter
import numpy as np
import pandas as pd
import rdata
from scipy.optimize import least_squares
from sklearn.linear_model import Ridge
from sklearn.ensemble import ExtraTreesRegressor
SOURCE_SHA='3bfa22dd23cad9f3d39c8eec7373dca8a86344881b70d1bf6cbf5667af5180ff'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def export(p,v):Path(p).write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def imp(p):
    spec=importlib.util.spec_from_file_location('s116d',p)
    m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);return m
def curve(q,t,shape):
    c,a,k=q[:3]
    if shape=='mono':d=np.exp(-k*t)
    elif shape=='rational':d=1/(1+k*t)
    else:d=np.exp(-np.power(k*t,q[3]))
    return c-a*d
def fit(x,t,shape):
    best=None;starts=itertools.product((.01,.05,.2),(.5,1,2) if shape=='stretch' else (1,))
    for k,p in starts:
        initial=[float(np.clip(x[-1],.001,4.99)),float(np.clip(x[-1]-x[0],.001,4.99)),k]
        lo=[0,0,1e-7];hi=[5,5,10]
        if shape=='stretch': initial.append(p);lo.append(.25);hi.append(4)
        r=least_squares(lambda q:curve(q,t,shape)-x,initial,bounds=(lo,hi),max_nfev=1000)
        if r.success and np.all(np.isfinite(r.x)):
            ss=float(r.fun@r.fun)
            if best is None or ss<best[0]:best=ss,r.x
    return None if best is None else best[1]
def half(q,shape):
    return float((np.log(2) if shape=='mono' else 1 if shape=='rational' else np.log(2)**(1/q[3]))/q[2])
def gather(source,core,m):
    assert sha(source)==SOURCE_SHA
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        d=rdata.read_rda(source)['FRAPdata']
    rows=[];ref=Counter()
    for (culture,cond,neuron,spine),g in d.groupby(['Culture id','genetic id','neuron','spine ID'],sort=True):
        g=g.sort_values('time');t=g.time.to_numpy(float);x=g.y.to_numpy(float)
        if len(t)!=65 or t[0]!=0 or np.any(np.diff(t)<=0) or not np.isfinite(x).all():
            ref['support']+=1;continue
        if x[0]>=.6:ref['published_initial_threshold']+=1;continue
        dt=float(np.median(np.diff(t)));jitter=float(np.max(np.abs(np.diff(t)-dt))/dt)
        if jitter>.001:ref['clock']+=1;continue
        xx=x[:48];tx=t[:48];tt=float(np.median(t[-15:]));target=float(np.median(x[-15:]))
        pars={k:fit(xx,tx,k) for k in ('mono','rational','stretch')}
        pred={k:None if v is None else float(np.median(curve(v,t[-15:],k))) for k,v in pars.items()}
        pred['median5']=float(np.median(xx[-5:]))
        inv={}
        for alt in ('rational','stretch'):
            q=pars['mono'];h=pars[alt]
            if q is None or h is None:continue
            y1=curve(q,t,'mono');y2=curve(h,t,alt)
            if np.any(y1<=0) or np.any(y2<=0):continue
            ratio=y1/y2
            inv[alt]={'max_relative_gain_difference':float(np.max(abs(ratio-1))),
                      'half_ratio':float(max(half(q,'mono')/half(h,alt),half(h,alt)/half(q,'mono')))}
        slope,inter=np.polyfit(tx,xx,1)
        base={'condition':str(cond),'dt':dt,'target_time':tt,'last':float(xx[-1]),'first':float(xx[0]),
              'median5':pred['median5'],'mean':float(np.mean(xx)),'sd':float(np.std(xx,ddof=1)),
              'acf1':m.lag(xx),'acf1_residual':m.lag(xx-(slope*tx+inter)),
              'linear_slope':float(slope),'difference_mean':float(np.mean(np.diff(xx))),
              'monoexp_forecast':pred['mono']}
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            bat=core.s57_qualified_battery(xx,backend='f3',order='ordered_time',dt=dt,
              clock_provenance='published recovery_time seconds; cadence fixed 1.56 s; no interpolation')
        assert len(bat['fields'])==29 and set(bat['fields'])==set(m.NAMES)
        feats={n:v['value'] if v['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY') else None
               for n,v in bat['fields'].items()}
        rows.append({'key':f'{culture}|{cond}|{neuron}|{spine}','culture':int(culture),'condition':str(cond),'base':base,'features':feats,
                     'target':target,'physical_predictions':pred,'inverse':inv,
                     'half_times':{k:None if v is None else half(v,k) for k,v in pars.items()},'status':bat['status']})
    return rows,dict(ref),len(d)
def scores(rows,m):
    train=[i for i,r in enumerate(rows) if r['culture']<=4]
    held=[i for i,r in enumerate(rows) if r['culture']>=5]
    assert len(rows)==132 and len(train)==70 and len(held)==62
    y=np.asarray([r['target'] for r in rows]);base=list(rows[0]['base']);results={};predictions={}
    variants={'BASE':base}
    for j in range(1,5):
        for s in itertools.combinations(m.FAMILIES,j):
            variants['+'.join(s)]=base+[n for k in s for n in m.FAMILIES[k]]
    for n in m.NAMES:variants['IND_'+n]=base+[n]
    for name,cols in variants.items():
        x,z,di=m.features(rows,train,held,cols);res={'design':di}
        for label,mod in [('Ridge',Ridge(alpha=10)),('ExtraTrees',ExtraTreesRegressor(n_estimators=128,min_samples_leaf=3,max_features=1.0,random_state=116,n_jobs=1))]:
            mod.fit(x,y[train]);p=mod.predict(z);err=np.abs(y[held]-p);mae=float(np.mean(err));predictions[name+'_'+label]=p.tolist()
            strat={}
            for key in ('culture','condition'):
                for val in sorted({rows[i][key] for i in held}):
                    mask=np.array([rows[i][key]==val for i in held])
                    strat[f'{key}={val}']={'n':int(mask.sum()),'MAE':float(np.mean(err[mask]))}
            res[label]={'MAE':mae,'stratified':strat,'delta_MAE':0 if name=='BASE' else float(results['BASE'][label]['MAE']-mae)}
        results[name]=res
    direct={};inverse={}
    for name in ('median5','mono','rational','stretch'):
        valid=[i for i in held if rows[i]['physical_predictions'][name] is not None]
        direct[name]={'n':len(valid),'MAE':float(np.mean([abs(rows[i]['target']-rows[i]['physical_predictions'][name]) for i in valid])),
                      'by_culture':{str(c):float(np.mean([abs(rows[i]['target']-rows[i]['physical_predictions'][name]) for i in valid if rows[i]['culture']==c])) for c in (5,6)}}
    for name in ('rational','stretch'):
        vv=[rows[i]['inverse'][name] for i in held if name in rows[i]['inverse']]
        near=[v for v in vv if v['max_relative_gain_difference']<=.02]
        inverse[name]={'qualified_positive_pairs':len(vv),'gain_within_2pct':len(near),
            'median_gain_difference':float(np.median([v['max_relative_gain_difference'] for v in vv])) if vv else None,
            'median_half_ratio_near':float(np.median([v['half_ratio'] for v in near])) if near else None,
            'maximum_half_ratio_near':max(v['half_ratio'] for v in near) if near else None,
            'half_ratio_above_2_near':sum(v['half_ratio']>=2 for v in near)}
    return results,direct,inverse,predictions
def main():
    p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--core',required=True);p.add_argument('--s116-code',required=True);p.add_argument('--output',required=True);p.add_argument('--private-output');a=p.parse_args()
    m=imp(a.s116_code);core=m.import_core(a.core);rows,ref,n=gather(a.source,core,m)
    res,direct,inv,pred=scores(rows,m)
    agg={'source_sha256':SOURCE_SHA,'s116_code_sha256':sha(a.s116_code),'protocol_sha256':sha(Path(__file__).with_name('PROTOCOL.md')),'core_sha256':sha(a.core),'original_rows':n,
       'qualified_spines':len(rows),'refusals':ref,'train_spines':70,'held_spines':62,'train_cultures':[1,2,3,4],'held_cultures':[5,6],
       'count_condition_culture':{str(k):v for k,v in Counter((r['culture'],r['condition']) for r in rows).items()},
       'requested_fields':len(rows)*29,'available_per_estimator':{n:sum(r['features'][n] is not None for r in rows) for n in m.NAMES},
       'batteries_by_status':dict(Counter(r['status'] for r in rows)),'comparisons':res,'physical_direct':direct,'inverse_sensitivity':inv,
       'joint_apparent_family_subsets':[name for name in res if name!='BASE' and not name.startswith('IND_') and all(res[name][k]['delta_MAE']>0 for k in ('Ridge','ExtraTrees'))],
       'CSD_validated':False,'independent_geometry_validated':False,'reference4_tested':False}
    export(a.output,agg)
    if a.private_output:export(a.private_output,{'rows':rows,'predictions':pred})
if __name__=='__main__':main()
