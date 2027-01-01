"""S104-A, executable synthetic protocol; no physical or causal certification."""
import gzip
import hashlib
import itertools as it
import json
import math
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import warnings

os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
os.environ['MKL_NUM_THREADS']='1'
import numpy as np
from scipy.stats import beta
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'frozen'))
import TLog_V3_4_5_Universel_Candidate as core

HERE=Path(__file__).resolve().parent
SHA='45a3bcef40910374855a9bab8c056e0fe4353e393354a05bf5f39878288d8880'
assert hashlib.sha256(Path(core.__file__).read_bytes()).hexdigest()==SHA
PROTOCOL=json.loads((HERE/'protocol.json').read_text())
W=(32,64,96); STAGES=(0,32,64,96); ON=144
ROLES=('target','complement')
FIELDS=tuple(core.V25_BATTERY_NAMES)
REG=core.h8_registry()['fields']
NUM=tuple(k for k in FIELDS if k!='SpectralRegime')
assert len(FIELDS)==29 and len(NUM)==28
FAMILIES=('AR1_amp','AR2_damping','tanh_relaxation')
SPLITS={s:[i for i in range(len_) ] for s,len_ in PROTOCOL['split'].items()}
OFFSETS={'DEV':1000000,'CAL':2000000,'HELD':3000000}

