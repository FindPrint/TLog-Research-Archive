"""S125-D real wind-tunnel longitudinal intervention study, original analysis."""
import argparse,csv,hashlib,io,importlib.util,json,math,sys,zipfile
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.ensemble import ExtraTreesRegressor
ROOT=Path(__file__).resolve().parent
CH=('pressure_downwind','pressure_upwind','rpm_in')
HP=(48,80)
BASE_NAMES=('pre_mean','pre_sd','mean_delta','sd','lag1','slope_per_sample','last8_delta','first4_delta','late_minus_early','ema8_delta','relax_log_slope')
def sha(x):return hashlib.sha256(x).hexdigest()
def read_protocol():
    b=(ROOT/'protocol.json').read_bytes()
    assert sha(b)==(ROOT/'protocol.sha256').read_text().split()[0]
    p=json.loads(b);s=(ROOT/'source_metadata.json').read_bytes()
    assert sha(s)==p['source_metadata_sha256']
    return p,json.loads(s)
def load_core(path,expected):
    assert sha(Path(path).read_bytes())==expected
    spec=importlib.util.spec_from_file_location('tlog_s125d',path);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);return m
def read_source(path,meta):
    b=Path(path).read_bytes();assert hashlib.md5(b).hexdigest()==meta['md5']
    files=[]
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        assert z.testzip() is None
        for seed in range(10):
            n=f"wt_changepoints_v1/load_in_seed_{seed}.csv";data=z.read(n);rr=list(csv.DictReader(io.StringIO(data.decode('utf-8'))))
            keys=['timestamp','counter','intervention','load_in',*CH]
            x={k:np.array([float(r[k]) for r in rr]) for k in keys}
            # Verify intended fixed control settings; not used as predictors.
            controls=('hatch','pot_1','pot_2','osr_1','osr_2','osr_mic','osr_in','osr_out','osr_upwind','osr_downwind','osr_ambient','osr_intake','v_1','v_2','v_mic','v_in','v_out','load_out','res_in','res_out')
            constant={k:len(set(r[k] for r in rr))==1 for k in controls}
            assert all(constant.values())
            files.append((seed,x,{'file':n,'sha256':sha(data),'bytes':len(data),'rows':len(rr),'constant_controls':len(constant),'source_timestamp_origin':'not verified; use elapsed intervals only'}))
    return files,sha(b)
def candidates(seed,x):
    load=x['load_in'];change=np.flatnonzero(load[1:]!=load[:-1])+1
    for i in change:
        reasons=[]
        if x['intervention'][i]!=1:reasons.append('missing_marker')
        if i<16 or i+100>len(load):reasons.append('boundary')
        if not reasons:
            sl=slice(i-16,i+100)
            if np.any(load[i-16:i]!=load[i-1]) or np.any(load[i:i+100]!=load[i]):reasons.append('additional_step')
            if np.any(x['intervention'][i+1:i+100]!=0):reasons.append('additional_marker')
            if not all(np.all(np.isfinite(x[k][sl])) for k in x):reasons.append('nonfinite')
            if np.any(np.diff(x['counter'][sl])!=1):reasons.append('counter_gap')
            dt=np.diff(x['timestamp'][sl]);med=np.median(dt)
            if not np.all(dt>0) or np.max(dt)>3*med:reasons.append('clock_gap')
        yield int(i),reasons
def classical(pre,x):
    p=float(np.mean(pre))
    u=x-p
    drift=float(np.dot(np.arange(len(u))-(len(u)-1)/2,u-np.mean(u))/np.sum((np.arange(len(u))-(len(u)-1)/2)**2))
    a,b=u[:-1],u[1:];ac=None
    if np.std(a)>0 and np.std(b)>0:ac=float(np.corrcoef(a,b)[0,1])
    ema=float(u[0])
    for v in u[1:]:ema=(2/9)*float(v)+(7/9)*ema
    asym=float(np.mean(u[-8:]))
    residual=u[:-8]-asym
    sign=float(np.sign(residual[0]))
    good=np.flatnonzero((residual*sign>0)&(np.abs(residual)>32*np.spacing(max(1.,abs(p)))))
    relax=None
    if len(good)>=4 and np.ptp(good)>0:
        slp=float(np.polyfit(good,np.log(np.abs(residual[good])),1)[0])
        if slp<0:relax=slp
    return dict(zip(BASE_NAMES,(p,float(np.std(pre,ddof=1)),float(np.mean(u)),float(np.std(u,ddof=1)),ac,drift,asym,float(np.mean(u[:4])),asym-float(np.mean(u[:4])),ema,relax)))
