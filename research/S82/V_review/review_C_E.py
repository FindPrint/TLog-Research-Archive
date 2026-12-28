"""Independent read-only audit of S82-C/E (not the experiment scripts).
Uses FFT bins instead of direct Fourier summation, a fresh SEG2 decoder,
weighted normal equations, exact rational determinants, and algebraic witnesses.
Raw seismic files stay external to the evidence ZIP; reproduction fetches only
when explicitly asked via --fetch-public. The original HELD has already opened.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import argparse
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction as Q
from itertools import combinations
import hashlib
import json
import math
from pathlib import Path
import tempfile
import urllib.request
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
C=ROOT/'C';E=ROOT/'E'
N=0


def ok(a,name):
    global N
    if not bool(a):raise AssertionError(name)
    N+=1


def near(a,b,name,tol=2e-10):
    ok(np.allclose(a,b,rtol=tol,atol=tol),name)


def read(path):return json.loads(path.read_text())


def checksum_file(root,name):
    for row in (root/name).read_text().splitlines():
        digest,p=row.split(maxsplit=1); f=root/p.strip('* ')
        ok(f.exists() and hashlib.sha256(f.read_bytes()).hexdigest()==digest,str(f.name))


def fetch(record,source,allow):
    f=C/('raw_'+record['split'].lower())/(str(record['id'])+'.dat')
    if f.exists():return f.read_bytes()
    if allow:
        url='https://raw.githubusercontent.com/jpvantassel/swprocess/'+source['commit']+'/'+record['path']
        with urllib.request.urlopen(url,timeout=90) as response:return response.read()
    raise FileNotFoundError(f'{f.name} absent: --fetch-public allowed for public data, no write to C')


def decode(data,record):
    # byte offsets from SEG2 data specification; no direct import of run.py.
    def uint(start,n):return int.from_bytes(data[start:start+n],'little')
    ok(data[0:2]==b'U:' and uint(2,2)==1 and uint(6,2)==24,'file header')
    ptr=[uint(32+i*4,4) for i in range(24)];ok(ptr==sorted(set(ptr)),'ptr order')
    traces=[]; skews=[]
    for i,p in enumerate(ptr):
        header=uint(p+2,2); n=uint(p+8,4)
        ok(uint(p,2)==17442 and n==1500 and uint(p+4,4)==4*n and data[p+12]==4,'trace header')
        ok(p+header+4*n<=(ptr[i+1] if i<23 else len(data)),'trace length')
        j=p+32; attrs={}
        while j+2<=p+header:
            length=uint(j,2)
            if length==0:break
            ok(length>2 and j+length<=p+header,'header string length')
            row=data[j+2:j+length].strip(b'\x00 ').decode('ascii').split(' ',1)
            if len(row)==2: attrs[row[0]]=row[1].strip()
            j+=length
        ok(float(attrs['RECEIVER_LOCATION'])==2*i and int(attrs['CHANNEL_NUMBER'])==i+1 and float(attrs['SOURCE_LOCATION'])==record['source_m'],'receiver/source/channel')
        ok(float(attrs['SAMPLE_INTERVAL'])==.001 and float(attrs['DELAY'])==-.5 and int(attrs['SHOT_SEQUENCE_NUMBER'])==record['id'],'time/shot')
        vals=np.frombuffer(data[p+header:p+header+4*n],dtype='<f4').astype('float64');scale=float(attrs['DESCALING_FACTOR']);ok(np.all(np.isfinite(vals)) and np.ptp(vals)>0 and scale>0,'finite traces');traces.append(vals*scale);skews.append(float(attrs['SKEW']))
    ok(np.ptp(skews)<1e-12,'skew')
    return np.asarray(traces)


def coeff_fft(y,frequencies):
    n=y.shape[-1];xx=np.arange(n)/(n-1);taper=np.ones(n);l=xx<.05;r=xx>.95
    taper[l]=.5*(1-np.cos(np.pi*xx[l]/.05)); taper[r]=.5*(1-np.cos(np.pi*(1-xx[r])/.05))
    ids=frequencies*n/1000
    ok(np.allclose(ids,np.rint(ids),atol=1e-15),'FFT bin contract')
    # exactly integral-bin frequencies (zero padding not required)
    return np.fft.rfft((y-np.mean(y,axis=1,keepdims=True))*taper,axis=1)[:,np.rint(ids).astype(int)]/np.sum(taper)


def audit_measurements(source,allow):
    readings={k:read(C/k.lower()/'readings.json') for k in ('DEV','HELD')};byid={g['id']:g for v in readings.values() for g in v}
    ok(len(byid)==30,'30 distinct shots');ok(set(byid)==set(range(6,21))|set(range(26,41)),'ids')
    freqs=np.arange(8,31,2); kgrid=np.arange(10,581)*.0025
    maximum=0.; spectrum_pass=0
    for rec in source['files']:
        data=fetch(rec,source,allow);g=byid[rec['id']]
        ok(len(data)==rec['bytes'],'source bytes');ok(hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==rec['git_blob_sha1'],'source git blob')
        ok(hashlib.sha256(data).hexdigest()==g['sha256'],'raw SHA');ok((g['source_m'],g['config'],g['split'])==(rec['source_m'],rec['config'],rec['split']),'group metadata')
        y=decode(data,rec);X=coeff_fft(y[:,500:],freqs);Noise=coeff_fft(y[:,:500],freqs)
        # independently use angle decomposition and explicit mean, not phase matrix product.
        phase=np.angle(X); dist=np.abs(np.arange(24)*2-rec['source_m'])
        vals=[]
        for j,r in enumerate(g['rows']):
            ok(r['f_hz']==freqs[j],'frequencies');angles=phase[:,j,None]+dist[:,None]*kgrid
            corr=np.hypot(np.cos(angles).mean(axis=0),np.sin(angles).mean(axis=0));ii=np.argmax(corr);k=kgrid[ii];peak=corr[ii]
            opp=phase[:,j,None]-dist[:,None]*kgrid;opposite=np.max(np.hypot(np.cos(opp).mean(axis=0),np.sin(opp).mean(axis=0)))
            runner=np.max(corr[np.abs(kgrid-k)>.18]);snr=np.median(np.abs(X[:,j])/np.maximum(np.abs(Noise[:,j]),1e-100))
            got=[k,peak,runner,opposite,snr];ref=[r[z] for z in ['k_rad_m','coherence','runner','opposite_coherence','snr']]
            near(got,ref,'FFT vs direct measurements',2e-9);maximum=max(maximum,float(np.max(np.abs(np.array(got)-ref))))
            why=[]
            if snr<2:why.append('SNR')
            if peak<.6:why.append('coherence')
            if k<.05 or k>1.425:why.append('boundary')
            if peak-runner<.05:why.append('ambiguous_peak')
            ok(why==r['reasons'] and r['eligible']==(not why),'row qualification');vals.append(not why);spectrum_pass+=1
        ok(len(g['rows'])==12 and sum(vals)==g['valid_n'],'valid count')
    return readings,dict(measurements=spectrum_pass,maximum_abs_difference=maximum,raw_files=30)


def mean(v):return math.fsum(v)/len(v)


def check_fit(dev):
    fit=read(C/'dev/fit.json');eligible=[g for g in dev if g['valid_n']>=4];configs=Counter(g['config'] for g in eligible)
    ok(dict(configs)=={int(k):n for k,n in fit['eligible_shots_by_config'].items()},'DEV eligible config')
    xs=[];ys=[];ws=[]
    for g in eligible:
        for r in g['rows']:
            if r['eligible']:
                xs.append(math.log(r['f_hz']));ys.append(math.log(r['k_rad_m']));ws.append(1/(len(configs)*configs[g['config']]*g['valid_n']))
    ok(len(xs)==fit['weighted_rows'],'fit rows');near(sum(ws),1,'weight normalization')
    x,y,w=np.array(xs),np.array(ys),np.array(ws)
    coeff={}
    for key,m in fit['models'].items():
        if key in ['free_power','quadratic']:
            # use centered polynomial to improve independent normal-equation conditioning.
            order=1 if key=='free_power' else 2
            mid=np.sum(w*x);xx=x-mid;design=np.vstack([xx**i for i in range(order+1)]).T
            beta=np.linalg.solve(design.T@(w[:,None]*design),design.T@(w*y));beta=np.pad(beta,[0,3-len(beta)])
            z=[beta[0]-mid*beta[1]+beta[2]*mid**2,beta[1]-2*mid*beta[2],beta[2]]
        else:
            slope=2/int(key[1:]);z=[float(np.sum(w*(y-slope*x))/np.sum(w)),slope,0.]
        near(z,m['coef'],'fit independently',2e-9);coeff[key]=list(map(float,z))
    near(2/coeff['free_power'][1],fit['models']['free_power']['p'],'physical dispersion exponent')
    return coeff


def check_scores(split,records,co):
    summaries=read(C/split/'summary.json');pp=read(C/split/'predictions.json');modelscore={}
    qualifies=Counter(g['config'] for g in records if g['valid_n']>=4)
    ok(len(records)==15 and sum(qualifies.values())==summaries['eligible_shots'],'shot counts split')
    ok(sum(g['valid_n'] for g in records)==summaries['eligible_freq_points'] and 180==summaries['measured_freq_points'],'frequency counts split')
    rc=Counter(why for g in records for r in g['rows'] for why in r['reasons']);ok(dict(rc)==summaries['reasons'],'reason count')
    used_points=0
    for key,theta in co.items():
        grouped={i:[] for i in sorted({g['config'] for g in records})};shotby={g['id']:g for g in pp[key]['shots']}
        for g in records:
            pred=shotby[g['id']];errs=[];bands={k:[] for k in ('low','mid','high')}
            for r,p in zip(g['rows'],pred['points']):
                x=math.log(r['f_hz']);calc=math.fsum([theta[0],theta[1]*x,theta[2]*x*x]);ev=abs(math.log(r['k_rad_m'])-calc)
                near([math.exp(calc),ev],[p['pred_k_rad_m'],p['log_error']],'point prediction',2e-9);used=(g['valid_n']>=4 and r['eligible']);ok(used==p['used'],'point use')
                if used:
                    errs.append(ev);band='low' if r['f_hz']<=14 else ('mid' if r['f_hz']<=22 else 'high');bands[band].append(ev)
            if key=='p4':used_points+=len(errs)
            if errs:
                near(mean(errs),pred['mae'],'MAE shot');near(np.median(errs),pred['median'],'median shot');grouped[g['config']].append(mean(errs))
            else:ok(pred['mae'] is None and pred['median'] is None,'empty MAE')
            for b,e in bands.items():
                if e:near(mean(e),pred['bands'][b],'band MAE')
                else:ok(pred['bands'][b] is None,'band not estimable')
        gs={};
        for k,errs in grouped.items():
            ref=pp[key]['groups'][str(k)];ok(len(errs)==ref['shot_n'] and ref['admissible']==(len(errs)>=3),'group eligibility');mae=mean(errs) if len(errs)>=3 else None
            if mae is None:ok(ref['mae'] is None,'missing group')
            else:near(mae,ref['mae'],'group MAE')
            gs[str(k)]=mae
        balanced=mean([v for v in gs.values()]) if all(v is not None for v in gs.values()) else None
        if balanced is None:ok(pp[key]['balanced_mae'] is None and summaries['mae'][key] is None,'no pooled score')
        else:near(balanced,pp[key]['balanced_mae'],'balanced MAE');near(balanced,summaries['mae'][key],'summary MAE')
        modelscore[key]=gs
    gains={};base=modelscore['p4']
    for m,gs in modelscore.items():
        vals={k:(base[k]-gs[k])/base[k] if base[k] is not None and gs[k] is not None else None for k in base};gains[m]=vals
        for k,v in vals.items():
            if v is None:ok(summaries['gain_vs_p4_by_group'][m][k] is None,'missing gain')
            else:near(v,summaries['gain_vs_p4_by_group'][m][k],'gain',2e-9)
    crit=sorted(m for m,vals in gains.items() if m!='p4' and all(v is not None and v>=.10 for v in vals.values()))
    ok(crit==sorted(summaries['criteria_descriptive_only']),'gate count')
    return dict(config_admissible=sum(v>=3 for v in qualifies.values()),eligible_shots=sum(qualifies.values()),qualifying_freq_points=summaries['eligible_freq_points'],actually_used_freq_points=used_points,config_shots={str(g):qualifies[g] for g in sorted(set(v['config'] for v in records))},criteria_passed=crit,model_group_mae=modelscore,gains=gains)


def det3(m):
    a,b,c=m;return a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])


def E_audit():
    old=read(E/'results.json');c,r,a=Q(3,5),Q(7,2),Q(2,3);DS=[Q(v) for v in [2,2,3,3,5,5]];US=[Q(1,10),Q(1,5)]*3;Y=[c*d-c*r+a*u for d,u in zip(DS,US)];mat=[[1,d,u] for d,u in zip(DS,US)]
    # Cramer's rule, no import of RREF routine.
    ids=[0,1,2];A=[mat[i] for i in ids];z=[Y[i] for i in ids];den=det3(A);ok(den!=0,'E1 design full rank')
    co=[det3([[z[i] if j==k else A[i][j] for j in range(3)] for i in range(3)])/den for k in range(3)]
    ok(co==[-c*r,c,a] and -co[0]/co[1]==Q(old['recovered_r']),'E1 Cramer')
    for name,m in [('one_dimension_rank',[[1,Q(3),u] for u in US]),('perfect_confounding_rank',[[1,d,d/10] for d in DS])]:
        ok(all(det3([m[i] for i in ids])==0 for ids in combinations(range(6),3)),name+' det all zero');ok(any(m[j][1]!=m[0][1] or m[j][2]!=m[0][2] for j in range(1,6)) and old[name]==2,name+' rank two')
    for v in [Q(2),Q(3),Q(4),Q(5),Q(8)]:ok(all(c*d-c*v+a*u+c*(v-r)==y for d,u,y in zip(DS,US,Y)),'E4 intercept alias')
    for shift in [Q(-3,2),Q(1,8),Q(5)]:
        ok(all(c*((d+shift)-(r+shift))+a*u==y for d,u,y in zip(DS,US,Y)),'E5 shift')
        for o in [Q(1,7),Q(-2,5)]:ok(all(d+o==d+shift+(o-shift) for d in DS),'E5 offsets')
    h,q=Q(2,7),Q(5,4);app=r+h*q/c
    ok(app==Q(old['omitted_coupling_apparent_r']) and all(c*d-c*app+a*u==y-h*q for d,u,y in zip(DS,US,Y)),'E6 alias')
    ok(all(c/2*d-c/2*r+a/200*(100*u)==y/2 for d,u,y in zip(DS,US,Y)),'E7 scales')
    val=math.log1p(float(a)*.2*math.log(16));near(val,old['marginal_t_obs'],'E8');ok(val>0,'E8 marginal nonzero');
    for d in (2,4,5):near((d-4)*(math.log(128)-math.log(64)),(d-4)*math.log(2),'E8 double');ok(np.sign((d-4)*math.log(32))==np.sign((d-4)*math.log(128)),'E8 sign')
    for witness in old['near_confounding']:
        ep=Q(witness['max_perturbation_y']);u=[d/10+(ep if i==5 else 0) for i,d in enumerate(DS)];A2=[[1,DS[i],u[i]] for i in [0,2,5]];ok(det3(A2)!=0,'E9 rank')
        y=[c*d-c*r+a*v+(ep if i==5 else 0) for i,(d,v) in enumerate(zip(DS,u))]
        # exact changed coefficient gives identical perturbation.
        b0=-c*r;bd=c-Q(1,10);bu=a+1
        ok(all(b0+bd*d+bu*v==yy for d,v,yy in zip(DS,u,y)),'E9 exact fit');ok(-b0/bd==Q(witness['inferred_r']) and -b0/bd-r==Q(witness['error_r']),'E9 r error')
    # Post-A constant null alias: choose exact rationals, no inference from test data.
    u0=Q(1,5);d=r-a*u0/c;ok(c*(r-d)*u0-a*u0*u0==0 and d!=r,'constant fixed point alias')
    return dict(witnesses=9,reference=str(r),omitted_apparent=str(app),marginal=val,near_confounding_reference=old['near_confounding'][-1]['inferred_r'],post_A_constant_alias_D=str(d),all_passed=True)


def main():
    pa=argparse.ArgumentParser();pa.add_argument('--fetch-public',action='store_true');args=pa.parse_args()
    for m in ['FROZEN_PREDEV.sha256','FIT_FROZEN.sha256','AUDIT_R1.sha256']:checksum_file(C,m)
    for m in ['PRE_RUN.sha256','MANIFEST.sha256']:checksum_file(E,m)
    source=read(C/'SOURCES.json');rs,diag=audit_measurements(source,args.fetch_public);fit=check_fit(rs['DEV']);scores={split.lower():check_scores(split.lower(),records,fit) for split,records in rs.items()};ee=E_audit()
    print(json.dumps(dict(all_passed=True,assertions=N,source=diag,estimated_p=2/fit['free_power'][1],results_C=scores,results_E=ee),sort_keys=True,indent=2,allow_nan=False))

if __name__=='__main__':main()
