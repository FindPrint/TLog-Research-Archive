"""Independent S130-D review. Read authorized inputs; emit only aggregate counts."""
import argparse, collections, hashlib, json, math
from pathlib import Path
import h5py,numpy as np
from sklearn.linear_model import Ridge
from sklearn.ensemble import ExtraTreesRegressor
C=collections.Counter()
def check(v,k):assert bool(v),k;C[k]+=1
def close(a,b,abs_=1e-10):return math.isclose(float(a),float(b),abs_tol=abs_,rel_tol=1e-10)
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        while b:=f.read(2**20):h.update(b)
    return h.hexdigest()
def read(g,scale):return (g['data'][()].astype(np.float64)*float(g['data'].attrs['conversion'])+float(g['data'].attrs.get('offset',0.)))*scale
def valid_unit(g,u):
    attr=g['data'].attrs
    return attr.get('unit')==u and math.isfinite(float(attr.get('conversion',np.nan))) and attr['conversion']>0
def find(f):
    cand=[];counts=collections.Counter()
    for name,g in f['acquisition'].items():
        if not(g.attrs.get('neurodata_type')=='CurrentClampSeries' and 'subthreshold' in g.attrs.get('stimulus_description','').lower()):continue
        counts['subthreshold_sweeps']+=1
        b=f['stimulus/presentation'].get(name.replace('AD0','DA0'))
        if b is None or b.attrs.get('neurodata_type')!='CurrentClampStimulusSeries' or not valid_unit(g,'volts') or not valid_unit(b,'amperes'):
            counts['units_or_pair']+=1;continue
        if g['starting_time'].attrs['rate']!=50000 or b['starting_time'].attrs['rate']!=50000 or abs(float(np.asarray(g['starting_time'][()]).reshape(-1)[0])-float(np.asarray(b['starting_time'][()]).reshape(-1)[0]))>1e-6 or g['data'].shape!=b['data'].shape:
            counts['clock_or_length']+=1;continue
        cur=read(b,1e12)
        if not np.isfinite(cur).all():counts['nonfinite_command']+=1;continue
        boundaries=np.concatenate(([0],np.where(cur[:-1]!=cur[1:])[0]+1,[len(cur)]))
        for a,z in zip(boundaries[:-1],boundaries[1:]):
            amp=cur[a]
            if amp<-150 or amp>-20 or z-a<47500 or a<12500 or z+12500>len(cur):continue
            if not(np.all(np.abs(cur[a-12500:a])<=1) and np.all(np.abs(cur[z:z+12500])<=1)):continue
            cand.append((abs(amp+50),int(g.attrs['sweep_number']),int(a),int(z),float(amp),name))
    counts['candidate_pulses']=len(cand)
    return sorted(cand),counts
def desc(x):
    t=(np.arange(len(x))-(len(x)-1)/2)/50000
    return {'mean':math.fsum(x)/len(x),'SD':float(np.std(x,ddof=1)),'lag1':float(np.corrcoef(x[:-1],x[1:])[0,1]) if np.std(x[:-1])>0 and np.std(x[1:])>0 else None,'slope':float((x-x.mean())@t/(t@t))}
def compare_feature(a,b):
    if a is None or b is None:return a is None and b is None
    if isinstance(a,str) or isinstance(b,str):return a==b
    return close(a,b)
