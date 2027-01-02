"""S126-D conditional set-valued catalogue on public expert beat intervals."""
import argparse,hashlib,importlib.util,json,math,sys
from collections import Counter
from pathlib import Path
import numpy as np
from annotations import parse
P=Path(__file__).resolve().parent
LABELS=('Walking','2-Back');SCALES=(48,80,128);SPLITS=('TRAIN','CAL','HELD')
FIELDS='Higuchi Katz Petrosian Sevcik BoxCounting DFA_Dim PermutationEntropy CorrelationD2 InformationD1 TwoNN VisibilityGraph FisherInfo LevinaBickel PCAIntrinsic95 LocalPCA GraphDimension MFA_Dim LZ76_Witness SpectralBeta SpectralR2 SpectralDimension SpectralDimensionBruteInfo SpectralRegime Hurst HurstRS_Raw SampleEn MaxLyapunov MultifractalDeltaAlpha SingularityFmax'.split()
def sha(x):return hashlib.sha256(x).hexdigest()
def protocol():
    b=(P/'protocol.json').read_bytes();assert sha(b)==(P/'protocol.sha256').read_text().split()[0]
    a=json.loads(b);s=(P/'source_metadata.json').read_bytes();assert sha(s)==a['source_metadata_sha256'];return a,json.loads(s)
def core(path,p):
    assert sha(Path(path).read_bytes())==p['core_sha256']
    spec=importlib.util.spec_from_file_location('s126d_core',path);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);return m
def download_checks(data,s):
    for x in s['files']:
        path=Path(data)/Path(x['path']).name;assert sha(path.read_bytes())==x['sha256']
def event_read(aux,beats,label):
    status=[]
    # Raw pushbutton labels for the target class only.
    def at(s):return [a[0] for a in aux if a[2]==s]
    e=at('FAROS_Marker/'+label)
    if len(e)!=1:return None,['raw_marker_missing_or_multiple']
    e=e[0];manual=at('Manual/'+label)
    if len(manual)>1 or (manual and abs(manual[0]-e)>15*256):return None,['marker_discrepancy']
    prev=at('FAROS_Marker/'+('Rest' if label=='Walking' else 'Walking'))
    nxt=at('FAROS_Marker/2-Back') if label=='Walking' else at('Manual/Running')
    if len(prev)!=1 or len(nxt)!=1 or not prev[0]<e<nxt[0]:return None,['boundary_marker_missing_or_invalid']
    # Each consecutive beat interval uses both endpoints and stays inside its permitted phase.
    t=np.array([x[0] for x in beats]);types=np.array([x[1] for x in beats]);dt=np.diff(t)/256.
    pre_idx=np.flatnonzero((t[:-1]>=max(e-240*256,prev[0]+20*256))&(t[1:]<=e-20*256))[-128:]
    post_idx=np.flatnonzero((t[:-1]>=e+20*256)&(t[1:]<=min(e+240*256,nxt[0]-20*256)))[:128]
    if len(pre_idx)!=128 or len(post_idx)!=128:return None,['insufficient_beat_support']
    for ix in (pre_idx,post_idx):
        if not np.all(np.diff(ix)==1):status.append('noncontiguous_interval')
        if np.any(types[ix]!=1) or np.any(types[ix+1]!=1):status.append('non_type1_beat')
        if np.any(dt[ix]<.25) or np.any(dt[ix]>2):status.append('interval_out_of_declared_support')
    if status:return None,sorted(set(status))
    return {'pre':dt[pre_idx],'post':dt[post_idx],'pre_index':pre_idx,'post_index':post_idx,'event':e,'pre_boundary':prev[0],'post_boundary':nxt[0],'pre_time':t[np.r_[pre_idx[0],pre_idx[-1]+1]].tolist(),'post_time':t[np.r_[post_idx[0],post_idx[-1]+1]].tolist()},[]
def direct(x):
    p=x[:-1];q=x[1:];lag=float(np.corrcoef(p,q)[0,1]) if p.std()>0 and q.std()>0 else None
    return dict(mean=float(np.mean(x)),sd=float(np.std(x,ddof=1)),rmssd=float(np.sqrt(np.mean(np.diff(x)**2))),lag1=lag,median=float(np.median(x)),minimum=float(np.min(x)),maximum=float(np.max(x)))
