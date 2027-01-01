"""S105-B. Reproducible synthetic paired acquisition experiment, not causal validation."""
import argparse
import gzip
import hashlib
import itertools as it
import json
import math
import os
from pathlib import Path
import pickle
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor

for env in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[env]='1'
import numpy as np
from scipy.stats import beta
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits

HERE=Path(__file__).resolve().parent
CORE=Path(os.environ.get('TLOG_V346',HERE/'../../s104/root/deliver/TLog_V3_4_6_Universel_Candidate.py')).resolve()
sys.path.insert(0,str(CORE.parent))
import TLog_V3_4_6_Universel_Candidate as core
P=json.loads((HERE/'protocol.json').read_text())
assert hashlib.sha256(CORE.read_bytes()).hexdigest()==P['core_sha256']
assert Path(core.__file__).resolve()==CORE
FIELDS=tuple(core.V25_BATTERY_NAMES)
NUM=tuple(f for f in FIELDS if f!='SpectralRegime')
REG=core.h8_registry()['fields']
FAM=tuple('C'+str(i) for i in (2,3,5,6))
W=(48,96,144)
TRANS=((48,96),(96,144))
ACQ=('COMP','RED','RANDOM')
SPLIT={'DEV':1,'CAL':2,'HELD':3,'NOVEL':4}
ROLES=('target','secondary')
VARIANTS=('TRANS_SIMPLE','TEMP_SIMPLE','TEMP_PLUS29','TEMP_SIGNED')+tuple('TEMP_'+f for f in FAM)
assert len(FIELDS)==29 and set(REG)==set(FIELDS)

