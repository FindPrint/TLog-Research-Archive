"""S104-B pilot. Reads official local files only. Public output aggregates."""
from __future__ import annotations
import concurrent.futures as cf, collections, hashlib, importlib.util, json, math, os, pathlib, re, sys
from itertools import chain
import numpy as np
from scipy.stats import beta
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from decode_prcp import header,notes,read
ROOT=pathlib.Path(__file__).resolve().parent
SRC=ROOT/'prcp'
MOD=pathlib.Path(os.environ.get('TLOG',ROOT.parent/'frozen/TLog_V3_4_5_Universel_Candidate.py'))
SHA='45a3bcef40910374855a9bab8c056e0fe4353e393354a05bf5f39878288d8880'
assert hashlib.sha256(MOD.read_bytes()).hexdigest()==SHA
SPEC=importlib.util.spec_from_file_location('frozen',MOD)
M=importlib.util.module_from_spec(SPEC);sys.modules['frozen']=M;SPEC.loader.exec_module(M)
SIZES=256,512,1024
RECS=sorted(p.stem for p in SRC.glob('*.hea'))
assert len(RECS)==10
SORTED=sorted(RECS,key=lambda x:hashlib.sha256(('S104-B-R0:'+x).encode()).digest())
DEV=set(SORTED[:6]); HELD=set(SORTED[6:])
assert len(DEV&HELD)==0
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def raw(x):
    x=np.asarray(x);return [float(np.median(x)),float(np.std(x)),float(np.quantile(x,.1)),float(np.quantile(x,.9)),float(x[-1]-x[0]),float(np.sqrt(np.mean(np.diff(x)**2))), float(np.corrcoef(x[1:],x[:-1])[0,1]) if np.std(x[1:])>0 and np.std(x[:-1])>0 else None,float(np.mean(np.abs(np.diff(x))))]
def battery(x,res):
    b=M.s57_qualified_battery(x,backend='f3',resolution=res,order='ordered_time',dt=.004,clock_provenance='PRCP WFDB header sample clock')
    assert list(b['fields'])==list(M.V25_BATTERY_NAMES)
    return {k:(v['value'],v['kind'],v['status']) for k,v in b['fields'].items()}
def onset_events(ann, fs):
    counter=collections.Counter(); ok=[]
    ann=[(t,' '.join(s.strip().lower().split())) for t,_,s in ann]
    for i,(t,s) in enumerate(ann):
        typ=None; j=None
        if re.fullmatch(r'(?:0 -1 0 )?stand[ -]up(?: from supine)?',s): typ='stand'
        else:
            match=re.fullmatch(r'(?:initiate|initiation of|start) (slow|rapid|fast) tilt up',s)
            if match:
                typ='slow' if match[1]=='slow' else 'rapid'
                if i+1>=len(ann):counter['ambiguous_tilt']+=1;continue
                t2,s2=ann[i+1]; duration=(t2-t)/fs
                name='slow' if typ=='slow' else '(?:rapid|fast)'
                if not re.fullmatch(r'(?:conclude|conclusion of|end) '+name+r' tilt up',s2) or not ((35<=duration<=70) if typ=='slow' else (.5<=duration<=5)):
                    counter['ambiguous_tilt']+=1;continue
                j=i+1
        if typ is None:continue
        counter['candidate_'+typ]+=1
        if any(t-41*fs<=u<=t+8*fs and k not in (i,j) for k,(u,other) in enumerate(ann)):
            counter['nearby_marker']+=1;continue
        ok.append((t,typ))
    return ok,counter