def measures(x,m):
    f=m.s57_qualified_battery(x,backend='f3',order='undeclared')['fields'];assert set(f)==set(FIELDS)
    return {n:{'status':v['status'],'value':None if v['value'] is None else str(v['value']) if v['kind']=='categorical' else float(v['value']),'kind':v['kind'],'temporal_qualification':v['temporal_qualification']} for n,v in f.items()}
def one(data,core):
    rows=[];refuse=[];source_count=0
    for i in range(1,14):
        n=f'x{i:03}';split='TRAIN' if i<=6 else 'CAL' if i<=9 else 'HELD'
        header=(Path(data)/(n+'.hea')).read_text().splitlines()[0].split();assert float(header[2])==256.
        aux=parse((Path(data)/(n+'.aux')).read_bytes());beat=parse((Path(data)/(n+'.atr')).read_bytes())
        # WFDB time resolution metadata must match the header; remove metadata only, not other beats.
        assert aux[0][2]==beat[0][2]=='## time resolution: 256'
        beat=beat[1:];assert all(b[0]>a[0] for a,b in zip(beat,beat[1:]))
        source_count+=len(beat)
        for label in LABELS:
            e,reason=event_read(aux,beat,label)
            if reason:
                refuse.append({'subject':i,'split':split,'label':label,'reason':reason});continue
            data0={'subject':i,'split':split,'label':label,'durations':{},'pre_boundary':e['pre_boundary'],'post_boundary':e['post_boundary'],'event':e['event'],'pre_time':e['pre_time'],'post_time':e['post_time'],'views':{},'deltas':{'F3':{},'DIRECT':{}}}
            for h in SCALES:
                a=e['pre'][-h:];b=e['post'][:h]
                d1,d2=direct(a),direct(b);f1,f2=measures(a,core),measures(b,core)
                data0['views'][str(h)]={'PRE':f1,'POST':f2,'direct_PRE':d1,'direct_POST':d2}
                data0['durations'][str(h)]=[float(a.sum()),float(b.sum())]
                for k in d1:
                    data0['deltas']['DIRECT'][f'{h}/{k}']=d2[k]-d1[k] if d1[k] is not None and d2[k] is not None else None
                for k in FIELDS:
                    a0,b0=f1[k],f2[k]
                    data0['deltas']['F3'][f'{h}/{k}']=b0['value']-a0['value'] if all(x['kind']=='numeric' and x['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO') for x in (a0,b0)) else None
            rows.append(data0)
    return rows,refuse,source_count
def catalog(rows,which):
    train=[r for r in rows if r['split']=='TRAIN'];cal=[r for r in rows if r['split']=='CAL'];held=[r for r in rows if r['split']=='HELD']
    fields=[];den=[];mat=[]
    if train:
        for f in sorted(train[0]['deltas'][which]):
            v=[x['deltas'][which][f] for x in train]
            if any(x is None for x in v):continue
            span=max(v)-min(v)
            if span<=32*np.spacing(max(abs(x) for x in v)):continue
            fields.append(f);den.append(span);mat.append(v)
    # Catalog entries are whole profiles (not independent estimator votes).
    ready=bool(fields) and set(x['label'] for x in train)==set(LABELS)
    if ready:
        mat=np.array(mat).T/den;labs=np.array([r['label'] for r in train])
    def dist(r):
        v=[r['deltas'][which][f] for f in fields]
        if not ready or any(x is None for x in v):return None
        d=np.max(np.abs(mat-np.asarray(v)/den),axis=1)
        return {k:float(np.min(d[labs==k])) for k in LABELS}
    radii={}
    for label in LABELS:
        vs=[dist(x) for x in cal if x['label']==label];valid=[v[label] for v in vs if v is not None]
        if valid:radii[label]=float(max(valid))
    predictions=[]
    for x in held:
        d=dist(x)
        if d is None or len(radii)!=2:pred=[];reason='REFUSED_PROFILE_OR_CALIBRATION'
        else:pred=[k for k in LABELS if d[k]<=radii[k]];reason='AVAILABLE' if pred else 'OUTSIDE_CALIBRATED_CATALOGUE'
        predictions.append({'subject':x['subject'],'label':x['label'],'pred':pred,'reason':reason,'distances':d})
    return predictions,{'fields':fields,'n_coordinates':len(fields),'radii':radii,'train_profiles':len(train),'cal_profiles':len(cal),'ready':ready and len(radii)==2}
