#!/usr/bin/env python3
"""S122-A rare but resolved support vs IQR=0, grouped synthetic measurement pilot."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
import argparse,itertools,math,hashlib,json,sys,warnings,importlib.util
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
SEED=1220107;CORE_SHA='b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732';N=96
EXACT=[('Hurst','DFA_Dim',-1.,2.),('SpectralDimensionBruteInfo','SpectralBeta',-.5,2.5),('SpectralDimension','SpectralDimensionBruteInfo',1.,0.)]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def js(p,v):Path(p).write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def imp(name,p):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def num(x):return isinstance(x,(int,float))
def ar(e):
    a=np.zeros(len(e))
    for i,v in enumerate(e):a[i]=.35*(a[i-1] if i else 0)+math.sqrt(1-.35**2)*v
    return a
def slope(x,y):
    z=x-x.mean();w=y-y.mean();den=z@z
    return float(z@w/den) if len(z)>2 and den>0 else None
def qdecode(raw,gain,offset,d):
    if raw is None:return None,'support_missing'
    if not math.isfinite(raw) or not math.isfinite(gain) or gain<=0:return None,'invalid'
    # Check physical declared range before rounding; uncertainty of raw floating representation.
    if np.spacing(abs(raw))/gain>d/4:return None,'raw_resolution_lost'
    if d>=1:return None,'resolution_inadequate'
    val=(raw-offset)/gain
    # Discrete 0/1 level is declared beforehand. Use measured resolution, not an epsilon.
    allowed=[q for q in (0.,1.) if abs(val-q)<=d/2]
    if len(allowed)!=1:return None,'outside_declared_support'
    return float(allowed[0]),'resolved_rare_level'
def gather(core,m):
    rng=np.random.default_rng(SEED);rows=[];raw=[];checks=Counter();ident=defaultdict(Counter);err=defaultdict(float)
    for g in range(48):
        split='DEV' if g<24 else 'HELD';ctx='nominal' if g<24 else ('nominal','missing','quantized','bias')[(g-24)%4]
        targets=np.zeros(8,int);targets[rng.choice(8,1 if split=='DEV' else 2,replace=False)]=1
        for j,y in enumerate(targets):
            obs=int(1-y) if ctx=='bias' else int(y)
            gain=float(rng.choice((1.,1024.,1/1024)));offset=float(rng.choice((0.,1024.,-1024.)))
            d=2. if ctx=='quantized' else .01
            qraw=None if ctx=='missing' else float(offset+gain*(0 if ctx=='quantized' else obs))
            q,status=qdecode(qraw,gain,offset,d)
            tiny=float(y)*.001;const=2.
            # Old guard receives diagnostic observed canonic numeric values regardless of support (separate old path).
            q_old=None if qraw is None else float((qraw-offset)/gain)
            if ctx in ('nominal','bias'):
                assert q==obs and status=='resolved_rare_level';checks['declared_calibration_exact']+=1
                # Alternate unit intervention on same measured value, no model refit.
                raw2=-2048+2048*obs
                q2,s2=qdecode(raw2,2048.,-2048.,d);assert q2==q and s2==status;checks['affine_unit_intervention']+=1
            elif ctx=='missing':assert q is None and status=='support_missing';checks['missing_refusal']+=1
            else:assert q is None and status=='resolution_inadequate';checks['quantization_refusal']+=1
            assert qdecode(float(2**60+int(y)),1.,float(2**60),.01)[1]=='raw_resolution_lost'
            checks['large_offset_refusal']+=1
            ex,ey=rng.standard_normal((2,N));t=np.arange(N);x=ar(ex)+1.5*obs*np.exp(-.5*((t-60)/4)**2);yy=ar(ey)
            raw.append(np.column_stack((x,yy)))
            base={};feat={};rawvals={}
            for f,a in [('X',x),('Y',yy)]:
                base[f+'_mean']=float(a.mean());base[f+'_sd']=float(a.std());base[f+'_max']=float(np.max(abs(a)));base[f+'_lag1']=slope(a[:-1],a[1:]);base[f+'_pulse_window']=float(np.mean(a[56:65]));base[f+'_rough']=float(np.mean(abs(np.diff(a))))
                with warnings.catch_warnings():
                    warnings.simplefilter('ignore');b=core.s57_qualified_battery(a,backend='f3',order='ordered_time',dt=1.,clock_provenance='synthetic declared dt=1')
                assert set(b['fields'])==set(m.NAMES) and b['physical_qualification']=='NOT_ESTABLISHED'
                vals={k:v['value'] if v['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY') else None for k,v in b['fields'].items()}
                rawvals[f]=vals;feat.update({f+'_'+n:v for n,v in vals.items()})
                for aa,bb,k,c in EXACT:
                    tag=aa+'__'+bb
                    if not(num(vals[aa]) and num(vals[bb])):ident[tag]['not_jointly_available']+=1;continue
                    er=abs(vals[aa]-(k*vals[bb]+c));err[tag]=max(err[tag],er);ident[tag]['pass' if er<=1e-10 else 'fail']+=1
            for n in m.NAMES:
                a,b=rawvals['X'][n],rawvals['Y'][n]
                if num(a) and num(b):feat['signed_'+n]=float(b-a)
                elif isinstance(a,str) and isinstance(b,str):feat['signed_'+n]=a+'->'+b
                else:feat['signed_'+n]=None
            rows.append({'group':g,'split':split,'context':ctx,'target':int(y),'base':base,'features':feat,'q':q,'q_status':status,
                         'qraw':qraw,'q_old':q_old,'gain':gain,'offset':offset,'resolution':d,'tiny':tiny,'constant':const,
                         'tiny_status':'below_resolution_by_declared_support','constant_status':'exact_constant'})
    return rows,raw,checks,ident,err
def qualification(rows,ix):
    support={v:len({rows[i]['group'] for i in ix if rows[i]['q_status']=='resolved_rare_level' and rows[i]['q']==v}) for v in (0.,1.)}
    return all(n>=8 for n in support.values()),support
def qarray(rows,ix,kind,admit=True):
    x=[]
    for i in ix:
        r=rows[i];v=r['q'] if admit else None
        if kind=='raw_uncalibrated':v=r['qraw'] if r['q'] is not None else None
        missing=float(v is None)
        # Imputation uses the DEV mode 0 for canonical, not a measurement; raw uncalibrated also imputes 0 only in its designated witness.
        # Distinct mask always retained, even if all-zero during nominal DEV.
        if kind=='category':x.append([float(v==0.),float(v==1.),missing])
        else:x.append([0. if v is None else float(v),missing])
    return np.asarray(x,float)
def matrices(rows,m,ta,tb,mode,ns=None,kind=''):
    # All F3 fields use frozen robust model guard; no C9 admission inferred merely from IQR=0.
    b=list(rows[0]['base']);names=lambda nn:[f+'_'+n for f in ('X','Y') for n in nn]
    if mode=='BASE':cols=b
    elif mode in ('BASE29','OLD_Q29','C9_Q29'):cols=b+names(m.NAMES)
    elif mode=='SIGNED':cols=b+names(m.NAMES)+['signed_'+n for n in m.NAMES]
    elif ns is not None:cols=b+names(ns)
    else:cols=b
    if mode.startswith('OLD_Q'):
        tmp=[{**r,'base':dict(r['base'],q_old=r['q_old'],tiny=r['tiny'],constant=r['constant'])} for r in rows]
        cols+=['q_old','tiny','constant'];x,z,diag=m.features(tmp,ta,tb,cols);return x,z,diag
    if mode in ('TREE_RAW','RAW_UNCALIBRATED'):
        xx=np.array([[rows[i]['base'][k] for k in b] for i in ta]);zz=np.array([[rows[i]['base'][k] for k in b] for i in tb])
        kind='raw_uncalibrated' if mode=='RAW_UNCALIBRATED' else 'numeric'
        admit,support=qualification(rows,ta)
        return np.column_stack((xx,qarray(rows,ta,kind,admit))),np.column_stack((zz,qarray(rows,tb,kind,admit))),{'q_admitted':admit,'support_groups':support,'unscaled_tree':True}
    x,z,diag=m.features(rows,ta,tb,cols)
    if mode in ('C9_Q','C9_CATEGORY','C9_Q29','SIGNED') or ns is not None:
        admit,support=qualification(rows,ta);kind='category' if mode=='C9_CATEGORY' else 'numeric'
        x=np.column_stack((x,qarray(rows,ta,kind,admit)));z=np.column_stack((z,qarray(rows,tb,kind,admit)))
        diag=diag|{'q_admitted':admit,'support_groups':support}
    return x,z,diag
def models(typ):
    return LogisticRegression(C=.1,max_iter=1000,random_state=122) if typ=='LR' else ExtraTreesClassifier(n_estimators=96,min_samples_leaf=4,max_features=1.,random_state=122,n_jobs=1)
def boot(y,p,q,g,alpha=.05/6):
    err=(y-p)**2-(y-q)**2
    per=np.array([err[g==i].mean() for i in np.unique(g)])
    rng=np.random.default_rng(SEED+17);reps=per[rng.integers(len(per),size=(2000,len(per)))].mean(axis=1)
    lo,hi=np.quantile(reps,[alpha/2,1-alpha/2]);return {'gain':float(per.mean()),'ci_simultaneous': [float(lo),float(hi)],'pass':bool(lo>0),'groups':len(per)}
def scores(rows,m):
    tr=[i for i,r in enumerate(rows) if r['group']<16];cal=[i for i,r in enumerate(rows) if 16<=r['group']<24]
    dev=[i for i,r in enumerate(rows) if r['group']<24];held=[i for i,r in enumerate(rows) if r['group']>=24]
    y=np.array([r['target'] for r in rows]);g=np.array([rows[i]['group'] for i in held]);ctx=np.array([rows[i]['context'] for i in held])
    baseline=('BASE','OLD_Q','C9_Q','C9_CATEGORY','BASE29','OLD_Q29','C9_Q29','SIGNED','TREE_RAW','RAW_UNCALIBRATED')
    variants={k:None for k in baseline}
    for n in range(1,5):
        for s in itertools.combinations(m.FAMILIES,n):variants['FAM_'+'+'.join(s)]=[n for f in s for n in m.FAMILIES[f]]
    for n in m.NAMES:variants['IND_'+n]=[n]
    ca={k:matrices(rows,m,tr,cal,k,ns) for k,ns in variants.items()};he={k:matrices(rows,m,dev,held,k,ns) for k,ns in variants.items()}
    res={};pred={};pp={};choices={}
    for typ in ('LR','ET'):
        losses={}
        for k,(x,z,_) in ca.items():
            if k in ('TREE_RAW','RAW_UNCALIBRATED') and typ=='LR':continue
            f=models(typ);f.fit(x,y[tr]);p=f.predict_proba(z)[:,1];losses[k]=float(np.mean((y[cal]-p)**2))
        sel=min((k for k in losses if k.startswith(('FAM_','IND_'))),key=lambda k:(losses[k],k));choices[typ]={'all_CAL':losses,'selected':sel}
        # Evaluate all individual/family candidates for descriptive HELD, no HELD selection.
        for k in losses:
            x,z,di=he[k];f=models(typ);f.fit(x,y[dev]);p=f.predict_proba(z)[:,1];pred[(k,typ)]=p;pp[k+'|'+typ]=p.tolist()
            res[k+'|'+typ]={'brier':float(np.mean((y[held]-p)**2)),'accuracy':float(np.mean((p>=.5)==y[held])),
              'by_context':{c:{'brier':float(np.mean((y[held][ctx==c]-p[ctx==c])**2)),'accuracy':float(np.mean((p[ctx==c]>=.5)==y[held][ctx==c]))} for c in sorted(set(ctx))},'design':di}
    gate={}
    for a,b,c in [('OLD_Q','C9_Q','nominal'),('OLD_Q','C9_CATEGORY','nominal'),('C9_Q','C9_Q29','all')]:
        mask=np.ones(len(ctx),bool) if c=='all' else ctx==c
        zz={t:boot(y[held][mask],pred[a,t][mask],pred[b,t][mask],g[mask]) for t in ('LR','ET')}
        gate[a+'->'+b+'|'+c]=zz|{'joint':all(v['pass'] for v in zz.values())}
    rule={}
    for c in sorted(set(ctx)):
        rr=[rows[i] for i in held if rows[i]['context']==c];valid=[r for r in rr if r['q'] is not None]
        rule[c]={'n':len(rr),'covered':len(valid),'correct':sum(int(r['q'])==r['target'] for r in valid),'false_positive':sum(r['q']==1 and r['target']==0 for r in valid)}
    return res,choices,gate,rule,pp
def main():
    p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--s116-code',required=True);p.add_argument('--output',required=True);p.add_argument('--private-output');p.add_argument('--raw-output');a=p.parse_args()
    assert sha(a.core)==CORE_SHA;core=imp('s122core',a.core);m=imp('s116helper',a.s116_code)
    rows,raw,checks,ident,err=gather(core,m);res,choices,gate,rule,pp=scores(rows,m)
    dev=[i for i,r in enumerate(rows) if r['group']<24];held=[r for r in rows if r['group']>=24]
    old={k:float(np.quantile([rows[i][k] for i in dev],.75)-np.quantile([rows[i][k] for i in dev],.25)) for k in ('q_old','tiny','constant')}
    agg={'seed':SEED,'core_sha256':CORE_SHA,'protocol_sha256':sha(Path(__file__).with_name('PROTOCOL.md')),'s116_code_sha256':sha(a.s116_code),
         'worlds':len(rows),'dev_groups':24,'held_groups':24,'batteries':len(rows)*2,'requested_fields':len(rows)*2*29,
         'counts':dict(checks),'identity_checks':{k:dict(v) for k,v in ident.items()},'identity_max_error':dict(err),
         'DEV_iqr':old,'DEV_qualified_rare_support_groups':qualification(rows,dev)[1],
         'held_status_counts':{c:dict(Counter(r['q_status'] for r in held if r['context']==c)) for c in sorted({r['context'] for r in held})},
         'model_results':res,'choices_CAL_only':choices,'primary_gates':gate,'rule':rule,'scope':'synthetic, known declared instrument levels, no general physical validation'}
    js(a.output,agg)
    if a.private_output:js(a.private_output,{'rows':rows,'predictions':pp})
    if a.raw_output:np.savez_compressed(a.raw_output,raw=np.asarray(raw),columns=np.array(['X','Y']))
if __name__=='__main__':main()