def dump(path, value):
    raw=(json.dumps(value,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n').encode()
    if str(path).endswith('.gz'):
        raw=gzip.compress(raw,mtime=0)
    Path(path).write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()

def seed(split,index):
    return PROTOCOL['master_seed']+OFFSETS[split]+index

def make_world(split,index):
    rng=np.random.default_rng(seed(split,index))
    family=FAMILIES[int(rng.integers(3))]
    eps=rng.normal(size=240)*.25
    noise=rng.normal(size=240)*.07
    x=np.zeros(240); y=np.zeros(240)
    theta=float(rng.uniform(.35,1.0)); radius=float(rng.uniform(.45,.65))
    gain=float(rng.uniform(1.5,2.25)); damping=float(rng.uniform(.85,.93))
    relax=float(rng.uniform(.30,.70)); relax_after=float(rng.uniform(.95,1.4))
    smooth=float(rng.uniform(.6,.85))
    for t in range(2,240):
        if family=='AR1_amp':
            x[t]=relax*x[t-1]+eps[t]
            y[t]=x[t]
        elif family=='AR2_damping':
            r1=radius
            r2=damping if t>=ON else radius
            x[t]=2*r1*math.cos(theta)*x[t-1]-r1*r1*x[t-2]+eps[t]
            y[t]=2*r2*math.cos(theta)*y[t-1]-r2*r2*y[t-2]+eps[t]
        else:
            r2=relax_after if t>=ON else relax
            x[t]=relax*np.tanh(x[t-1])+eps[t]
            y[t]=r2*np.tanh(y[t-1])+eps[t]
    if family=='AR1_amp':
        y[ON:]=gain*x[ON:]
    z=x.copy()
    if family=='AR1_amp':
        z[ON:]=gain*z[ON:]  # exact target alias by construction
    else:
        for t in range(ON,240):
            z[t]=smooth*z[t-1]+(1-smooth)*x[t]
    observations={'N':(x,x+noise),'P':(y,y+noise),'I':(z,x+noise)}
    assert all(np.array_equal(v[0][:ON],x[:ON]) and np.array_equal(v[1][:ON],(x+noise)[:ON]) for v in observations.values())
    assert (family!='AR1_amp' or np.array_equal(observations['P'][0],observations['I'][0]))
    assert np.array_equal(observations['I'][1], observations['N'][1])
    return family, observations, {'theta':theta,'radius':radius,'gain':gain,'damping':damping,'relax':relax,'relax_after':relax_after,'smooth':smooth}

def simple(v):
    # Same prefix, no label or simulator parameter supplied.
    def acf(k):
        a,b=v[:-k],v[k:]
        return float(np.corrcoef(a,b)[0,1]) if np.std(a)>0 and np.std(b)>0 else None
    sd=float(np.std(v))
    return {'mean':float(np.mean(v)),'log_std':math.log(sd) if sd>0 else None,
        'range_C1_proxy':float(np.ptp(v)),'lag1_C4_proxy':acf(1),'lag2':acf(2),
        'log_mean_abs_diff':math.log(float(np.mean(np.abs(np.diff(v))))) if np.any(np.diff(v)) else None}

def measure(v):
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        obs=core.s57_qualified_battery(v,backend='f3',order='ordered_time',dt=1,clock_provenance='declared synthetic sample clock')
    fields={k: {'value':r['value'],'status':r['status'],'unit':r['unit'],'h8':REG[k]['h8_class']} for k,r in obs['fields'].items()}
    assert set(fields)==set(FIELDS)
    for k,r in fields.items():
        assert r['value'] is None or isinstance(r['value'],str) or math.isfinite(r['value'])
    return {'fields':fields,'simple':simple(v),'C8_status':obs['status']}

def compute(task):
    split,index=task
    fam,obs,parameters=make_world(split,index)
    out={'split':split,'index':index,'seed':seed(split,index),'family':fam,'parameters':parameters,'arms':{}}
    # Cache exact copies across arms, roles, and windows; no silent approximation.
    cache={}; requested=0
    for arm,signals in obs.items():
        results={}
        for role,signal in zip(ROLES,signals):
            for stage,w in it.product(STAGES,W):
                v=signal[ON+stage-w:ON+stage]
                assert len(v)==w
                key=(role,stage,w)
                raw=v.tobytes()
                requested+=1
                if raw not in cache:
                    cache[raw]=measure(v)
                results['%s:%d:%d'%key]=cache[raw]
        out['arms'][arm]={'signals':{r:s.tolist() for r,s in zip(ROLES,signals)},'measurements':results}
    out['requests']=requested
    out['unique_batteries']=len(cache)
    if fam=='AR1_amp':
        for stage,w in it.product(STAGES,W):
            k=f'target:{stage}:{w}'
            assert out['arms']['P']['measurements'][k]==out['arms']['I']['measurements'][k]
    return out

def get_rows(split,workers):
    path=HERE/'worlds'/split; path.mkdir(parents=True,exist_ok=True)
    todo=[(split,i) for i in SPLITS[split] if not (path/f'{i:03d}.json.gz').exists()]
    if todo:
        with ProcessPoolExecutor(max_workers=workers) as ex:
            for i,world in enumerate(ex.map(compute,todo),1):
                dump(path/f"{world['index']:03d}.json.gz",world)
                if i%8==0 or i==len(todo):
                    print(split,i,'/',len(todo),flush=True)
    rows=[json.loads(gzip.decompress((path/f'{i:03d}.json.gz').read_bytes())) for i in SPLITS[split]]
    assert len({x['seed'] for x in rows})==len(rows)
    return rows

def entry(world,arm,role,stage,w,k):
    return world['arms'][arm]['measurements'][f'{role}:{stage}:{w}']['fields'][k]

def delta(world,arm,role,stage,w,k):
    a=entry(world,arm,role,0,w,k)
    b=entry(world,arm,role,stage,w,k)
    if a['status'].startswith('AVAILABLE') and b['status'].startswith('AVAILABLE'):
        if isinstance(a['value'],(float,int)) and isinstance(b['value'],(float,int)):
            d=b['value']-a['value']
            if math.isfinite(d): return float(d)
    return None

SLOTS=tuple(it.product(ROLES,STAGES[1:],W,NUM))
def fit_scales(dev):
    ans={}
    for slot in SLOTS:
        vs=[delta(g,arm,*slot) for g in dev for arm in ('N','I')]
        vs=np.array([v for v in vs if v is not None])
        if len(vs)<.8*len(dev)*2:
            ans[slot]=(None,None,len(vs),'INSUFFICIENT_SUPPORT');continue
        m=float(np.median(vs)); scale=float(np.subtract(*np.percentile(vs,[75,25])))
        maximum=max(1.,float(np.max(np.abs(vs))))
        floor=max(32*math.ulp(maximum),1e-12*maximum)
        if scale<=floor:
            ans[slot]=(None,None,len(vs),'UNRESOLVED_DISPERSION');continue
        ans[slot]=(m,scale,len(vs),'QUALIFIED')
    return ans

def signed_standard(g,a,slot,scales):
    d=delta(g,a,*slot)
    m,s,_,q=scales[slot]
    if d is None or s is None: return None
    return (d-m)/s

def scores(g,a,roles,scales):
    return {k:signed_standard(g,a,k,scales) for k in SLOTS if k[0] in roles}

def maximum(g,a,roles,scales):
    v=[abs(x) for x in scores(g,a,roles,scales).values() if x is not None]
    return max(v) if v else None

def rank(score, null):
    return (1+sum(v>=score for v in null))/(len(null)+1) if score is not None else None

def feature_dict(g,a,roles,variant,scales,null):
    result={}
    for role,stage,w in it.product(roles,STAGES,W):
        rec=g['arms'][a]['measurements'][f'{role}:{stage}:{w}']
        name=f'{role}:{stage}:{w}'
        for k,v in rec['simple'].items():
            if v is not None:
                result['num|simple|'+name+'|'+k]=v
            else:
                result['flag|missing|simple|'+name+'|'+k]=1
        if variant=='SIMPLE': continue
        for k,r in rec['fields'].items():
            result['flag|status|'+name+'|'+k+'|'+r['status']]=1
            if r['value'] is not None:
                if isinstance(r['value'],str): result['flag|cat|'+name+'|'+k+'|'+r['value']]=1
                else: result['num|field|'+name+'|'+k]=r['value']
        if variant=='PLUS29' or stage==0: continue
        for k in FIELDS:
            baseline=entry(g,a,role,0,w,k); current=entry(g,a,role,stage,w,k)
            if baseline['status']!=current['status']:
                result[f"flag|status_transition|{name}|{k}|{baseline['status']}->{current['status']}"]=1
            if k=='SpectralRegime':
                if baseline['value'] is not None and current['value'] is not None:
                    result[f"flag|category_transition|{name}|{baseline['value']}->{current['value']}"]=1
                continue
            d=delta(g,a,role,stage,w,k)
            if d is not None:
                result['num|delta|'+name+'|'+k]=d
                result[f"flag|sign|{name}|{k}|{int(np.sign(d))}"]=1
        for k,l in it.combinations(NUM,2):
            d=delta(g,a,role,stage,w,k); e=delta(g,a,role,stage,w,l)
            if d is not None and e is not None and d*e<0:
                # Ordered orientation encoded once: the opposite orientation is its negative.
                # Both directions retained in the atlas by sign, not counted as independent facts.
                result[f"flag|opposite_pair|{name}|{k}|{l}|{int(np.sign(d))}"]=1
    if variant=='PLUS_SIGN':
        for role,w,k in it.product(roles,W,NUM):
            stages=[s for s in STAGES[1:] if (v:=signed_standard(g,a,(role,s,w,k),scales)) is not None and rank(abs(v),null)<=.05]
            if stages: result[f"flag|first_crossing|{role}|{w}|{k}|{min(stages)}"]=1
    return result

def features(rows,roles,variant,scales,null):
    return [feature_dict(g,a,roles,variant,scales,null) for g in rows for a in ('N','P','I')]

def vectorize(train,others):
    names=sorted(set().union(*(set(row) for row in train)))
    position={k:i for i,k in enumerate(names)}
    flags=np.array([x.startswith('flag|') for x in names])
    def mat(rows):
        a=np.full((len(rows),len(names)),np.nan)
        a[:,flags]=0.
        for i,row in enumerate(rows):
            for k,v in row.items():
                if k in position: a[i,position[k]]=v
        return a
    a=mat(train); b=mat(others)
    center=np.nanmedian(a,axis=0); center[flags]=0.
    spread=np.nanpercentile(a,75,axis=0)-np.nanpercentile(a,25,axis=0)
    maximum=np.maximum(1.,np.nanmax(np.abs(a),axis=0))
    eligible=flags|((np.sum(np.isfinite(a),axis=0)>=.8*len(a)) & (spread>np.maximum(32*np.spacing(maximum),1e-12*maximum)))
    spread[flags]=1.
    aa=np.where(np.isfinite(a[:,eligible]),a[:,eligible],center[eligible])
    bb=np.where(np.isfinite(b[:,eligible]),b[:,eligible],center[eligible])
    aa=np.clip((aa-center[eligible])/spread[eligible],-12,12)
    bb=np.clip((bb-center[eligible])/spread[eligible],-12,12)
    return aa,bb,{'candidate_features':len(names),'retained_features':int(eligible.sum()),'retained_numeric':int((eligible&~flags).sum()),'retained_flags':int((eligible&flags).sum())}

def exact_bounds(k,n):
    return [0. if k==0 else float(beta.ppf(.05,k,n-k+1)),1. if k==n else float(beta.ppf(.95,k+1,n-k))]

def c7_report(held,roles,scales,null):
    n=len(held); false=power=valid=total=0
    rows=[]; first_crossings=0; qualified_slots=0; ref={}
    for g in held:
        rec={}
        for a in ('N','P','I'):
            ss=scores(g,a,roles,scales)
            q=sum(v is not None for v in ss.values()); valid+=q; total+=len(ss)
            p=rank(maximum(g,a,roles,scales),null)
            rec[a]={'p':p,'qualified_slots':q,'planned_slots':len(ss)}
            for role,w,k in it.product(roles,W,NUM):
                stages=[s for s in STAGES[1:] if (v:=ss.get((role,s,w,k))) is not None and rank(abs(v),null)<=.05]
                if stages:
                    first_crossings+=1
                    ref[str((a,role,w,k))]=ref.get(str((a,role,w,k)),0)+1
        false+=int(any(rec[a]['p'] is not None and rec[a]['p']<=.05 for a in ('N','I')))
        power+=int(rec['P']['p'] is not None and rec['P']['p']<=.05)
        rows.append({'world':g['index'],'family':g['family'],'arms':rec})
    return {'false_groups':false,'power_groups':power,'n_groups':n,'FPR':false/n,'FPR_bounds_one_sided95':exact_bounds(false,n),
        'TPR':power/n,'TPR_bounds_one_sided95':exact_bounds(power,n),'qualified_slots':valid,'planned_slots':total,'qualification':valid/total,
        'first_crossings':first_crossings,'first_crossing_by_arm_role_width_field':ref,'rows':rows}

def interval_gain(a,b):
    # Positive = candidate lower error, paired independent worlds.
    d=(a-b).reshape(-1,3).mean(axis=1)
    rng=np.random.default_rng(1042607)
    v=d[rng.integers(len(d),size=(5000,len(d)))].mean(axis=1)
    return [float(np.mean(d)),*map(float,np.percentile(v,[.625,99.375]))]

def atlas(rows,scales,null):
    # Full field-specific atlas; no averaged dimension. Categories and missing are separate.
    report={}
    for arm,role,stage,w,k in it.product(('N','P','I'),ROLES,STAGES[1:],W,FIELDS):
        signs=[delta(g,arm,role,stage,w,k) for g in rows]
        valid=[v for v in signs if v is not None]
        if k=='SpectralRegime':
            changes={}
            for g in rows:
                a=entry(g,arm,role,0,w,k); b=entry(g,arm,role,stage,w,k)
                key=f"{a['value']} -> {b['value']}"
                changes[key]=changes.get(key,0)+1
            item={'category_transitions':changes}
        else:
            item={'valid':len(valid),'negative':sum(v<0 for v in valid),'positive':sum(v>0 for v in valid),
              'zero':sum(v==0 for v in valid),'non_estimable':len(signs)-len(valid),
              'calibrated_slot_qualified':scales[(role,stage,w,k)][3]}
        report['|'.join(map(str,(arm,role,stage,w,k)))]=item
    opposition={}
    for arm,role,stage,w in it.product(('N','P','I'),ROLES,STAGES[1:],W):
        ds=np.array([[np.nan if (v:=delta(g,arm,role,stage,w,k)) is None else v for k in NUM] for g in rows])
        for a,b in it.combinations(range(len(NUM)),2):
            va,vb=ds[:,a],ds[:,b]; valid=np.isfinite(va)&np.isfinite(vb)
            pn=int(np.sum((va>0)&(vb<0))); np_=int(np.sum((va<0)&(vb>0)))
            # Store both directions explicitly.
            for i,j,x,y in [(a,b,pn,np_),(b,a,np_,pn)]:
                key='|'.join(map(str,(arm,role,stage,w,NUM[i],NUM[j])))
                opposition[key]={'valid':int(valid.sum()),'first_positive_second_negative':x,'first_negative_second_positive':y,
                    'first_class':REG[NUM[i]]['h8_class'],'second_class':REG[NUM[j]]['h8_class']}
    return report,opposition

def main():
    workers=int(os.environ.get('S104_A_WORKERS','2'))
    dev=get_rows('DEV',workers)
    cal=get_rows('CAL',workers)
    scales=fit_scales(dev)
    nulls={key:[max(v for a in ('N','I') if (v:=maximum(g,a,roles,scales)) is not None) for g in cal] for key,roles in [('primary',ROLES[:1]),('joint',ROLES)]}
    dump(HERE/'calibration.json',{'scales':{'|'.join(map(str,k)):v for k,v in scales.items()},'group_max_null':nulls})
    # Fit models on DEV and record frozen parameters before generating HELD.
    # Model feature keys and numeric preprocessing depend only on DEV and declared CAL.
    from pickle import dumps
    trained={}
    for key,roles in [('primary',ROLES[:1]),('joint',ROLES)]:
        for variant in ('SIMPLE','PLUS29','PLUS_SIGN'):
            f=features(dev,roles,variant,scales,nulls[key])
            x,_,meta=vectorize(f,[])
            y=np.tile([0,1,0],len(dev))
            for model,clf in [('LR',LogisticRegression(C=.1,max_iter=2500,solver='lbfgs',random_state=1042608)),('ET',ExtraTreesClassifier(n_estimators=128,max_features='sqrt',min_samples_leaf=3,random_state=1042608,n_jobs=1))]:
                with threadpool_limits(limits=1): clf.fit(x,y)
                trained[key,variant,model]=(clf,f,meta)
    seal={f'{k[0]}|{k[1]}|{k[2]}':hashlib.sha256(dumps(v[0],protocol=4)).hexdigest() for k,v in trained.items()}
    dump(HERE/'model_preheld_seal.json',seal)
    print('DEV+CAL FROZEN; BEGIN HELD',flush=True)
    held=get_rows('HELD',workers)
    all_seeds={g['seed'] for g in dev+cal+held}
    assert len(all_seeds)==len(dev)+len(cal)+len(held)
    y=np.tile([0,1,0],len(held))
    models={}; losses={}
    for (key,variant,model),(clf,f,meta) in trained.items():
        roles=ROLES[:1] if key=='primary' else ROLES
        fx=features(held,roles,variant,scales,nulls[key])
        xx,xt,m=vectorize(f,fx)
        assert meta==m
        p=clf.predict_proba(xt)[:,1]; loss=(p-y)**2
        losses[key,variant,model]=loss
        fam={k:float(loss.reshape(-1,3)[[g['family']==k for g in held]].mean()) for k in FAMILIES if any(g['family']==k for g in held)}
        models['|'.join((key,variant,model))]={'Brier':float(loss.mean()),'by_family':fam,'preprocessing':meta,
          'predictions':p.tolist(),'balanced_accuracy_at_.5':float(((p>=.5)==y).reshape(-1,3).mean())}
        # Alias predictions must match within each AR1 world if only primary used.
        if key=='primary':
            assert all(p[3*i+1]==p[3*i+2] for i,g in enumerate(held) if g['family']=='AR1_amp')
    comparisons={}
    gates={}
    for key in ('primary','joint'):
        for variant,base in [('PLUS29','SIMPLE'),('PLUS_SIGN','PLUS29')]:
            for model in ('LR','ET'):
                a=losses[key,base,model]; b=losses[key,variant,model]; ci=interval_gain(a,b)
                comparisons['|'.join((key,variant,base,model))]={'gain':ci[0],'simultaneous_98.75pct_CI':ci[1:],'relative_gain':ci[0]/float(a.mean()),
                    'qualifies':bool(ci[1]>0 and ci[0]/a.mean()>=.05)}
    gates['PLUS29_joint']=all(comparisons[f'joint|PLUS29|SIMPLE|{m}']['qualifies'] for m in ('LR','ET'))
    gates['SIGNED_joint']=all(comparisons[f'joint|PLUS_SIGN|PLUS29|{m}']['qualifies'] for m in ('LR','ET'))
    c7={key:c7_report(held,roles,scales,nulls[key]) for key,roles in [('primary',ROLES[:1]),('joint',ROLES)]}
    c=c7['joint']
    gates['C7_FPR']=c['FPR']<=.05 and c['FPR_bounds_one_sided95'][1]<=.10
    gates['C7_TPR']=c['TPR']>=.5 and c['TPR_bounds_one_sided95'][0]>=.35
    gates['C8_qualification']=c['qualification']>=.8
    comp={}
    for v in ('SIMPLE','PLUS29','PLUS_SIGN'):
        for m in ('LR','ET'):
            a=losses['primary',v,m]; b=losses['joint',v,m]
            comp[f'{v}|{m}']=interval_gain(a,b)
    # Joint uses two streams vs primary one, explicitly not equal acquisition budget.
    gates['complement_descriptive']=all(comp[f'SIMPLE|{m}'][0]>0 for m in ('LR','ET'))
    atlas_rows,opp=atlas(held,scales,nulls['joint'])
    dump(HERE/'field_atlas.json',atlas_rows); dump(HERE/'opposition_atlas.json.gz',opp)
    res={'gates':gates,'model_comparisons':comparisons,'models':models,'C7':c7,'complement_extra_sensor_not_equal_budget':comp,
         'groups':{s:len(rr) for s,rr in [('DEV',dev),('CAL',cal),('HELD',held)]},
         'family_counts':{s:{k:sum(g['family']==k for g in rr) for k in FAMILIES} for s,rr in [('DEV',dev),('CAL',cal),('HELD',held)]},
         'requested_batteries':sum(g['requests'] for g in dev+cal+held),'unique_batteries':sum(g['unique_batteries'] for g in dev+cal+held),
         'reserved_exact_target_aliases':sum(g['family']=='AR1_amp' for g in held),
         'C8_developer_scale_status':{k:sum(v[3]==k for v in scales.values()) for k in ('QUALIFIED','INSUFFICIENT_SUPPORT','UNRESOLVED_DISPERSION')},
         'opposition_atlas_rows':len(opp),'field_atlas_rows':len(atlas_rows),
         'environment':{'python':sys.version,'numpy':np.__version__,'core_sha256':SHA},
         'limitation':'synthetic only; score ranks assume exchangeability, no physical causality or reference4 validation'}
    dump(HERE/'results.json',res)
    print(json.dumps({k:res[k] for k in ('gates','groups','family_counts','unique_batteries','reserved_exact_target_aliases','C8_developer_scale_status')},indent=2))
    print({k:v['Brier'] for k,v in models.items()})
    print({k:{n:v[n] for n in ('FPR','TPR','qualification')} for k,v in c7.items()})
if __name__=='__main__':main()