def measure(core,x):
    out=core.s57_qualified_battery(x,backend='f3',order='undeclared')
    f=out['fields'];assert len(f)==29
    return {k:{'value':(None if v['value'] is None else str(v['value']) if v['kind']=='categorical' else float(v['value'])),'kind':v['kind'],'status':v['status'],'class':v['class'],'temporal_qualification':v['temporal_qualification']} for k,v in f.items()}
def measurements(files,core):
    rows=[];refusals=[];meta=[]
    for seed,x,m in files:
        meta.append(m)
        for i,reasons in candidates(seed,x):
            if reasons:
                refusals.append({'seed':seed,'index':i,'reasons':reasons});continue
            pre={k:x[k][i-16:i] for k in CH}
            target=float(np.mean(x[CH[0]][i+92:i+100])-np.mean(pre[CH[0]]))
            t=x['timestamp'];deltas={str(h):float(np.mean(x[CH[0]][i+h-4:i+h])-np.mean(pre[CH[0]])) for h in (4,16,48,80)}
            # source timestamp is elapsed, not independently calibrated UTC.
            dt=float(np.median(np.diff(t[i-16:i+100])))
            for h in HP:
                a={k:x[k][i:i+h] for k in CH}
                rows.append({'seed':seed,'index':i,'split':'DEV' if seed<6 else 'HELD','h':h,'truth':target,'load_old':float(x['load_in'][i-1]),'load_new':float(x['load_in'][i]),'median_dt':dt,'prefix_span':float(t[i+h-1]-t[i]),'target_start_after_prefix':float(t[i+92]-t[i+h-1]),'response_deltas':deltas,'classical':{k:classical(pre[k],a[k]) for k in CH},'f3':{k:measure(core,a[k]) for k in CH}})
    return rows,refusals,meta
def features(row,channels,f3):
    o={'load_old':row['load_old'],'load_new':row['load_new'],'load_delta':row['load_new']-row['load_old']}
    for ch in channels:
        for k,v in row['classical'][ch].items():o[ch+'/CSD/'+k]=v
        if f3:
            for k,v in row['f3'][ch].items():
                o[ch+'/F3/'+k]=v['value']
                o[ch+'/status/'+k]=v['status']
    return o
def fit_transform(train,test):
    # Preserve typed raw data outside model. DEV-only category encoding and train-only numeric scaling.
    keys=sorted(train[0]);a=[];b=[];count={'constant_or_unresolved_numeric':0,'numeric':0,'categorical':0,'columns':0}
    for k in keys:
        v=[z[k] for z in train];w=[z[k] for z in test]
        category=('/status/' in k or k.endswith('SpectralRegime'))
        if category:
            cats=sorted({x for x in v if x is not None})
            for c in cats:
                a.append([float(x==c) for x in v]);b.append([float(x==c) for x in w]);count['categorical']+=1
            a.append([float(x is None or x not in cats) for x in v]);b.append([float(x is None or x not in cats) for x in w])
        else:
            va=np.array([float(x) if x is not None else np.nan for x in v]);wa=np.array([float(x) if x is not None else np.nan for x in w]);ok=np.isfinite(va);ok2=np.isfinite(wa)
            # Missingness always explicit.
            a.append((~ok).astype(float));b.append((~ok2).astype(float))
            if not ok.any():count['constant_or_unresolved_numeric']+=1;continue
            med=float(np.median(va[ok]));vv=np.where(ok,va,med);ww=np.where(ok2,wa,med)
            mean=float(np.mean(vv));ss=float(np.std(vv));floor=32*np.spacing(max(abs(vv).max(),abs(mean),np.finfo(float).tiny))
            if ss<=floor:count['constant_or_unresolved_numeric']+=1;continue
            a.append((vv-mean)/ss);b.append((ww-mean)/ss);count['numeric']+=1
    count['columns']=len(a)
    return np.array(a).T,np.array(b).T,count