def encode(tr,he,mode):
    a=[];b=[];schema_test_only=0
    for k in sorted(tr[0][mode]):
        t=[r[mode][k] for r in tr];h=[r[mode][k] for r in he]
        cats=sorted({v for v in t if isinstance(v,str)})
        if not cats and any(isinstance(v,str) for v in h):schema_test_only+=1
        if cats:
            for c in cats:a.append([v==c for v in t]);b.append([v==c for v in h])
            a.append([v not in cats for v in t]);b.append([v not in cats for v in h]);continue
        tt=np.array([np.nan if v is None else v for v in t],float);hh=np.array([np.nan if v is None else v for v in h],float)
        ok=np.isfinite(tt);okh=np.isfinite(hh);a.append(~ok);b.append(~okh)
        if not ok.any():continue
        med=float(np.median(tt[ok]));tfilled=np.where(ok,tt,med);hfilled=np.where(okh,hh,med)
        sd=float(np.std(tfilled))
        if sd<=32*np.spacing(max(abs(tfilled))):continue
        a.append((tfilled-med)/sd);b.append((hfilled-med)/sd)
    return np.array(a).T,np.array(b).T,schema_test_only
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--D',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    p=a.D/'public';priv=a.D/'private';load=lambda f:json.loads(f.read_text())
    sel=load(p/'selection.json');res=load(p/'results.json');det=load(priv/'detail.json');meta=load(priv/'dandi_001455_version.json');dig=load(p/'source_digests.json')
    check(meta['identifier']=='DANDI:001455' and meta['version']=='0.250625.2239' and meta['doi']=='10.48324/dandi.001455/0.250625.2239','dataset_version')
    check('spdx:CC-BY-4.0' in meta['license'] and any(x['status']=='dandi:OpenAccess' for x in meta['access']),'license_open')
    pages=[load(priv/f'dandi_001455_assets{i}.json') for i in (1,2)]
    assets=pages[0]['results']+pages[1]['results'];check(len(assets)==1528==pages[0]['count'],'asset_count')
    check(len({x['asset_id'] for x in assets})==1528,'asset_uniqueness')
    by={}
    for aa in assets:
        if aa['path'].endswith('.nwb'):by.setdefault(aa['path'].split('/')[0],[]).append(aa)
    candidates=sorted([min(v,key=lambda x:(x['size'],x['path'])) for v in by.values()],key=lambda x:(x['size'],x['path']))
    check(len(by)==424,'subject_prefix_count')
    selected=sel['files'];lookup={r['index']:r for r in det['rows']}
    ids=collections.defaultdict(set);counts=collections.Counter();qualification=collections.Counter();field_status=collections.Counter();no_leak=0
    for idx,s in enumerate(selected):
        check(s['index']==idx and s['split']==('PILOT' if idx==0 else 'TRAIN' if idx<=8 else 'HELD'),'selection_split')
        check(s['asset_id']==candidates[idx]['asset_id'] and s['path']==candidates[idx]['path'] and s['size']==candidates[idx]['size'],'metadata_selection')
        fpath=priv/'data'/f'{idx:02}.nwb';check(fpath.stat().st_size==s['size']==dig[idx]['size'],'bytes')
        hh=sha(fpath);check(hh==dig[idx]['digest']['dandi:sha2-256']==res['source_proof'][idx]['sha256'],'official_SHA256')
        with h5py.File(fpath,'r') as f:
            subject=f['general/subject/subject_id'][()].decode();ids[s['split']].add(subject)
            check(subject==s['path'].split('/')[0].removeprefix('sub-'),'subject_id')
            if idx==0:check(idx not in lookup,'pilot_excluded');continue
            cand,c=find(f);counts.update(c)
            q=None
            if not cand:status='NO_PULSE'
            else:
                _,sweep,on,off,amp,key=cand[0];g=f['acquisition'][key]
                v=read(g,1000)
                if not np.isfinite(v).all():status='NONFINITE_VOLTAGE'
                else:
                    baseline=math.fsum(v[on-5000:on])/5000
                    if not -110<=baseline<=-35:status='BASELINE_OUTSIDE'
                    else:
                        status='QUALIFIED';q=lookup[idx]
                        check((q['sweep'],q['on'],q['off'])==(sweep,on,off),'ranked_pulse')
                        check(q['split']==s['split'],'qualified_split')
                        start=v[off:off+1000]-baseline
                        target=math.fsum(abs(vv-baseline) for vv in v[off+5000:off+10000])/5000
                        check(q['future_bound']==[off+5000,off+10000] and q['prefix_bound']==[off,off+1000] and off+1000<off+5000,'disjoint_target')
                        no_leak+=1
                        check(close(target,q['target']),'target')
                        direct={'amp':amp,'base':baseline,'end_minus_base':math.fsum(v[off-5000:off])/5000-baseline,'last':start[-1]}
                        # Analyze a fixed grid analytically: least squares amplitude per tau.
                        t=np.arange(1000)/50000;taus=np.geomspace(.001,.2,61);basis=np.exp(-t[None,:]/taus[:,None]);A=(basis@start)/np.sum(basis*basis,axis=1)
                        errors=np.mean((start[None,:]-A[:,None]*basis)**2,axis=1);j=int(np.argmin(errors));tau=taus[j]
                        exp=abs(A[j])*math.fsum(np.exp(-np.arange(5000,10000)/50000/tau))/5000
                        direct.update(exp_target=exp,exp_tau=tau,exp_A=A[j]);direct.update({'full/'+k:v for k,v in desc(start).items()})
                        ds={n:desc(start[-n:]) for n in (128,256,512)}
                        for n,x in ds.items():direct.update({str(n)+'/'+k:v for k,v in x.items()})
                        for k in ds[128]:direct['signed/'+k]=ds[512][k]-ds[128][k] if ds[512][k] is not None and ds[128][k] is not None else None
                        check(set(direct)==set(q['direct']),'direct_schema')
                        for k,v in direct.items():check(compare_feature(v,q['direct'][k]),'direct_feature')
                        check(close(abs(start[-1]),q['persist']) and close(exp,q['exp']),'simple_comparators')
                        for n,ff in q['fields'].items():
                            check(int(n) in (128,256,512) and len(ff)==29,'29_registry')
                            for k,ffv in ff.items():
                                field_status[f'{s["split"]}|{n}|{k}|{ffv["status"]}']+=1
                                check(ffv['value'] is None or isinstance(ffv['value'],str) or math.isfinite(ffv['value']),'field_value')
            qualification[s['split']+'/'+status]+=1;check((idx in lookup)==(status=='QUALIFIED'),'qualification')
    check(len(ids['PILOT'])==1 and len(ids['TRAIN'])==8 and len(ids['HELD'])==4 and sum(map(len,ids.values()))==len(set.union(*ids.values()))==13,'subject_disjoint')
    check(dict(counts)==res['sweeps'],'sweep_counts');check(dict(qualification)==res['qualification'],'qualification_counts')
    check(dict(field_status)==res['field_status'] and res['slots']==len(lookup)*87,'battery_counts')
    tr=[r for r in det['rows'] if r['split']=='TRAIN'];he=[r for r in det['rows'] if r['split']=='HELD'];yt=np.array([r['target'] for r in tr]);yh=np.array([r['target'] for r in he]);mae={}
    schema=0
    for mode in ('direct','union'):
        X,Y,leak=encode(tr,he,mode);schema+=leak
        check(X.shape[1]==Y.shape[1]==res['comparison']['columns'][mode],'train_only_columns')
        for k,m in [('Ridge',Ridge(alpha=10)),('ET',ExtraTreesRegressor(n_estimators=128,min_samples_leaf=2,random_state=130,n_jobs=1))]:
            m.fit(X,yt);v=m.predict(Y);key=mode+'/'+k
            check(np.allclose(v,det['predictions'][key],rtol=0,atol=1e-10),'refit_prediction')
            mae[key]=float(np.mean(abs(v-yh)))
    for k in ('persist','exp'):mae[k]=float(np.mean(abs(np.array([r[k] for r in he])-yh)))
    for k,v in mae.items():check(close(v,res['comparison']['MAE_mV'][k],1e-11),'MAE')
    gate=all(mae['union/'+k]<=.9*min(mae['direct/'+k],mae['persist'],mae['exp']) for k in ('Ridge','ET'))
    check(gate==res['comparison']['gate_descriptive']==False,'descriptive_gate_fail')
    check((priv/'detail_R1.json').read_bytes()==(priv/'detail.json').read_bytes(),'R0_R1_detail_exact')
    check((p/'results_R0.json').read_bytes()==(p/'results.json').read_bytes(),'R0_R1_aggregate_exact')
    out=dict(assertions=sum(C.values()),checks=dict(C),dataset=dict(identifier=meta['identifier'],version=meta['version'],doi=meta['doi'],license='CC-BY-4.0',metadata_assets=1528,subject_prefixes=len(by),selected=len(selected)),qualified=dict(TRAIN=len(tr),HELD=len(he)),source_digest_count=len(selected),nonoverlap_prefix_target=no_leak,train_schema_test_only=schema,MAE_mV=mae,gate_descriptive=bool(gate),notes=['No new source retrieval; private authorized source used read-only, no IDs/rows emitted.','R0 type schema considered HELD values, corrected in R1 to TRAIN-only. No active test-only category; independent TRAIN-only refits match. R0 and R1 detailed and aggregate results are byte-identical.','Full-voltage finiteness is post-acquisition qualification, not prospective selection.','Fixed-grid exponential fit has no explicit noise/resolution refusal in source.','Same-lab and same voltage sensor, no external cohort/mechanism confirmation.'])
    a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