def group(rec):
    p=SRC/rec; fs,vals,info=read(p); assert fs==250 and [i[0] for i in info]==['ABP','ECG','Angle']
    assert [i[3] for i in info]==['mmHg','mV','degrees']
    res=[1/i[1] for i in info]
    events,cnt=onset_events(notes(p.with_suffix('.anI')),fs)
    rows=[];statuses=collections.Counter()
    for t,typ in events:
        pairs=[];bad=None
        for label,offset in [(0,-30),(1,8)]:
            a=t+int(offset*fs); b=a-1500
            if min(a,b)-max(SIZES)<0 or max(a,b)>len(vals):
                bad='bounds';break
            ww={'abp':[vals[a-n:a,0] for n in SIZES],'red':[vals[b-n:b,0] for n in SIZES],'ecg':[vals[a-n:a,1] for n in SIZES],'angle':[vals[a-n:a,2] for n in SIZES]}
            for key,ws in ww.items():
                for x in ws:
                    if not np.isfinite(x).all(): bad='nonfinite';break
                    if key!='angle':
                        r=res[1 if key=='ecg' else 0]
                        pre=M.prepare_series_with_continuity(x,40,r)
                        if pre['status']!='ok':bad='support:'+pre['status'];break
                if bad:break
            if bad:break
            pairs.append((label,ww))
        if bad:cnt['refused_'+bad]+=1;continue
        cnt['qualified_'+typ]+=1
        # Evaluate only after the full pair is qualified.
        for label,ww in pairs:
            row={'group':rec,'label':label,'condition':typ,'raw':{},'batt':{}}
            for key,ws in ww.items():
                row['raw'][key]=list(chain.from_iterable(raw(x) for x in ws))
                if key!='angle':
                    row['batt'][key]=[battery(x,res[1 if key=='ecg' else 0]) for x in ws]
                    for bb in row['batt'][key]:
                        for k,(_,kind,status) in bb.items():
                            statuses[(key,k,status)]+=1
            rows.append(row)
    return rows,cnt,statuses
def features(rows,keys,with29):
    out=[]
    for r in rows:
        x={}
        for key in keys:
            for j,v in enumerate(r['raw'][key]):x[(key,'raw',str(j))]=v
            if with29:
                for n,b in zip(SIZES,r['batt'][key]):
                    for k,(v,kind,status) in b.items():
                        x[(key,str(n),k)]=v if status in ('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY') else None
        out.append(x)
    return out
def transform(train,test):
    # No test data-dependent feature inclusion, medians, scales, categories or masks.
    tr=[];te=[]; cols=sorted(train[0]); stats=collections.Counter()
    for key in cols:
        a=[d[key] for d in train]; b=[d[key] for d in test]
        kind='category' if any(isinstance(v,str) for v in a if v is not None) or key[-1]=='SpectralRegime' else 'numeric'
        if kind=='category':
            cats=sorted(set(v for v in a if isinstance(v,str)))
            for v in cats:tr.append([float(x==v) for x in a]);te.append([float(x==v) for x in b])
            tr.append([float(x not in cats) for x in a]);te.append([float(x not in cats) for x in b])
            stats['category_columns']+=len(cats)+1
        else:
            af=np.array([float(v) if v is not None else np.nan for v in a]);bf=np.array([float(v) if v is not None else np.nan for v in b])
            am=np.isfinite(af); bm=np.isfinite(bf)
            tr.append((~am).astype(float));te.append((~bm).astype(float));stats['mask_columns']+=1
            if not am.any():stats['numeric_unavailable_train']+=1;continue
            center=np.median(af[am]); scale=np.std(af[am])
            # Machine floor + zero variance guard: do not normalize rounding dust.
            tol=32*abs(np.spacing(np.max(np.abs(af[am]))))
            if not np.isfinite(scale) or scale<=tol:stats['numeric_unresolved_train']+=1;continue
            tr.append(np.clip(np.where(am,(af-center)/scale,0),-16,16));te.append(np.clip(np.where(bm,(bf-center)/scale,0),-16,16));stats['numeric_columns']+=1
    return np.asarray(tr).T,np.asarray(te).T,dict(stats)
def metrics(y,p,ids,conditions):
    loss={g:float(np.mean((p[ids==g]-y[ids==g])**2)) for g in np.unique(ids)}
    fp_groups=sum(bool(np.any(p[(ids==g)&(y==0)]>=.5)) for g in np.unique(ids))
    n=len(loss); upper=float(beta.ppf(.95,fp_groups+1,n-fp_groups)) if fp_groups<n else 1.
    return {'Brier_subject_macro':float(np.mean(list(loss.values()))),'n_subjects':n,'false_positive_subjects':fp_groups,'false_positive_subject_upper_exact_95':upper,'event_sensitivity':float(np.mean([np.mean(p[(ids==g)&(y==1)]>=.5) for g in loss])),'per_condition_Brier':{s:float(np.mean([np.mean((p[(ids==g)&(conditions==s)]-y[(ids==g)&(conditions==s)])**2) for g in loss if np.any((ids==g)&(conditions==s))])) for s in sorted(set(conditions))}}