def dump(path, obj):
    raw=(json.dumps(obj,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n').encode()
    if str(path).endswith('.gz'): raw=gzip.compress(raw,mtime=0)
    Path(path).write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()

def load(path):
    b=Path(path).read_bytes()
    return json.loads(gzip.decompress(b) if str(path).endswith('.gz') else b)

def seed(s,i):
    return P['master_seed']+SPLIT[s]*100000+i

def make_world(s,i):
    """Two signs of the same prespecified mechanism; hidden sensor inversion exactly aliases."""
    rng=np.random.default_rng(seed(s,i))
    mechanism='NOVEL' if s=='NOVEL' else ('PHASE' if i%2==0 else 'COUPLE')
    amp=float(rng.uniform(.75,1.5)); coupling=float(rng.uniform(.65,1.2))
    if mechanism=='PHASE':
        # Three independent complete symmetric phase cycles. Build the reflected half
        # explicitly, not through approximate sin/cos symmetry in floating point.
        a=(np.arange(24)+.5)*np.pi/24
        xx=[]; yy=[]; nn=[]
        # Independent null companion has its own offset and noise, is not synchronized
        # to the target reflection pairing. Null excludes fixed oriented coupling
        # but may show accidental correlation. Declare this rather than assume all iid.
        for _ in range(3):
            xh=amp*(np.cos(a)+rng.normal(0,.08,24))
            yh=coupling*(np.sin(a)+rng.normal(0,.08,24))
            xx.extend(np.r_[xh,xh[::-1]]); yy.extend(np.r_[yh,-yh[::-1]])
            # Null is independently sampled OU-like fluctuation, not phase-locked.
            nu=rng.normal(size=48); n=np.empty(48);n[0]=nu[0]
            for j in range(1,48): n[j]=.6*n[j-1]+.8*nu[j]
            nn.extend(n)
        x,y,u=map(np.asarray,(xx,yy,nn))
    else:
        r=float(rng.uniform(.15,.75)); ep=rng.normal(size=144); x=np.empty(144)
        x[0]=ep[0]
        for j in range(1,144): x[j]=r*x[j-1]+math.sqrt(1-r*r)*ep[j]
        y=coupling*(x if mechanism=='COUPLE' else x*x-1)+rng.normal(0,.3,144)
        # Null preserves same AR nuisance but has an independent driver.
        en=rng.normal(size=144); u=np.empty(144);u[0]=en[0]
        for j in range(1,144): u[j]=r*u[j-1]+math.sqrt(1-r*r)*en[j]
        if mechanism=='NOVEL': u=u*u-1
        u=coupling*u+rng.normal(0,.3,144)
    # Match secondary costs. RED is another noisy observation of the target;
    # neither its contents nor x convey the physical sign label.
    red=x+rng.normal(0,.25,144)
    random_choice='COMP' if rng.integers(2) else 'RED'
    sig={'target':x,'COMP_POS':y,'COMP_NEG':-y,'RED':red,'NULL':u}
    assert all(len(v)==144 and np.all(np.isfinite(v)) for v in sig.values())
    return mechanism,sig,random_choice

def sorted_pairs(x,y):
    order=np.lexsort((y,x))
    return x[order],y[order]

def rho(x,y):
    if np.std(x)==0 or np.std(y)==0:return None
    return float(np.corrcoef(x,y)[0,1])

def simple(x,y,temporal):
    if not temporal: x,y=sorted_pairs(x,y)
    out={}
    for name,z in zip(ROLES,(x,y)):
        out.update({f'{name}.mean':float(np.mean(z)),
              f'{name}.log_std':math.log(float(np.std(z))),
              f'{name}.C1_range':float(np.ptp(z)),
              f'{name}.C1_iqr':float(np.quantile(z,.75)-np.quantile(z,.25)),
              f'{name}.q10':float(np.quantile(z,.1)),
              f'{name}.q90':float(np.quantile(z,.9))})
        if temporal:
            out.update({f'{name}.C4_lag1':rho(z[:-1],z[1:]),
                f'{name}.lag2':rho(z[:-2],z[2:]),
                f'{name}.mean_abs_diff':float(np.mean(np.abs(np.diff(z))))})
    out.update({'joint.corr':rho(x,y),'joint.corr_x2_y':rho(x*x,y),'joint.corr_x_y2':rho(x,y*y)})
    if temporal:
        # Signed orientation; no labels needed. Standardization uses same window,
        # not unseen suffix. Actual chronology comes from generator, never sort.
        xx=(x-x.mean())/x.std(); yy=(y-y.mean())/y.std()
        out.update({'joint.area':float(np.mean(xx[:-1]*yy[1:]-yy[:-1]*xx[1:])),
                    'joint.lag_xy':rho(x[:-1],y[1:]),'joint.lag_yx':rho(y[:-1],x[1:])})
    return out

def measure(v):
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        obs=core.s57_qualified_battery(v,backend='f3',order='ordered_time',dt=1,clock_provenance='S105-B exact unit synthetic clock')
    fields={k:{'value':q['value'],'status':q['status'],'unit':q['unit'],'h8':REG[k]['h8_class']} for k,q in obs['fields'].items()}
    assert set(fields)==set(FIELDS)
    for q in fields.values():
        assert q['value'] is None or isinstance(q['value'],str) or math.isfinite(q['value'])
    return {'status':obs['status'],'fields':fields}

def compute(task):
    s,i=task
    mechanism,sig,choice=make_world(s,i)
    r={'split':s,'world':i,'seed':seed(s,i),'mechanism':mechanism,'random_choice':choice,'signals':{k:v.tolist() for k,v in sig.items()},'battery':{},'raw':{}}
    for name,z in sig.items():
        r['battery'][name]={str(w):measure(z[:w]) for w in W}
    aliases={}
    for arm in ('COMP_POS','COMP_NEG','RED','NULL'):
        r['raw'][arm]={}
        for w in W:
            x=sig['target'][:w]; y=sig[arm][:w]
            r['raw'][arm][str(w)]={'temporal':simple(x,y,True),'transversal':simple(x,y,False)}
    if mechanism=='PHASE':
        for w in W:
            xp,yp=sorted_pairs(sig['target'][:w],sig['COMP_POS'][:w])
            xn,yn=sorted_pairs(sig['target'][:w],sig['COMP_NEG'][:w])
            assert np.array_equal(xp,xn) and np.array_equal(yp,yn)
            assert r['raw']['COMP_POS'][str(w)]['transversal']==r['raw']['COMP_NEG'][str(w)]['transversal']
    # Prove invariant feature arithmetic for reversed rows across every world,
    # independent of phase-specific sign alias.
    for arm in ('COMP_POS','COMP_NEG','RED','NULL'):
        for w in W:
            assert simple(sig['target'][:w][::-1],sig[arm][:w][::-1],False)==r['raw'][arm][str(w)]['transversal']
    return r

def worlds(split,workers):
    p=HERE/'worlds'/split; p.mkdir(parents=True,exist_ok=True)
    tasks=[(split,i) for i in range(P['split'][split]) if not (p/f'{i:03}.json.gz').exists()]
    if tasks:
        with ProcessPoolExecutor(max_workers=workers) as ex:
            for j,obj in enumerate(ex.map(compute,tasks),1):
                dump(p/f'{obj["world"]:03}.json.gz',obj)
                if j%8==0 or j==len(tasks):print(split,j,'/',len(tasks),flush=True)
    return [load(p/f'{i:03}.json.gz') for i in range(P['split'][split])]

def arm_of(world,acq,label):
    choice=world['random_choice'] if acq=='RANDOM' else acq
    return 'COMP_POS' if choice=='COMP' and label==1 else 'COMP_NEG' if choice=='COMP' else 'RED'

def field(g,a,r,w,k):
    name='target' if r=='target' else a
    return g['battery'][name][str(w)]['fields'][k]

def numeric(rec):
    value=rec['value']
    return value if rec['status'].startswith('AVAILABLE') and isinstance(value,(float,int)) and math.isfinite(value) else None

def delta(g,a,r,w1,w2,k):
    x=numeric(field(g,a,r,w1,k)); y=numeric(field(g,a,r,w2,k))
    return None if x is None or y is None or not math.isfinite(y-x) else y-x

def fdict(g,a,v):
    result={}
    rep='transversal' if v=='TRANS_SIMPLE' else 'temporal'
    for w in W:
        for k,z in g['raw'][a][str(w)][rep].items():
            key=f'{w}|raw|{k}'
            if z is not None:result['num|'+key]=z
            else:result['flag|missing|'+key]=1
    if v in ('TRANS_SIMPLE','TEMP_SIMPLE'):return result
    fields=FIELDS if v in ('TEMP_PLUS29','TEMP_SIGNED') else tuple(k for k in FIELDS if REG[k]['h8_class']==v[-2:])
    for r,w,k in it.product(ROLES,W,fields):
        q=field(g,a,r,w,k); key=f'{r}|{w}|{k}'
        result[f'flag|status|{key}|{q["status"]}']=1
        if numeric(q) is not None:result['num|field|'+key]=q['value']
        elif q['status']=='AVAILABLE_CATEGORY':result[f'flag|category|{key}|{q["value"]}']=1
    if v!='TEMP_SIGNED':return result
    for w1,w2 in TRANS:
        deltas={}
        for r,k in it.product(ROLES,FIELDS):
            x,y=field(g,a,r,w1,k),field(g,a,r,w2,k)
            key=f'{r}|{w1}:{w2}|{k}'
            if x['status']!=y['status']:result[f'flag|status_change|{key}|{x["status"]}->{y["status"]}']=1
            if k=='SpectralRegime':
                if x['status']==y['status']=='AVAILABLE_CATEGORY':result[f'flag|category_change|{key}|{x["value"]}->{y["value"]}']=1
                continue
            d=delta(g,a,r,w1,w2,k)
            if d is not None:
                result['num|delta|'+key]=d
                result[f'flag|sign|{key}|{int(np.sign(d))}']=1
                deltas[r,k]=d
        for (r,k),(s,l) in it.combinations(deltas,2):
            if REG[k]['h8_class']==REG[l]['h8_class']:continue
            if deltas[r,k]*deltas[s,l]<0:result[f'flag|opposite|{w1}:{w2}|{r}|{k}|{s}|{l}|{int(np.sign(deltas[r,k]))}']=1
    return result

def feature_rows(groups,acq,v):
    return [fdict(g,arm_of(g,acq,y),v) for g in groups for y in (0,1)]

def fit_transform(rows):
    names=sorted(set().union(*(row.keys() for row in rows))); flags=np.array([k.startswith('flag|') for k in names])
    m=matrix(rows,names,flags)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        med=np.nanmedian(m,axis=0); q=np.nanpercentile(m,[25,75],axis=0)
        disp=q[1]-q[0]; mag=np.maximum(1.,np.nanmax(np.abs(m),axis=0))
    usable=flags|((np.isfinite(m).sum(axis=0)>=.8*len(rows))&(disp>np.maximum(32*np.spacing(mag),1e-12*mag)))
    med[flags]=0;disp[flags]=1
    return {'names':[n for n,u in zip(names,usable) if u],'median':med[usable].tolist(),'dispersion':disp[usable].tolist(),'candidate_count':len(names),'numeric_count':int(np.sum(usable&~flags)),'flag_count':int(np.sum(usable&flags))}

def matrix(rows,names,flags):
    m=np.full((len(rows),len(names)),np.nan);m[:,flags]=0
    idx={n:j for j,n in enumerate(names)}
    for i,row in enumerate(rows):
        for k,v in row.items():
            if k in idx:m[i,idx[k]]=v
    return m

def transform(rows,t):
    names=t['names'];flags=np.array([k.startswith('flag|') for k in names])
    m=matrix(rows,names,flags); med=np.array(t['median']);disp=np.array(t['dispersion'])
    return np.clip((np.where(np.isfinite(m),m,med)-med)/disp,-12,12)

def models_fit(dev):
    fit={}
    for acq,v in it.product(ACQ,VARIANTS):
        # Family ablation and 29/signed comparisons restricted to complement;
        # fixed/random budget comparisons include SIMPLE in both views.
        if acq!='COMP' and v not in ('TRANS_SIMPLE','TEMP_SIMPLE'):continue
        rows=feature_rows(dev,acq,v); f=fit_transform(rows); x=transform(rows,f); y=np.tile([0,1],len(dev))
        for name,clf in [('LR',LogisticRegression(C=.1,max_iter=2500,random_state=105030702)),('ET',ExtraTreesClassifier(n_estimators=128,max_features='sqrt',min_samples_leaf=3,random_state=105030702,n_jobs=1))]:
            with threadpool_limits(limits=1):clf.fit(x,y)
            fit[acq,v,name]=(f,clf)
    return fit

def slot_values(g,a):
    out={}
    for w in W:
        for k,v in g['raw'][a][str(w)]['temporal'].items():
            if k.startswith('joint.') and v is not None:out[f'raw|{w}|{k}']=v
        for k in NUM:
            x,y=(numeric(field(g,a,r,w,k)) for r in ROLES)
            if x is not None and y is not None and math.isfinite(y-x):out[f'paired_same_field|{w}|{k}']=y-x
    for w1,w2 in TRANS:
        for r,k in it.product(ROLES,NUM):
            z=delta(g,a,r,w1,w2,k)
            if z is not None:out[f'delta|{r}|{w1}:{w2}|{k}']=z
    return out

# All 18 raw joint, 84 paired same-field, 112 within-role scale changes.
SLOTS=tuple(f'raw|{w}|joint.{k}' for w,k in it.product(W,('corr','corr_x2_y','corr_x_y2','area','lag_xy','lag_yx')))+tuple(f'paired_same_field|{w}|{k}' for w,k in it.product(W,NUM))+tuple(f'delta|{r}|{w1}:{w2}|{k}' for r,(w1,w2),k in it.product(ROLES,TRANS,NUM))

def null_fit(dev):
    fs={}
    for fam in ('PHASE','COUPLE'):
        rows=[slot_values(g,'NULL') for g in dev if g['mechanism']==fam]
        r={}
        for k in SLOTS:
            v=np.array([x[k] for x in rows if k in x])
            if len(v)<.8*len(rows):
                r[k]={'status':'INSUFFICIENT_SUPPORT','finite_n':len(v)};continue
            m=float(np.median(v));q=float(np.percentile(v,75)-np.percentile(v,25));maxv=max(1.,float(np.max(np.abs(v))))
            if q<=max(32*math.ulp(maxv),1e-12*maxv):
                r[k]={'status':'UNRESOLVED_DISPERSION','finite_n':len(v)};continue
            r[k]={'status':'QUALIFIED','median':m,'iqr':q,'finite_n':len(v)}
        fs[fam]=r
    return fs

def score(g,a,scales,rawonly=False):
    if g['mechanism'] not in scales:return None,0
    values=slot_values(g,a);scale=scales[g['mechanism']]
    z=[abs((values[k]-q['median'])/q['iqr']) for k,q in scale.items() if q['status']=='QUALIFIED' and k in values and (not rawonly or k.startswith('raw|'))]
    return max(z) if z else None,len(z)

def calibrate(cal,scales):
    return {f:{mode:[score(g,'NULL',scales,mode=='raw')[0] for g in cal if g['mechanism']==f] for mode in ('all','raw')} for f in ('PHASE','COUPLE')}

def interval(k,n):
    return [0 if k==0 else float(beta.ppf(.05,k,n-k+1)),1 if k==n else float(beta.ppf(.95,k+1,n-k))]

def c7_test(held,scales,nulls):
    result={}
    for mode in ('all','raw'):
        records=[];n=len(held)
        for g in held:
            null=nulls[g['mechanism']][mode]
            assert all(v is not None for v in null)
            r={}
            for arm in ('NULL','COMP_POS','COMP_NEG'):
                z,q=score(g,arm,scales,mode=='raw')
                r[arm]={'score':z,'p':None if z is None else (1+sum(x>=z for x in null))/(len(null)+1),'qualified_slots':q}
            records.append({'world':g['world'],'mechanism':g['mechanism'],'scores':r})
        false=sum(r['scores']['NULL']['p'] is not None and r['scores']['NULL']['p']<=.05 for r in records)
        power=sum(all(r['scores'][a]['p'] is not None and r['scores'][a]['p']<=.05 for a in ('COMP_POS','COMP_NEG')) for r in records)
        total=3*n*(len(SLOTS) if mode=='all' else 18);q=sum(x['qualified_slots'] for r in records for x in r['scores'].values())
        result[mode]={'false':false,'power_both_signs':power,'groups':n,'fpr':false/n,'tpr_both_signs':power/n,'FPR_CP95':interval(false,n),'TPR_CP95':interval(power,n),'qualified_slots':q,'planned_slots':total,'qualification':q/total,'records':records}
    return result

def gain(l1,l2):
    d=(l1-l2).reshape(-1,2).mean(axis=1)
    rng=np.random.default_rng(105030703);b=d[rng.integers(len(d),size=(10000,len(d)))].mean(axis=1)
    delta=float(d.mean());den=float(l1.mean())
    return {'gain':delta,'relative_gain':delta/den if den>0 else None,'CI99':[float(v) for v in np.percentile(b,[.5,99.5])],'groups':len(d),'qualified':bool(den>0 and delta/den>=.05 and np.percentile(b,.5)>0)}

def atlas(held):
    per_field={};pairs={}
    slots=list(it.product(ROLES,NUM))
    for fam in ('PHASE','COUPLE'):
        gg=[g for g in held if g['mechanism']==fam]
        for a,(w1,w2) in it.product(('COMP_POS','COMP_NEG','RED','NULL'),TRANS):
            cols=[]
            for r,k in slots:
                d=[delta(g,a,r,w1,w2,k) for g in gg]
                vals=np.array([np.nan if v is None else v for v in d]);cols.append(vals)
                per_field[f'{fam}|{a}|{w1}:{w2}|{r}|{k}']={'negative':int(np.sum(vals<0)),'positive':int(np.sum(vals>0)),'zero':int(np.sum(vals==0)),'unknown':int(np.sum(~np.isfinite(vals)))}
            for r in ROLES:
                changes={}
                for g in gg:
                    x,y=field(g,a,r,w1,'SpectralRegime'),field(g,a,r,w2,'SpectralRegime')
                    key=str(x['value'])+'->'+str(y['value']);changes[key]=changes.get(key,0)+1
                per_field[f'{fam}|{a}|{w1}:{w2}|{r}|SpectralRegime']={'categorical_transitions':changes}
            # Both pair directions with explicit counts. No comparing units.
            for i,j in it.permutations(range(len(cols)),2):
                r,k=slots[i];s,l=slots[j]
                if REG[k]['h8_class']==REG[l]['h8_class']:continue
                x,y=cols[i],cols[j]; valid=np.isfinite(x)&np.isfinite(y)
                pairs[f'{fam}|{a}|{w1}:{w2}|{r}|{k}|{s}|{l}']=[int(valid.sum()),int(np.sum((x>0)&(y<0))),int(np.sum((x<0)&(y>0))),int(np.sum((x>0)&(y>0))),int(np.sum((x<0)&(y<0))),int(np.sum(valid&((x==0)|(y==0))))]
    return per_field,pairs

def h8_checks():
    # Direct H8 route for instrument declarations, not extra model inputs.
    x=np.sin(np.arange(48)*.12).tolist()
    base={'schema':'tlog-h8-v1','values':x,'axis':list(range(len(x))),'axis_kind':'time','axis_unit':'step','value_unit':'arbitrary','order':'ordered','windows':[{'name':'micro','start':0,'stop':48}],'backend':'f3','source':'synthetic fixture','expected_step':1,'clock_provenance':'known fixture'}
    out={}
    for key,axis in [('regular',base['axis']),('duplicate',list(range(24))+[23]+list(range(25,48))),('gap',list(range(24))+list(range(25,49))),('missing',list(range(23))+[None]+list(range(24,48)))]:
        q=core.h8_analyze(dict(base,axis=axis))
        win=q['windows'][0]
        out[key]={'window':win}
    return out

def compare_results(held,fit):
    predictions={};loss={};y=np.tile([0,1],len(held))
    for (acq,v,name),(f,clf) in fit.items():
        z=transform(feature_rows(held,acq,v),f);pr=clf.predict_proba(z)[:,1]
        l=(pr-y)**2; loss[acq,v,name]=l
        rec={'Brier':float(l.mean()),'accuracy':float(np.mean((pr>=.5)==y)),'predictions':pr.tolist(),'numeric_count':f['numeric_count'],'flag_count':f['flag_count'],'by_mechanism':{}}
        for fam in sorted({g['mechanism'] for g in held}):
            mask=np.repeat([g['mechanism']==fam for g in held],2)
            rec['by_mechanism'][fam]={'Brier':float(l[mask].mean()),'accuracy':float(np.mean((pr[mask]>=.5)==y[mask]))}
        predictions['|'.join((acq,v,name))]=rec
        # Exact redundant label alias in every model using that view.
        for i,g in enumerate(held):
            if acq=='RED' or (acq=='RANDOM' and g['random_choice']=='RED') or (v=='TRANS_SIMPLE' and g['mechanism']=='PHASE'):
                assert pr[2*i]==pr[2*i+1]
    return predictions,loss

def evaluate(dev,cal,held,novel,fit,scales,nulls):
    models,loss=compare_results(held,fit)
    novel_models,_=compare_results(novel,fit)
    comparisons={};gates={}
    spec={
        'joint_complement':('RED','TEMP_SIMPLE','COMP','TEMP_SIMPLE',None),
        'transversal_coupling':('RED','TRANS_SIMPLE','COMP','TRANS_SIMPLE','COUPLE'),
        'temporal_phase':('COMP','TRANS_SIMPLE','COMP','TEMP_SIMPLE','PHASE'),
        '29_increment':('COMP','TEMP_SIMPLE','COMP','TEMP_PLUS29',None),
        'signed_increment':('COMP','TEMP_PLUS29','COMP','TEMP_SIGNED',None),
        'complement_vs_random_temp':('RANDOM','TEMP_SIMPLE','COMP','TEMP_SIMPLE',None),
        'complement_vs_random_trans':('RANDOM','TRANS_SIMPLE','COMP','TRANS_SIMPLE',None)}
    for name,(a,v,b,w,fam) in spec.items():
        mask=np.repeat([fam is None or g['mechanism']==fam for g in held],2)
        comparisons[name]={m:gain(loss[a,v,m][mask],loss[b,w,m][mask]) for m in ('LR','ET')}
        if name in P['gates']:gates[name]=all(x['qualified'] for x in comparisons[name].values())
    c7=c7_test(held,scales,nulls);r=c7['all']
    gates['C7_FPR']=r['fpr']<=.05 and r['FPR_CP95'][1]<=.10
    gates['C7_power']=r['tpr_both_signs']>=.5 and r['TPR_CP95'][0]>=.35
    gates['C8']=r['qualification']>=.8 # aliases asserted in computations and model replay
    ff,pairs=atlas(held)
    dump(HERE/'field_atlas.json.gz',ff);dump(HERE/'oriented_pair_atlas.json.gz',pairs)
    # Loss under hidden inversion: no new model call necessary; exact sample alias
    hidden={}
    y=np.tile([0,1],len(held))  # Prespecified labels of this exact nominal HELD sublot.
    for key,q in models.items():
        if not key.startswith('COMP|'):continue
        pr=np.array(q['predictions']);ordinary=(pr-y)**2
        hidden[key]={'Brier_if_both_signs_sensor_reversed':float(np.mean((pr.reshape(-1,2)[:,::-1].ravel()-y)**2)),'ordinary_Brier':float(np.mean(ordinary))}
    return {'groups':{s:len(g) for s,g in [('DEV',dev),('CAL',cal),('HELD',held),('NOVEL',novel)]},
            'requested_ordered_batteries':sum(map(len,(dev,cal,held,novel)))*5*3,'unordered_fields_excluded_from_prediction':list(FIELDS),
            'all_fields_available_counts':{f:sum(g['battery'][a][str(w)]['fields'][f]['status'].startswith('AVAILABLE') for g in dev+cal+held+novel for a in g['battery'] for w in W) for f in FIELDS},
            'gates':gates,'held_models':models,'novel_models':novel_models,'comparisons':comparisons,
            'C7':c7,'C8':{'qualification':r['qualification'],'nominal_phase_exact_unordered_aliases':sum(g['mechanism']=='PHASE' for g in held),'redundant_exact_label_aliases':len(held),'hidden_sensor_exact_inversion_pairs':len(held),'hidden_sensor_stress':hidden,
            'unknown_polarity_status':'SIGNED_PHYSICAL_INTERPRETATION_NOT_ESTABLISHED','novel_C7_status':'NO_MATCHED_NULL_CALIBRATION'},
            'field_atlas_rows':len(ff),'oriented_pair_rows':len(pairs),'pair_order':'[valid, first_positive_second_negative, first_negative_second_positive, both_positive, both_negative, any_zero]',
            'registry':{k:REG[k]['h8_class'] for k in FIELDS},'environment':{'python':sys.version,'numpy':np.__version__,'core_sha256':P['core_sha256']}}

def main():
    p=argparse.ArgumentParser();p.add_argument('--workers',type=int,default=2);p.add_argument('--replay',action='store_true');q=p.parse_args()
    dev=worlds('DEV',q.workers);cal=worlds('CAL',q.workers)
    scales=null_fit(dev);nulls=calibrate(cal,scales);fit=models_fit(dev)
    fit_blob=pickle.dumps(fit,protocol=4)
    freeze={'model_pickle_sha256':hashlib.sha256(fit_blob).hexdigest(),'per_model':{'|'.join(k):hashlib.sha256(pickle.dumps(v,protocol=4)).hexdigest() for k,v in fit.items()},'protocol_sha256':hashlib.sha256((HERE/'protocol.json').read_bytes()).hexdigest(),'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'core_sha256':P['core_sha256']}
    if q.replay:
        assert load(HERE/'model_preheld_seal.json')==freeze
        assert load(HERE/'calibration.json')=={'scales':scales,'nulls':nulls}
    else:
        assert not (HERE/'worlds/HELD').exists() and not (HERE/'worlds/NOVEL').exists()
        dump(HERE/'model_preheld_seal.json',freeze);dump(HERE/'calibration.json',{'scales':scales,'nulls':nulls})
        (HERE/'models.pkl').write_bytes(fit_blob)
    print('DEV and CAL frozen; begin HELD and NOVEL',flush=True)
    held=worlds('HELD',q.workers);novel=worlds('NOVEL',q.workers)
    assert len({g['seed'] for g in dev+cal+held+novel})==sum(map(len,(dev,cal,held,novel)))
    results=evaluate(dev,cal,held,novel,fit,scales,nulls);results['C8']['H8_fixtures']=h8_checks()
    out=HERE/('results_replay.json' if q.replay else 'results.json')
    dump(out,results)
    if q.replay:assert out.read_bytes()==(HERE/'results.json').read_bytes()
    print(json.dumps({'gates':results['gates'],'groups':results['groups'],'models':{k:v['Brier'] for k,v in results['held_models'].items()},'C7':{k:{v0:v[v0] for v0 in ('false','power_both_signs','qualification')} for k,v in results['C7'].items()}},indent=2),flush=True)

if __name__=='__main__':main()
