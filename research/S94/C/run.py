import argparse, hashlib, importlib.util, json, math, sys, zipfile
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
import joblib
HERE=Path(__file__).resolve().parent
MON=HERE.parent/'TLog_V3_4_0_Universel_Candidate.py'
SHA='e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e'
assert hashlib.sha256(MON.read_bytes()).hexdigest()==SHA
spec=importlib.util.spec_from_file_location('tlog_s94c',MON)
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
PART={'dev':(24,94031101),'cal':(24,94031102),'held':(48,94031103)}
H=np.array([.25,.5,1.])
LEVELS=np.array([-1.,-.5,-.25,0,.25,.5,1.])
STATES=['LIN','PHYS','SENSOR','MIX']
VIEWS={'Y':['Y'],'RED':['Y','R'],'COMP':['Y','C']}
CONFIGS=['RAW','SIMPLE','SIMPLE_W','SIMPLE_29','SIMPLE_29_T','SIMPLE_29_T_RES','SIMPLE_29_T_REP','SIMPLE_29_T_RESP','SIMPLE_29_T_DUP','SIMPLE_29_W']
FIELDS=list(m.f3_ESTIMATOR_CLASSES_29)
def js(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n'
def write(name,x): (HERE/name).write_text(js(x))
def val(x):return None if not np.isfinite(x) else float(x)
def F(x,a,fam):
    if fam=='cubic':return x+a*x**3
    if fam=='tanh':return np.tanh((1+a)*x)/(1+a)
    if fam=='abs_power':return x+a*x*np.abs(x)
    if fam=='atan':return np.arctan((1+a)*x)/(1+a)
    raise ValueError(fam)
def quant(x,q):return q*np.round(x/q)
def sensor_spec(rng,part):
    ref=float(np.exp(rng.uniform(-2.,2.)));offset=float(rng.uniform(-4,4)*ref)
    q=float(ref*rng.choice([.005,.03,.10,.25] if part!='held' else [.007,.045,.15,.4]))
    noise=float(ref*rng.uniform(.005,.12 if part!='held' else .22))
    # Reference levels fixed independently; per-level SD uses 64 repeats.
    r=offset+ref*np.array([-.2,0,.2])[:,None]+noise*rng.normal(size=(3,64))
    cal=quant(r,q)
    rep=float(np.sqrt(np.mean(np.var(cal,axis=1,ddof=1))))
    return dict(ref=ref,offset=offset,q=q,noise=noise,rep=rep,cal=cal.tolist(),draw=rng.normal(size=112))
def read_sensor(x,s):
    return quant(s['offset']+s['ref']*x+s['noise']*s['draw'],s['q'])
def relative_response(x,u,ref):
    return np.array([(np.median(x[u==h])-np.median(x[u==-h]))/(2*h*ref) for h in H])
def diagnostics(x,u,s):
    iq=float(np.percentile(x,75)-np.percentile(x,25))
    resp=relative_response(x,u,s['ref'])
    raw=relative_response(x,u,1.)
    def simple(a,iq): return [iq,*a.tolist(),abs(float(a[-1]-a[0])),abs(float(a[1]-a[0]))]
    return dict(w_res=s['q']/iq if iq>0 else None,w_rep=s['rep']/iq if iq>0 else None,resp=resp.tolist(),raw=simple(raw,iq),simple=simple(resp,iq/s['ref']))
def measure(x,u,s,truth):
    dia=diagnostics(x,u,s)
    fields=m.f3_compute_29_estimators(x)
    assert len(fields)==29
    d=fields['LevinaBickel'];t=None if d is None else (d-4)*math.log(len(x))
    return dict(**dia,fields=fields,d=d,T=t,T_RES=None if t is None or dia['w_res'] is None else t/(1+dia['w_res']),
        T_REP=None if t is None or dia['w_rep'] is None else t/(1+dia['w_rep']),
        T_RESP=[None if t is None else t*abs(v) for v in dia['resp']],
        response_truth=relative_response(truth,u,1.).tolist(),
        response_mae=float(np.mean(np.abs(np.array(dia['resp'])-relative_response(truth,u,1.)))),
        calibration={k:v for k,v in s.items() if k!='draw'})
def generate(part,limit=None):
    nw,seed=PART[part];rng=np.random.default_rng(seed);rows=[]
    for i in range(nw if limit is None else limit):
        family=(('cubic','tanh') if part!='held' else ('abs_power','atan'))[i%2]
        a=float(rng.uniform(.3,.9))
        u=np.repeat(rng.permutation(LEVELS),16)
        sy,sr,sc=[sensor_spec(rng,part) for _ in range(3)]
        Fy=F(u,a,family)
        for state in STATES:
            phys=state in ('PHYS','MIX');sens=state in ('SENSOR','MIX')
            x=Fy if phys else u
            # Both observational twins share exactly the same computed Fy.
            y=F(x,a,family) if state=='MIX' else Fy if state in ('PHYS','SENSOR') else u
            readings={'Y':read_sensor(y,sy),'R':read_sensor(y,sr),'C':read_sensor(x,sc)}
            row=dict(part=part,world=i,family=family,state=state,physical=int(phys),sensor=int(sens),u=u.tolist(),strength=a,
                signals={k:v.tolist() for k,v in readings.items()},measures={k:measure(v,u,s,x if k=='C' else y) for k,v,s in zip(['Y','R','C'],readings.values(),[sy,sr,sc])})
            rows.append(row)
        p,s=rows[-3],rows[-2]
        assert p['signals']['Y']==s['signals']['Y'] and p['signals']['R']==s['signals']['R']
        assert p['measures']['Y']==s['measures']['Y'] and p['measures']['R']==s['measures']['R']
        if (i+1)%4==0:print(part,i+1,flush=True)
    return rows
def fields(a):
    out=[]
    for k in FIELDS:
        v=a['fields'][k]
        if k=='SpectralRegime':
            out.extend([float(v=='powerlaw_fbm'),float(v=='nonqualified_spectrum'),float(v is None)])
        else:out.extend([np.nan if v is None else float(v),float(v is None)])
    return out
def row_features(r,view,cfg):
    out=[]
    for f in VIEWS[view]:
        a=r['measures'][f]
        w=[np.nan if a[k] is None else a[k] for k in ('w_res','w_rep')]
        v=a['raw'] if cfg=='RAW' else a['simple']
        x=list(v)
        if '_29' in cfg:x+=fields(a)
        if cfg in ('SIMPLE_W','SIMPLE_29_W'):x+=w
        if cfg=='SIMPLE_29_T':x+=[a['T']]
        if cfg in ('SIMPLE_29_T_RES','SIMPLE_29_T_REP'):x+=[a[cfg.split('29_')[1]]]
        if cfg=='SIMPLE_29_T_RESP':x+=a['T_RESP']
        if cfg=='SIMPLE_29_T_DUP':x+=[a['T']]*3
        out.extend(np.nan if v is None else float(v) for v in x)
    return out
def fit_models(dev):
    models={}
    for view in VIEWS:
        for config in CONFIGS:
            x=np.array([row_features(r,view,config) for r in dev])
            for target in ('physical','sensor'):
                y=[r[target] for r in dev]
                model=make_pipeline(SimpleImputer(strategy='median',keep_empty_features=True),StandardScaler(),LogisticRegression(C=1,solver='lbfgs',max_iter=1000))
                model.fit(x,y)
                models[(view,config,target)]=model
    return models
def predict(rows,models):
    scores={}
    for key,model in models.items():
        v,c,t=key;x=np.array([row_features(r,v,c) for r in rows])
        scores['|'.join(key)]=model.predict_proba(x)[:,1].tolist()
    return scores
def qual(r):
    a=r['measures']['C']
    return None if a['w_res'] is None or a['w_rep'] is None else max(a['w_res'],a['w_rep'])
def cal_cut(cal):
    q=sorted(qual(r) for r in cal if qual(r) is not None)
    target=int(np.ceil(.7*len(cal)))
    return q[min(target,len(q))-1]
def paired_ci(rows,d):
    g=np.array([np.mean([v for r,v in zip(rows,d) if r['world']==w]) for w in sorted({r['world'] for r in rows})])
    z=np.random.default_rng(94031999).choice(g,(2000,len(g)),replace=True).mean(1)
    return [float(g.mean()),*[float(v) for v in np.quantile(z,[.025,.975])]]
def compare(rows,loss,k0,k1):
    ci=paired_ci(rows,loss[k0]-loss[k1]);return dict(base=k0,alternative=k1,gain_ci=ci,passes=bool(ci[0]>=.01 and ci[1]>0))
def summarize(rows,pred,cut):
    loss={};metrics={}
    for k,p in pred.items():
        t=k.split('|')[-1];p=np.array(p);y=np.array([r[t] for r in rows])
        loss[k]=(p-y)**2
        metrics[k]={'brier':float(loss[k].mean()),'error':float(np.mean((p>=.5)!=y)), 'by_family':{fam:float(np.mean([v for r,v in zip(rows,loss[k]) if r['family']==fam])) for fam in sorted({r['family'] for r in rows})}}
    comps=[]
    for target in ('physical','sensor'):
        for view in VIEWS:
            fmt=lambda cfg:f'{view}|{cfg}|{target}'
            for a,b in [('RAW','SIMPLE'),('SIMPLE','SIMPLE_W'),('SIMPLE','SIMPLE_29'),('SIMPLE_29','SIMPLE_29_W'),('SIMPLE_29','SIMPLE_29_T'),('SIMPLE_29_T','SIMPLE_29_T_RES'),('SIMPLE_29_T','SIMPLE_29_T_REP'),('SIMPLE_29_T','SIMPLE_29_T_RESP'),('SIMPLE_29_T_DUP','SIMPLE_29_T_RESP')]:
                comps.append(compare(rows,loss,fmt(a),fmt(b)))
        comps.append(compare(rows,loss,f'RED|SIMPLE|{target}',f'COMP|SIMPLE|{target}'))
    p=np.array(pred['COMP|SIMPLE|physical'])
    y=np.array([r['physical'] for r in rows])
    err=((p>=.5)!=y).astype(int)
    selected=np.array([qual(r) is not None and qual(r)<=cut for r in rows])
    indexes=sorted(range(len(rows)),key=lambda i:(-abs(p[i]-.5),rows[i]['world'],rows[i]['state']))[:int(selected.sum())]
    base=np.zeros(len(rows),bool);base[indexes]=True
    g=np.array([[err[(np.array([r['world']==w for r in rows]))&selected].sum(),sum(selected&np.array([r['world']==w for r in rows])),err[(np.array([r['world']==w for r in rows]))&base].sum(),sum(base&np.array([r['world']==w for r in rows]))] for w in sorted({r['world'] for r in rows})])
    reps=g[np.random.default_rng(94031999).integers(0,len(g),(2000,len(g)))].sum(1);ok=(reps[:,1]>0)&(reps[:,3]>0)
    ci=[float(v) for v in np.quantile(reps[ok,2]/reps[ok,3]-reps[ok,0]/reps[ok,1],[.025,.975])]
    qual_results={'cut':cut,'coverage':float(selected.mean()),'risk':float(err[selected].mean()),'confidence_risk':float(err[base].mean()),'gain_ci95':ci}
    qual_results['passes']=bool(qual_results['coverage']>=.6 and qual_results['confidence_risk']-qual_results['risk']>=.05 and ci[0]>0)
    for kind in ['w_res','w_rep']:
        q=np.array([r['measures']['C'][kind] for r in rows],float);e=np.array([r['measures']['C']['response_mae'] for r in rows])
        ok=np.isfinite(q);binary=e[ok]>.15
        qual_results[kind]={'rho_response_error':float(spearmanr(q[ok],e[ok]).statistic),'auc_response_error_gt_015':float(roc_auc_score(binary,q[ok])) if len(set(binary))>1 else None,'error_count':int(binary.sum()),'support':int(ok.sum())}
    aliases={};n=len(rows)//4
    for k,p in pred.items():
        if k.startswith(('Y|','RED|')):
            p=np.array(p); aliases[k]=float(np.max(np.abs(p[1::4]-p[2::4])))
    changes={k:0 for k in ('T_RES','T_REP','T_RESP')}
    nd=0;count=0
    for r in rows:
        for a in r['measures'].values():
            count+=1
            if a['T'] is None:nd+=1;continue
            for k in ('T_RES','T_REP','T_RESP'):
                vals=a[k] if isinstance(a[k],list) else [a[k]]
                changes[k]+=sum(np.sign(v)!=np.sign(a['T']) for v in vals if v is not None)
    return dict(metrics=metrics,comparisons=comps,C8=qual_results,alias_probability_max_diffs=aliases,alias_worlds=n,changes_of_sign=changes,nonestimable_T=nd,batteries=count,ND_by_field={k:sum(a['fields'][k] is None for r in rows for a in r['measures'].values()) for k in FIELDS})
def controls():
    u=np.repeat(LEVELS,16);s={'q':.125,'rep':.0625,'ref':2.0}
    x=2*u+np.repeat([0.,.125,-.25,.125,0.,.125,-.125],16)
    a=diagnostics(x,u,s); b=diagnostics(8*x+2,u,{k:v*8 for k,v in s.items()})
    assert all(abs(a[k]-b[k])<1e-12 for k in ('w_res','w_rep')) and np.max(np.abs(np.array(a['resp'])-b['resp']))<1e-12
    small=diagnostics(x,u,s);big=diagnostics(4*x,u,s)
    assert abs(small['w_res']/big['w_res']-4)<1e-12
    assert all((4-4)*math.log(112)*w==0 for w in [0.01,.2,1.,20.])
    return dict(unit_invariants=True,relative_resolution_same_instrument_different_amplitude=[small['w_res'],big['w_res']],D4_all_zero=True,reference_nonidentifiability={'unit_y_reference_2':a['resp'],'unit_y_reference_4':relative_response(x,u,4.).tolist()})
def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['preheld','held','replay']);args=p.parse_args()
    if args.stage=='preheld':
        dev=generate('dev');cal=generate('cal')
        models=fit_models(dev)
        joblib.dump(models,HERE/'models.joblib',compress=3)
        write('preheld.json',dict(dev=dev,cal=cal,cut=cal_cut(cal),cal_predictions=predict(cal,models),controls=controls()))
        files=['run.py','PROTOCOL_FR.md','preheld.json','models.joblib']
        write('PREHELD_SHA256.json',{f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in files})
        with zipfile.ZipFile(HERE/'S94_C_PREHELD.zip','w',zipfile.ZIP_DEFLATED) as z:
            for f in files+['PREHELD_SHA256.json']:z.write(HERE/f,f)
    else:
        hashes=json.loads((HERE/'PREHELD_SHA256.json').read_text());assert all(hashlib.sha256((HERE/k).read_bytes()).hexdigest()==v for k,v in hashes.items())
        pre=json.loads((HERE/'preheld.json').read_text());models=joblib.load(HERE/'models.joblib')
        if args.stage=='held':
            held=generate('held');pred=predict(held,models);write('held.json',held);write('predictions.json',pred);write('results.json',summarize(held,pred,pre['cut']))
        else:
            old=json.loads((HERE/'held.json').read_text());fresh=generate('held',4);assert js(fresh)==js(old[:len(fresh)])
            pred=predict(old,models);assert js(pred)==(HERE/'predictions.json').read_text()
            assert js(summarize(old,pred,pre['cut']))==(HERE/'results.json').read_text()
            write('replay.json',dict(held_worlds_raw_recomputed=4,raw_rows=len(fresh),raw_byte_equal=True,all_held_predictions_equal=True,all_summary_equal=True))
if __name__=='__main__':main()
