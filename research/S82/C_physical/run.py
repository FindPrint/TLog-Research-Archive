"""S82-C: independent spatial phase measurement of actual seismic wave dispersion."""
from __future__ import annotations
import argparse, concurrent.futures, hashlib, json, os, struct, urllib.request
from pathlib import Path
import numpy as np
from scipy.signal.windows import tukey

ROOT=Path(__file__).resolve().parent
SOURCE=json.loads((ROOT/'SOURCES.json').read_text())
F=np.arange(8.,31.,2.)
K=np.arange(10,581,dtype=float)*.0025
EXPS=[1,2,3,4,5,8]
MODELS=[f'p{p}' for p in EXPS]+['free_power','quadratic']
def write(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n')
def read(path): return json.loads(path.read_text())
def git_blob(data): return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def assure(condition,message):
    if not condition: raise ValueError(message)
def download_record(record, raw):
    raw.mkdir(parents=True,exist_ok=True)
    p=raw/f"{record['id']}.dat"
    if not p.exists():
        url='https://raw.githubusercontent.com/jpvantassel/swprocess/'+SOURCE['commit']+'/'+record['path']
        last=None
        for _ in range(3):
            try:
                with urllib.request.urlopen(url,timeout=65) as resp: data=resp.read()
                assure(len(data)==record['bytes'] and git_blob(data)==record['git_blob_sha1'],'bad_source_hash')
                tmp=p.with_suffix('.tmp'); tmp.write_bytes(data); tmp.replace(p);break
            except Exception as exc: last=exc
        else: raise RuntimeError(f"download {record['id']}: {last}")
    data=p.read_bytes()
    assure(len(data)==record['bytes'] and git_blob(data)==record['git_blob_sha1'],'bad_source_hash')
    return data
def fetch_split(split,raw):
    records=[r for r in SOURCE['files'] if r['split']==split]
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        data=list(pool.map(lambda r:download_record(r,raw),records))
    return list(zip(records,data))
def seg2(data,record):
    assure(data[:2]==b'U:' and len(data)>32,'format_not_little_seg2')
    _,revision,ptable,n=struct.unpack_from('<HHHH',data)
    assure(revision==1 and n==24 and ptable>=4*n,'bad_file_header')
    pointers=struct.unpack_from('<'+'I'*n,data,32)
    assure(list(pointers)==sorted(set(pointers)) and pointers[0]>=32+ptable,'bad_pointers')
    values=[]; xs=[]; skews=[]
    for i,p in enumerate(pointers):
        marker,header,nbytes,ns,fmt=struct.unpack_from('<HHIIB',data,p)
        assure(marker==17442 and header>=32 and ns==1500 and nbytes==6000 and fmt==4,'bad_trace_header')
        end=p+header+nbytes
        assure(end<=len(data) and (i==n-1 or end<=pointers[i+1]),'truncated_trace')
        j=p+32; h={}
        while j<p+header:
            size=struct.unpack_from('<H',data,j)[0]
            if size==0:break
            assure(size>2 and j+size<=p+header,'bad_trace_text')
            parts=data[j+2:j+size].rstrip(b'\x00').decode('ascii').split(' ',1)
            if len(parts)==2: h[parts[0]]=parts[1].strip()
            j+=size
        assure(int(h['CHANNEL_NUMBER'])==i+1,'channel_number')
        assure(float(h['SAMPLE_INTERVAL'])==.001 and float(h['DELAY'])==-.5,'time_contract')
        assure(float(h['SOURCE_LOCATION'])==record['source_m'],'source_contract')
        assure(int(h['SHOT_SEQUENCE_NUMBER'])==record['id'],'shot_contract')
        x=float(h['RECEIVER_LOCATION']); assure(x==2*i,'receiver_contract')
        v=np.asarray(np.frombuffer(data,dtype='<f4',count=ns,offset=p+header),float)
        scale=float(h['DESCALING_FACTOR'])
        assure(np.isfinite(v).all() and np.std(v)>0 and np.isfinite(scale) and scale>0,'invalid_samples')
        values.append(v*scale); xs.append(x); skews.append(float(h['SKEW']))
    assure(np.max(skews)-np.min(skews)<1e-12,'differential_channel_skew')
    return np.array(values),np.array(xs)
def coeff(y):
    t=np.arange(y.shape[1],dtype=float)*.001
    win=tukey(t.size,.1)
    y=y-y.mean(axis=1,keepdims=True)
    return (y*win) @ np.exp(-2j*np.pi*np.outer(t,F))/win.sum()
def measure(record,data):
    y,x=seg2(data,record)
    X=coeff(y[:,500:]); N=coeff(y[:,:500])
    dist=np.abs(x-record['source_m'])
    steering=np.exp(1j*np.outer(dist,K))
    phi=X/np.maximum(np.abs(X),1e-100)
    coherence=np.abs(phi.T@steering)/24
    opposite=np.abs(phi.T@steering.conj())/24
    out=[]
    for i,f in enumerate(F):
        curve=coherence[i]; a=int(np.argmax(curve)); k=float(K[a]); coh=float(curve[a])
        other=float(np.max(curve[np.abs(K-k)>.18]))
        snr=float(np.median(np.abs(X[:,i])/np.maximum(np.abs(N[:,i]),1e-100)))
        reverse=float(np.max(opposite[i]))
        why=[]
        if snr<2:why.append('SNR')
        if coh<.6:why.append('coherence')
        if k<.05 or k>1.425:why.append('boundary')
        if coh-other<.05:why.append('ambiguous_peak')
        out.append({'f_hz':float(f),'k_rad_m':k,'coherence':coh,'snr':snr,'runner':other,'opposite_coherence':reverse,'eligible':not why,'reasons':why})
    return {'id':record['id'],'source_m':record['source_m'],'config':record['config'],'split':record['split'],'sha256':hashlib.sha256(data).hexdigest(),'rows':out,'valid_n':sum(r['eligible'] for r in out)}
def measures(split,raw):
    results=[]
    for r,b in fetch_split(split,raw):
        try:results.append(measure(r,b))
        except (ValueError,KeyError,struct.error) as exc:
            results.append({'id':r['id'],'source_m':r['source_m'],'config':r['config'],'split':split,'sha256':hashlib.sha256(b).hexdigest(),'rows':[],'valid_n':0,'refusal':str(exc)})
    return results
def eligible(shot):return shot['valid_n']>=4
def fit(shots):
    configs=sorted({s['config'] for s in shots})
    counts={g:sum(eligible(s) for s in shots if s['config']==g) for g in configs}
    assure(all(c>=3 for c in counts.values()),f'inadequate_DEV_coverage_{counts}')
    X=[];Y=[];W=[]
    for shot in shots:
        if not eligible(shot):continue
        rows=[r for r in shot['rows'] if r['eligible']]
        for r in rows:
            X.append(np.log(r['f_hz']));Y.append(np.log(r['k_rad_m']))
            W.append(1/(len(configs)*counts[shot['config']]*len(rows)))
    x,y,w=np.array(X),np.array(Y),np.array(W)
    models={}
    for p in EXPS:
        slope=2/p; intercept=float(np.sum(w*(y-slope*x))/w.sum())
        models[f'p{p}']={'coef':[intercept,slope,0.0],'p':p}
    for model,degree in [('free_power',1),('quadratic',2)]:
        design=np.column_stack([x**j for j in range(degree+1)])
        co=np.linalg.lstsq(design*np.sqrt(w[:,None]),y*np.sqrt(w),rcond=None)[0].tolist()
        co+= [0.0]*(3-len(co))
        models[model]={'coef':co,'p':2/co[1] if model=='free_power' and co[1]>0 else None}
    return {'models':models,'eligible_shots_by_config':counts,'weighted_rows':len(x)}
def evaluate(shots,fitdata):
    bymodel={}
    for m,spec in fitdata['models'].items():
        rby=[]
        for shot in shots:
            errs=[];bands={k:[] for k in ['low','mid','high']}
            point=[]
            for r in shot['rows']:
                f=r['f_hz'];lk=np.log(r['k_rad_m']);x=np.log(f);a,b,c=spec['coef'];pred=a+b*x+c*x*x
                err=abs(float(lk-pred));point.append({'f_hz':f,'pred_k_rad_m':float(np.exp(pred)),'log_error':err,'used':eligible(shot) and r['eligible']})
                if eligible(shot) and r['eligible']:
                    errs.append(err);bands['low' if f<=14 else 'mid' if f<=22 else 'high'].append(err)
            rby.append({'id':shot['id'],'config':shot['config'],'mae':float(np.mean(errs)) if errs else None,'median':float(np.median(errs)) if errs else None,'bands':{k:float(np.mean(v)) if v else None for k,v in bands.items()},'points':point})
        groups={}
        for g in sorted({s['config'] for s in shots}):
            v=[r['mae'] for r in rby if r['config']==g and r['mae'] is not None]
            groups[g]={'admissible':len(v)>=3,'shot_n':len(v),'mae':float(np.mean(v)) if len(v)>=3 else None}
        groupmae=[r['mae'] for r in groups.values() if r['admissible']]
        bymodel[m]={'groups':groups,'balanced_mae':float(np.mean(groupmae)) if len(groupmae)==len(groups) else None,'shots':rby}
    return bymodel
def report(shots,models):
    ds={'groups_total':len(set(s['config'] for s in shots)),'shots_total':len(shots),'eligible_shots':sum(eligible(s) for s in shots),'eligible_freq_points':sum(s['valid_n'] for s in shots),'measured_freq_points':sum(len(s['rows']) for s in shots),'reasons':{},'mae':{m:d['balanced_mae'] for m,d in models.items()},'group_mae':{m:d['groups'] for m,d in models.items()}}
    for s in shots:
        for r in s['rows']:
            for why in r['reasons']:ds['reasons'][why]=ds['reasons'].get(why,0)+1
    ref=models['p4']['groups']; gains={}
    for m,d in models.items():
        gains[m]={g:(ref[g]['mae']-d['groups'][g]['mae'])/ref[g]['mae'] if ref[g]['admissible'] and d['groups'][g]['admissible'] and ref[g]['mae']>0 else None for g in ref}
    ds['gain_vs_p4_by_group']=gains
    ds['criteria_descriptive_only']=[m for m,g in gains.items() if m!='p4' and all(v is not None and v>=.10 for v in g.values())]
    return ds
def main():
    pa=argparse.ArgumentParser();pa.add_argument('mode',choices=['dev','held','selftest']);pa.add_argument('--out',type=Path);pa.add_argument('--raw',type=Path);pa.add_argument('--fit',type=Path);pa.add_argument('--permit');a=pa.parse_args()
    if a.mode=='selftest':
        # phase-algebra and source geometry sanity, never synthetic physical evidence
        x=np.arange(24)*2.;k=.76
        assert abs(np.abs(np.mean(np.exp(-1j*k*x)*np.exp(1j*k*x)))-1)<1e-15
        assert abs(np.log(10*(3**4)/10)-4*np.log(3))<1e-15
        assert git_blob(b'test')=='30d74d258442c7c65512eafab474568dd706c430'
        print('3 self-tests OK');return
    assure(a.out is not None and a.raw is not None,'need out and raw')
    if a.out.exists():raise ValueError('refuse output overwrite')
    if a.mode=='held':assure(a.permit=='REMOTE_PREHELD_EXACT_READBACK_GO' and a.fit is not None,'held gate')
    shots=measures(a.mode.upper(),a.raw)
    write(a.out/'readings.json',shots)
    try:
        fitted=fit(shots) if a.mode=='dev' else read(a.fit)
    except ValueError as exc:
        write(a.out/'summary.json',{'status':'NON_ESTIMABLE','reason':str(exc),'eligible_shots':sum(eligible(s) for s in shots)})
        print(exc);return
    if a.mode=='dev':write(a.out/'fit.json',fitted)
    results=evaluate(shots,fitted);write(a.out/'predictions.json',results)
    summary=report(shots,results);write(a.out/'summary.json',summary);print(json.dumps(summary,indent=2))
if __name__=='__main__':
    main()