def fit(rows):
    predictions=[];design=[];summ=[]
    for h in HP:
        dev=[r for r in rows if r['h']==h and r['split']=='DEV'];held=[r for r in rows if r['h']==h and r['split']=='HELD']
        if not dev or not held:continue
        y=np.array([r['truth'] for r in dev])
        for channels,lab in [(CH[1:],'EXTERNAL'),(CH,'ALL')]:
            for use in (False,True):
                tag=('F3_' if use else 'BASE_')+lab
                a,b,counts=fit_transform([features(r,channels,use) for r in dev],[features(r,channels,use) for r in held])
                design.append({'h':h,'variant':tag,'dev':len(dev),'held':len(held),**counts})
                for mdl,name in [(Ridge(alpha=10),'Ridge'),(ExtraTreesRegressor(n_estimators=160,min_samples_leaf=4,random_state=1250421,n_jobs=1),'ExtraTrees')]:
                    mdl.fit(a,y);p=mdl.predict(b)
                    for r,v in zip(held,p):predictions.append({'h':h,'seed':r['seed'],'index':r['index'],'truth':r['truth'],'variant':tag,'model':name,'pred':float(v)})
        means=defaultdict(list)
        for r in dev:means[r['load_old'],r['load_new']].append(r['truth'])
        for r in held:
            for name,val in [('PERSIST',r['classical'][CH[0]]['last8_delta']),('LOAD_DEV_MEAN',float(np.mean(means.get((r['load_old'],r['load_new']),y))))]:
                predictions.append({'h':h,'seed':r['seed'],'index':r['index'],'truth':r['truth'],'variant':name,'model':'direct','pred':val})
    groups=defaultdict(lambda:defaultdict(list))
    for r in predictions:groups[r['h'],r['variant'],r['model']][r['seed']].append(r['pred']-r['truth'])
    for (h,v,m),g in sorted(groups.items()):
        per={str(seed):{'n':len(x),'mae':float(np.mean(np.abs(x))),'rmse':float(np.sqrt(np.mean(np.array(x)**2)))} for seed,x in sorted(g.items())}
        summ.append({'h':h,'variant':v,'model':m,'groups':per,'macro_mae':float(np.mean([z['mae'] for z in per.values()])),'macro_rmse':float(np.mean([z['rmse'] for z in per.values()]))})
    gates=[]
    for h in HP:
        for m in ('Ridge','ExtraTrees'):
            a=next((r for r in summ if r['h']==h and r['variant']=='BASE_ALL' and r['model']==m),None);b=next((r for r in summ if r['h']==h and r['variant']=='F3_ALL' and r['model']==m),None)
            if a is None or b is None:continue
            wins=sum(b['groups'][k]['mae']<a['groups'][k]['mae'] for k in a['groups'])
            gate=len(a['groups'])==4 and all(v['n']>=3 for v in a['groups'].values()) and b['macro_mae']<=.9*a['macro_mae'] and wins>=3
            gates.append({'h':h,'model':m,'relative_gain':float(1-b['macro_mae']/a['macro_mae']),'wins':wins,'gate':gate})
    return {'predictions':predictions,'design':design,'summaries':summ,'gates':gates,'joint_gate':len(gates)==4 and all(x['gate'] for x in gates)}
def summary(rows,refusals,meta,hash_source,fit_result):
    r={'source_sha256':hash_source,'source_files':meta,'refused_events':refusals,'qualified_events':len(rows)//2,'groups':{},'assessments':fit_result['summaries'],'design':fit_result['design'],'gates':fit_result['gates'],'joint_gate':fit_result['joint_gate'],'field_availability':{},'response_error_descriptive':{}}
    for split in ('DEV','HELD'):
        group={}
        for h in HP:
            subset=[x for x in rows if x['split']==split and x['h']==h]
            group[str(h)]={'n_events':len(subset),'n_recordings':len(set(x['seed'] for x in subset)),'per_recording':dict(Counter(str(x['seed']) for x in subset)),'median_dt_s':float(np.median([x['median_dt'] for x in subset])) if subset else None,'median_prefix_span_s':float(np.median([x['prefix_span'] for x in subset])) if subset else None}
            for ch in CH:
                r['field_availability'][f'{split}/{h}/{ch}']={k:dict(Counter(x['f3'][ch][k]['status'] for x in subset)) for k in subset[0]['f3'][ch]} if subset else {}
        r['groups'][split]=group
        sub=[x for x in rows if x['split']==split and x['h']==48]
        r['response_error_descriptive'][split]={str(h):float(np.mean([abs(x['response_deltas'][str(h)]-x['truth']) for x in sub])) for h in (4,16,48,80)} if sub else {}
    return r
def write(path,x):Path(path).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def main():
    pa=argparse.ArgumentParser();pa.add_argument('--source',required=True);pa.add_argument('--core',required=True);pa.add_argument('--output',required=True);pa.add_argument('--detailed',required=True);a=pa.parse_args()
    p,s=read_protocol();core=load_core(a.core,p['parent_sha256']);files,hs=read_source(a.source,s)
    rows,refusals,meta=measurements(files,core);f=fit(rows)
    write(a.output,summary(rows,refusals,meta,hs,f));write(a.detailed,{'rows':rows,'predictions':f['predictions'],'refusals':refusals})
if __name__=='__main__':main()
