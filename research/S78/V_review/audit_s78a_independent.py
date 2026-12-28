#!/usr/bin/env python3
"""Independent S78-A audit: derived traces, paired exposures, frozen predictions,
physical configuration weighting and repeatability envelope. No HELD refit.
Optional --raw checks raw source hashes when source files were acquired separately.
"""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1";os.environ["OMP_NUM_THREADS"]="1"
import json,hashlib,argparse,re,math,io,importlib.util
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product,combinations
import numpy as np
from scipy.special import expit

class Audit:
    def __init__(self):self.n=0
    def check(self,ok,msg):
        self.n+=1
        if not ok:raise AssertionError(msg)
    def close(self,x,y,msg,tol=1e-10):
        self.check(np.shape(x)==np.shape(y) and np.allclose(x,y,rtol=tol,atol=tol,equal_nan=True),msg)
def audit(bank,raw=False):
    a=Audit()
    read=lambda f:json.loads((bank/f).read_text())
    sha=lambda f:hashlib.sha256((bank/f).read_bytes()).hexdigest()
    p=read('protocol.json');dev=read('DEV.json');held=read('HELD.json');fit=read('FIT.json');sp=read('predictions.json');metrics=read('results.json')
    dev_a=read('DEV_audit.json');held_a=read('HELD_audit.json')
    ref=read('C7_DEV_REFERENCE.json');ht=read('C7_HELD_ENVELOPE.json')
    for line in (bank/'FIT_FROZEN.sha256').read_text().splitlines():
        h,n=line.split(maxsplit=1)
        if (bank/n).exists():a.check(sha(n)==h,'freeze: '+n)
    if raw:
        for l in (bank/'SOURCE_ARCHIVES.sha256').read_text().splitlines():
            h,n=l.split(maxsplit=1);a.check(sha(n)==h,'source raw '+n)
    raw_checks=0
    if raw:
        # Parse only with the archive reader, no import of any model or score code.
        spec=importlib.util.spec_from_file_location("physical_archive_reader",bank/'read_archive.py')
        reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader)
        table={r['member']:r for r in dev+held}
        for cfg in p['dev']+p['held']:
            for name,buf in reader.files(bank/f'raw/modified_{cfg}.7z'):
                r=table[name];a.check(hashlib.sha256(buf).hexdigest()==r['file_sha256'],'member hash')
                ar=np.loadtxt(io.BytesIO(buf));a.check(ar.shape==(16384,4),'measured columns')
                time,force,acc=ar[:,0],ar[:,1],ar[:,3]
                for x,k in ((time,'time_sha256'),(force,'force_sha256')):
                    a.check(hashlib.sha256(x.astype('<f8').tobytes()).hexdigest()==r[k],k)
                a.close(np.max(np.abs(time-np.arange(len(time))/65536)),r['time_max_grid_error_s'],'raw time grid',tol=1e-15)
                force0=force-np.mean(force[:128]);trigger=int(np.abs(force0[:512]).argmax())
                a.check(trigger==r['peak_index'],'raw trigger')
                a.close(abs(force0[trigger]),r['peak_force_N'],'raw force')
                impulse=np.sum(np.abs(force0[trigger-64:trigger+256]))/65536
                a.close(impulse,r['absolute_impulse_Ns'],'raw impulse')
                normacc=(acc-np.mean(acc[:128]))/impulse
                if r['status']=='OK':
                    for w0 in p['raw_support_lengths']:
                        x=normacc[trigger:trigger+w0]
                        rms=lambda z:np.sqrt(np.mean(z*z))
                        fx=r['windows'][str(w0)]['physical']
                        a.close(math.log(rms(x)),fx['log_rms'],'raw RMS')
                        a.close(math.log(max(abs(x))),fx['log_peak'],'raw peak')
                        a.close(math.log(rms(x[:len(x)//2])/rms(x[len(x)//2:])),fx['log_half_ratio'],'raw half ratio')
                        a.close(np.mean(((x-x.mean())/x.std())**3),fx['skew'],'raw skew')
                        a.close(np.mean(np.signbit(x[:-1])!=np.signbit(x[1:])),fx['zero_crossing'],'raw crossings')
                        a.close(np.corrcoef(x[:-1],x[1:])[0,1],fx['lag1'],'raw lag')
                        freq=np.fft.rfftfreq(len(x),1/65536);power=np.abs(np.fft.rfft((x-x.mean())*np.hanning(len(x))))**2
                        select=(freq>0)&(freq<=2000);tot=np.sum(power[select])
                        a.close(freq[select][np.argmax(power[select])],fx['peak_hz'],'raw FFT peak')
                        a.close(math.log(tot),fx['log_power_0_2000'],'raw FFT power')
                        for lo,hi in ((0,150),(150,500),(500,1000),(1000,2000)):
                            a.close(np.sum(power[(freq>lo)&(freq<=hi)])/tot,fx[f'power_{lo}_{hi}'],'raw spectral fraction')
                raw_checks+=1
        a.check(raw_checks==len(table),'all source members checked')
    a.check(set(p["dev"]).isdisjoint(p['held']),'split disjoint')
    D=tuple(p['designs'])
    W=[str(w) for w in p['raw_support_lengths']]
    def split(data,configs,recorded):
        d={};events=0;qualified=0
        for r in data:
            k=(r['config'],r['e'],r['s'],r['r'])
            a.check(k not in d,'unique path')
            a.check(r['config'] in configs,'configuration split')
            a.check(re.fullmatch(r'modified_(M\d(?:-M\d)?)/(M\d(?:-M\d)?)_E([1-4])Z_S([1-3])Z_Test_([1-3])\.txt',r['member']) is not None,'member path syntax')
            a.check(r['member'].endswith(f"{r['config']}_E{r['e']}Z_S{r['s']}Z_Test_{r['r']}.txt"),'member identifier')
            d[k]=r
            if r['status']=='OK':
                qualified+=1
                a.check(r['row_count']==16384 and r['time_max_grid_error_s']<=8e-9,'time support')
                a.check(128<=r['peak_index']<=511 and r['peak_force_N']>20 and r['absolute_impulse_Ns']>0,'force support')
                for w in W:
                    b=r['windows'][w]['battery'];x=b['fields'];a.check(len(x)==29,'29 fields')
                    a.check(all(v['status'] not in ('AVAILABLE_POINT','AVAILABLE_ZERO') or v['value'] is not None for v in x.values()),'available values nonmissing')
        a.check(set(d)==set(product(configs,range(1,5),range(1,4),range(1,4))),'complete crossed design')
        exposures=defaultdict(Counter);rows=[];ids=[]
        for c in sorted(configs):
            ss=[r for r in data if r['config']==c];assert len(ss)==36
            for e,r in product(range(1,5),range(1,4)):
                traces=[d[(c,e,s,r)] for s in range(1,4)]
                same=len({(t.get('force_sha256'),t.get('time_sha256')) for t in traces})==1 and None not in (traces[0].get('force_sha256'),traces[0].get('time_sha256'))
                rec=next(x for x in recorded[c]['event_identity'] if (x['input'],x['repeat'])==(e,r))
                a.check(same==rec['force_time_exact_same'] and rec['three_members'],'event identity')
                events+=same
            # Product enumeration based on protocol, four matched alternatives per eligible anchor.
            for e,s,r1,r2,e2,s2 in product(range(1,5),range(1,4),range(1,4),range(1,4),range(1,5),range(1,4)):
                if r1==r2 or e2==e or s2==s:continue
                # one trace from distinct numbered first and second trigger event
                first=d[c,e,s,r1]
                alts=[d[c,e,s,r2],d[c,e2,s,r2],d[c,e,s2,r2],d[c,e2,s2,r2]]
                if not all(x['status']=='OK' for x in [first]+alts):continue
                for design,second in zip(D,alts):
                    a.check((first['e'],first['r'])!=(second['e'],second['r']),'distinct impact event')
                    a.check((first['e']!=second['e'])==(design in ('EXC','JOINT')) and (first['s']!=second['s'])==(design in ('SENS','JOINT')),'design constraint')
                    exposures[c,design].update([first['member'],second['member']])
                    rows.append((first,second));ids.append({'config':c,'label':int('-' in c),'index':[e,s,r1,r2,e2,s2],'design':design})
            balanced=all(exposures[c,d]==exposures[c,'REP'] for d in D)
            a.check(balanced==recorded[c]['balanced_marginal'],'exposure balance')
            a.check(recorded[c]['qualified_portfolios_per_design']==sum(x['config']==c and x['design']=='REP' for x in ids),'portfolio count')
            a.check(recorded[c]['qualified']==sum(x['status']=='OK' for x in ss),'qualified count')
            a.close(recorded[c]['max_time_grid_error_s'],max(x.get('time_max_grid_error_s',0) for x in ss),'max time deviation')
        return rows,ids,events,qualified
    _,_,ev_dev,n_dev=split(dev,p['dev'],dev_a)
    rows,ids,ev_held,n_held=split(held,p['held'],held_a)
    a.check(ids==sp['row_index'],'predictions row identities')
    def feat(rec,w,fields):
        b=rec['windows'][w];vals=dict(b['physical'])
        for e in range(1,5):vals[f'input_{e}']=int(e==rec['e'])
        for s in range(1,4):vals[f'response_{s}']=int(s==rec['s'])
        for k in fields:
            v=b['battery']['fields'][k];x=v['value']
            if k=='SpectralRegime':
                for cat in ('powerlaw_fbm','nonqualified_spectrum'):vals[f'TLog:{k}:{cat}']=None if x is None else int(x==cat)
            else:
                qualified=v['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO')
                if k=='MaxLyapunov':qualified &= v.get('support_qualification')=='AVAILABLE_LOCAL_DESCRIPTIVE'
                if k=='LevinaBickel':qualified &= v.get('known_support',{}).get('qualification',{}).get('status')=='AVAILABLE_DESCRIPTIVE'
                vals['TLog:'+k]=x if qualified else None
        return vals
    labels=np.array([x['label'] for x in ids]);cfg=np.array([x['config'] for x in ids]);design=np.array([x['design'] for x in ids])
    # Independent explicit matrix construction, frozen fit only.
    scores_count=0
    for w in W:
        for rep,f in fit[w].items():
            XX=[]
            table={r['member']:feat(r,w,f['features']) for r in held if r['status']=='OK'}
            for x,y in rows:
                vals={'a:'+k:v for k,v in table[x['member']].items()}
                vals.update({'b:'+k:v for k,v in table[y['member']].items()})
                a.check(set(vals)==set(f['names']),'frozen feature schema')
                XX.append([vals[n] for n in f['names']])
            X=np.asarray(XX,dtype=float);expanded=np.concatenate((X,~np.isfinite(X)),axis=1);Z=[]
            for i in f['transform']['indices']:
                v=expanded[:,i]
                a.check(f['transform']['kind'][str(i)]=='VALUE','transform kind')
                lo,hi,med,center,sd=f['transform']['prep'][str(i)]
                a.check(sd>0 and lo<=med<=hi,'transform scale')
                Z.append((np.where(np.isfinite(v),np.clip(v,lo,hi),med)-center)/sd)
            prob=expit(np.array(Z).T@np.array(f['coef'])+f['intercept'])
            a.close(prob,sp['probabilities'][w][rep],'frozen probability '+w+rep)
            scores_count+=len(prob)
            for key in ['ALL_CONFIGS']+sorted(set(cfg)):
                for des in D:
                    include=sorted(set(cfg)) if key=='ALL_CONFIGS' else [key]
                    per=[];count=0
                    for c in include:
                        z=(cfg==c)&(design==des)
                        if not z.any():continue
                        pz=prob[z];yz=labels[z];count+=int(z.sum())
                        per.append([np.mean((pz-yz)**2),np.mean(np.abs(pz-yz)),np.mean((pz>=.5)==yz)])
                    if not per:continue
                    rec=metrics[w][rep][key][des]
                    a.close(np.mean(per,axis=0),[rec[x] for x in ('brier','mae','accuracy')],'score '+w+rep+key+des)
                    a.check(count==rec['overlapping_views'],'overlap count')
    # Check empirical per-feature repeatability envelope from 4 DEV configs,
    # compare held any-field exceedance; no iid significance inferred.
    for w in W:
        by=defaultdict(list)
        for r in dev:
            if r['status']=='OK':by[r['config'],r['e'],r['s']].append(r)
        delta=defaultdict(list)
        for records in by.values():
            for x,y in combinations(records,2):
                u=x['windows'][w]['physical'];v=y['windows'][w]['physical']
                for k in u:
                    if u[k] is not None and v[k] is not None:delta[k].append(abs(u[k]-v[k]))
        for k,v in delta.items():
            v=sorted(v)
            q=v[math.ceil(.95*(len(v)-1))]
            a.close(q,ref[w][k]['empirical_q95'],'repeat scale')
            a.check(len(v)==ref[w][k]['pairs'],'repeat scale pair count')
        for cfgname in p['held']:
            by=defaultdict(list)
            for r in held:
                if r['config']==cfgname and r['status']=='OK':by[r['e'],r['s']].append(r)
            n=alerts=missing=0
            for records in by.values():
                for x,y in combinations(records,2):
                    u=x['windows'][w]['physical'];v=y['windows'][w]['physical']
                    vals=[abs(u[k]-v[k])>q['empirical_q95'] for k,q in ref[w].items() if u[k] is not None and v[k] is not None]
                    if len(vals)!=len(ref[w]):missing+=1
                    else:n+=1;alerts+=any(vals)
            rec=ht[w][cfgname]
            a.check((n,alerts,missing)==(rec['overlapping_pairs'],rec['any_feature_envelope_exceedance'],rec['unavailable']),'held repeatability summary')
    return {'checks':a.n,'dev_channel_records_qualified':n_dev,'held_channel_records_qualified':n_held,
            'dev_force_time_matching_impact_events':ev_dev,'held_force_time_matching_impact_events':ev_held,
            'predictions_verified':scores_count,'raw_source_members_verified':raw_checks,'held_independent_configurations':len(p['held']),
            'qualification':'Historical replay feasibility only; 72 impacts / 216 path-channel records across six configurations if all force-time hashes match. Two held configurations cannot support significant transfer inference. No raw source distribution in review.'}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--bank',type=Path,required=True);p.add_argument('--raw',action='store_true')
    args=p.parse_args();print(json.dumps(audit(args.bank,args.raw),indent=2,sort_keys=True))