def main(out):
    source_hashes={name:sha for sha,name in [line.split() for line in (SRC/'SHA256SUMS.txt').read_text().splitlines()]}
    files=[str(r)+'.'+e for r in RECS for e in ('dat','hea','anI')]
    for f in files:assert digest(SRC/f)==source_hashes[f]
    groups={}
    # DEV is executed first; all preprocessing/model choices frozen in protocol and this code.
    for partition,records in [('DEV',DEV),('HELD',HELD)]:
        with cf.ProcessPoolExecutor(max_workers=int(os.environ.get('WORKERS','4'))) as ex:
            groups[partition]={r:x for r,x in zip(sorted(records),ex.map(group,sorted(records)))}
    rows={}; kval={}; status={};groupcounts={}
    for part,gs in groups.items():
        rows[part]=list(chain.from_iterable(x[0] for x in gs.values()))
        kval[part]=dict(sum((x[1] for x in gs.values()),collections.Counter()))
        statuses=sum((x[2] for x in gs.values()),collections.Counter())
        status[part]={'|'.join(k):v for k,v in sorted(statuses.items())}
        groupcounts[part]=len({r['group'] for r in rows[part]})
    assert groupcounts['DEV'] and groupcounts['HELD']
    assert not set(r['group'] for r in rows['DEV']) & set(r['group'] for r in rows['HELD'])
    d,h=rows['DEV'],rows['HELD']; y=np.array([r['label'] for r in d]); yt=np.array([r['label'] for r in h]); di=np.array([r['group'] for r in d]); hi=np.array([r['group'] for r in h]); hc=np.array([r['condition'] for r in h])
    assert len(d)%2==0 and len(h)%2==0 and y.mean()==yt.mean()==.5
    weights=np.array([1/np.sum(di==g) for g in di]);weights*=len(weights)/np.sum(weights)
    scores={'constant':metrics(yt,np.full(len(yt),.5),hi,hc)}
    configs={'ABP_RAW':(['abp'],False),'ABP_RAW29':(['abp'],True),'RED_RAW':(['abp','red'],False),'RED_RAW29':(['abp','red'],True),'COMP_RAW':(['abp','ecg'],False),'COMP_RAW29':(['abp','ecg'],True),'ANGLE_RAW':(['angle'],False)}
    for name,(keys,w29) in configs.items():
        x,z,diag=transform(features(d,keys,w29),features(h,keys,w29))
        scores[name]={'fit_transform_train_only':diag,'n_columns':int(x.shape[1])}
        models={'LR':LogisticRegression(C=.1,max_iter=2000,random_state=10401),'ET':ExtraTreesClassifier(n_estimators=100,max_depth=4,min_samples_leaf=2,random_state=10401,n_jobs=1)}
        for mn,m in models.items():
            m.fit(x,y,sample_weight=weights);p=m.predict_proba(z)[:,1]
            scores[name][mn]=metrics(yt,p,hi,hc)
    gates={'10_HELD':groupcounts['HELD']>=10}
    for mn in ('LR','ET'):
        a=scores['COMP_RAW29'][mn];b=scores['RED_RAW29'][mn];c=scores['COMP_RAW'][mn]
        gates[mn+'_complement_gain']=a['Brier_subject_macro']<=.9*b['Brier_subject_macro']
        gates[mn+'_29_gain']=a['Brier_subject_macro']<=.9*c['Brier_subject_macro']
        gates[mn+'_false_alert_and_power']=a['false_positive_subject_upper_exact_95']<=.05 and a['event_sensitivity']>=.8
    result={'status':'PILOT_ONLY_NO_EXTERNAL_COHORT','frozen_SHA256':SHA,'source_files_verified':len(files),'source_checksum_index_sha256':digest(SRC/'SHA256SUMS.txt'),'source_license':'ODC-BY-1.0','source_doi':'10.13026/C2PC7R','qualified_participant_count':groupcounts,'qualification_counts':kval,'total_rows':{k:len(r) for k,r in rows.items()},'battery_count':sum(len(r)*9 for r in rows.values()),'field_counts':status,'scores':scores,'gates':gates,'reference4':'NOT_TESTED_NO_SPATIAL_DIMENSION_OR_FLOW','C7':'NO_EXCHANGEABLE_NULL_ESTABLISHED; nonrandomized temporal order, empirical baseline false group only','C8':'ADC representation not calibrated physical uncertainty; no physical/cause/clinical certificate'}
    out.write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n')
    print(json.dumps({k:result[k] for k in ('qualified_participant_count','qualification_counts','total_rows','battery_count','gates')},indent=2),flush=True)
    for k,v in scores.items():
        if 'LR' in v:print(k,v['LR']['Brier_subject_macro'],v['ET']['Brier_subject_macro'],flush=True)
if __name__=='__main__':main(pathlib.Path(sys.argv[1]))