def scores(pred):
    n=len(pred);single=[x for x in pred if len(x['pred'])==1]
    correct=sum(x['label'] in x['pred'] for x in single);covered=sum(x['label'] in x['pred'] for x in pred)
    return {'n_qualified_HELD':n,'covered_true':covered,'singleton':len(single),'singleton_correct':correct,'singleton_errors':len(single)-correct,'ambiguity':sum(len(x['pred'])>1 for x in pred),'empty':sum(not x['pred'] for x in pred),'coverage':covered/n if n else None,'singleton_coverage':len(single)/n if n else None,'singleton_conditional_error':(len(single)-correct)/len(single) if single else None,'correct_singleton_rate':correct/n if n else None,'reasons':dict(Counter(x['reason'] for x in pred))}
def aggregate(rows,refuse,count):
    outputs={};preds={};support={}
    for split in SPLITS:
        rr=[x for x in rows if x['split']==split]
        subjects={x['subject'] for x in rr}
        complete=sum(set(x['label'] for x in rr if x['subject']==j)==set(LABELS) for j in subjects)
        support[split]={'qualified_events':len(rr),'complete_subjects':complete,'by_label':dict(Counter(x['label'] for x in rr)),'refused_events':sum(x['split']==split for x in refuse)}
    for which in ('F3','DIRECT'):
        pr,meta=catalog(rows,which);preds[which]=pr;outputs[which]={'catalogue':meta,'metrics':scores(pr)}
    pr=[]
    for x in rows:
        if x['split']!='HELD':continue
        v=x['deltas']['DIRECT']['128/mean'];q=['Walking'] if v<0 else ['2-Back'] if v>0 else []
        pr.append({'label':x['label'],'subject':x['subject'],'pred':q,'reason':'AVAILABLE' if q else 'ZERO_SIGN'})
    preds['DIRECT_SIGN']=pr;outputs['DIRECT_SIGN']={'metrics':scores(pr)}
    cm={};dura={}
    for split in SPLITS:
        rr=[x for x in rows if x['split']==split]
        for h in SCALES:
            for view in ('PRE','POST'):
                cnt=Counter(v['status'] for x in rr for v in x['views'][str(h)][view].values());cm[f'{split}/{h}/{view}']=dict(cnt)
            if rr:dura[f'{split}/{h}']={'mean_pre_seconds':float(np.mean([x['durations'][str(h)][0] for x in rr])),'mean_post_seconds':float(np.mean([x['durations'][str(h)][1] for x in rr]))}
    z=outputs['F3']['metrics'];base=outputs['DIRECT_SIGN']['metrics']
    event_gate=all(support[k]['complete_subjects']>=v for k,v in zip(SPLITS,(5,2,3)))
    performance=bool(event_gate and z['coverage'] is not None and z['coverage']>=.9 and z['singleton_coverage']>=.5 and z['singleton_conditional_error']<=.1 and z['correct_singleton_rate']>=base['correct_singleton_rate'])
    out={'source_beat_count':count,'qualified_events':len(rows),'refused_events':len(refuse),'refusal_reasons':dict(Counter(reason for x in refuse for reason in x['reason'])),'support':support,'outputs':outputs,'field_status_counts':cm,'durations_aggregate':dura,'event_support_gate':event_gate,'joint_gate':performance,'catalogue_output_only_aggregate':True}
    return out,preds
def dump(p,v):Path(p).write_text(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n')
if __name__=='__main__':
    a=argparse.ArgumentParser()
    for k in ('data','core','output','detailed'):a.add_argument('--'+k,required=True)
    o=a.parse_args();p,s=protocol();download_checks(o.data,s);m=core(o.core,p);rows,refuse,count=one(o.data,m);out,preds=aggregate(rows,refuse,count)
    dump(o.output,out);dump(o.detailed,{'rows':rows,'refusals':refuse,'predictions':preds})
