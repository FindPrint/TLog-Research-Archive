"""S95-B: quantization bound, observed resolution and response accuracy.
Synthetic grouped benchmark; no physical classification or modified TLog formula.
"""
import argparse, hashlib, importlib.util, json, math, os, sys, zipfile
from pathlib import Path
import numpy as np
from scipy.stats import rankdata
from sklearn.metrics import roc_auc_score
HERE=Path(__file__).resolve().parent
SHA='38fe9c94a17772270d29a05120bf5115a256ea5e98e2983203de7940bb443ba2'
MON=Path(os.environ.get('TLOG_MONOLITH', str(HERE.parent/'TLog_V3_4_1_Universel_Candidate.py')))
assert hashlib.sha256(MON.read_bytes()).hexdigest()==SHA
spec=importlib.util.spec_from_file_location('tlog_s95b',MON)
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
PART={'dev':(32,95021101),'cal':(48,95021102),'held':(96,95021103)}
HS=(.25,.5,1.)
CONDS=('ROUND','NOISE','GAIN','DRIFT','CLIP')
SCORES=('BOUND','Q_IQR','Q','INV_IQR','REP_REF','REP_IQR','EMP_SE','Q_REF')
COVER=.60
TOL=.15
N=96
REPEATS=16
BOOT=2000
def js(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n'
def write(name,x): (HERE/name).write_text(js(x))
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def unbox(v):
    if v is None:return None
    if isinstance(v,(np.integer,np.floating)):v=v.item()
    if isinstance(v,float) and not math.isfinite(v):return None
    return v
def pos_div(a,b):return float(a/b) if b>0 and np.isfinite(a/b) else None
def resp(y,u,h,ref):return float((np.median(y[u==h])-np.median(y[u==-h]))/(2*h*ref))
def quant(y,q):return q*np.rint(y/q)
def response(u,a,fam):
    if fam=='cubic':return u+a*u**3
    if fam=='tanh':return np.tanh((1+a)*u)
    if fam=='arctan':return np.arctan((1+a)*u)
    if fam=='abs_power':return u+a*u*np.abs(u)
    raise ValueError(fam)
def world(rng,part,i):
    fam=(('cubic','tanh') if part!='held' else ('arctan','abs_power'))[i%2]
    ref=float(np.exp(rng.uniform(-2,2)))
    amp=float(np.exp(rng.uniform(-1.1,1.1)))
    offset=float(rng.uniform(-4,4)*ref)
    strength=float(rng.uniform(.2,.8))
    q=float(ref*rng.choice([.025,.075,.15,.35] if part!='held' else [.035,.11,.22,.48]))
    dt=float(rng.choice([.125,.5,2.] if part!='held' else [.2,.8,3.]))
    u=np.repeat(np.array([-1.,-.5,-.25,.25,.5,1.]),REPEATS)
    # Explicit randomly permuted acquisition order, same realized slots in all conditions.
    u=u[rng.permutation(N)]
    t=dt*np.arange(N)
    latent=offset+ref*amp*response(u,strength,fam)
    intrinsic=latent+ref*float(rng.uniform(.015,.08))*rng.normal(size=N)
    sig=float(rng.uniform(.01,.12))*ref
    add=sig*rng.normal(size=N)
    gain=float(rng.choice([.65,.80,1.20,1.35]))
    drift=float(rng.choice([-1,1])*rng.uniform(.35,1.5)*ref)
    clip=float(rng.uniform(.25,.9)*ref)
    calib=offset+ref*np.array([-.3,0,.3])[:,None]+sig*rng.normal(size=(3,REPEATS))
    rows=[]
    for cond in CONDS:
        # Rounding-only case uses measured finite sample truth (intrinsic) before ADC.
        # Noise, gain, drift, clipping are EXCLUSIVE distortions to isolate effects.
        analog={'ROUND':intrinsic,'NOISE':intrinsic+add,
            'GAIN':offset+gain*(intrinsic-offset),
            'DRIFT':intrinsic+drift*t/(dt*(N-1)),
            'CLIP':np.clip(intrinsic,offset-clip,offset+clip)}[cond]
        calanalog={'ROUND':calib*0+offset+ref*np.array([-.3,0,.3])[:,None],
            'NOISE':calib, 'GAIN':offset+gain*(calib-offset),
            'DRIFT':calib, 'CLIP':np.clip(calib,offset-clip,offset+clip)}[cond]
        y=quant(analog,q)
        repeat=float(np.sqrt(np.mean(np.var(quant(calanalog,q),axis=1,ddof=1))))
        iqr=float(np.quantile(y,.75)-np.quantile(y,.25))
        fields={k:unbox(v) for k,v in m.f3_compute_29_estimators(y).items()}
        assert len(fields)==29
        result=[]
        for h in HS:
            obs=resp(y,u,h,ref)
            before=resp(analog,u,h,ref)
            finite=resp(intrinsic,u,h,ref)
            pop=resp(latent,u,h,ref)
            bound=q/(2*h*ref)
            assert abs(obs-before)<=bound+1e-12*max(1.,abs(obs),abs(before)), (cond,h)
            # Distribution-free sample-dispersion heuristic for standard error of difference of means.
            # Not a certified error bound for median; kept as a comparator.
            emp=float(np.sqrt((np.var(y[u==h],ddof=1)+np.var(y[u==-h],ddof=1))/REPEATS)/(2*h*ref))
            scores={'BOUND':bound,'Q_IQR':pos_div(q,iqr),'Q':q,'INV_IQR':pos_div(1,iqr),'REP_REF':repeat/ref,
                    'REP_IQR':pos_div(repeat,iqr),'EMP_SE':emp,'Q_REF':q/ref}
            result.append(dict(h=h,observed=obs,analog=before,finite_truth=finite,population_truth=pop,
                rounding_error=abs(obs-before),sample_error=abs(obs-finite),population_error=abs(obs-pop),
                scores=scores,known_round_only=cond=='ROUND'))
        rows.append(dict(part=part,world=i,family=fam,condition=cond,ref=ref,amp=amp,offset=offset,q=q,dt=dt,
            shape=strength,gain=gain,drift=drift,clip=clip,repeat=repeat,iqr=iqr,u=u.tolist(),time=t.tolist(),
            latent=latent.tolist(),intrinsic=intrinsic.tolist(),analog=analog.tolist(),observed=y.tolist(),
            calibration_quantized=quant(calanalog,q).tolist(),fields=fields,responses=result))
    return rows
def generate(part,n=None):
    size,seed=PART[part];rng=np.random.default_rng(seed);rows=[]
    for i in range(size if n is None else n):
        rows.extend(world(rng,part,i))
        if (i+1)%8==0:print(part,i+1,flush=True)
    return rows
def flat(rows,cond=None,hs=None):
    return [(r,a) for r in rows if cond is None or r['condition']==cond
            for a in r['responses'] if hs is None or a['h']==hs]
def rankkey(p,score):
    r,a=p
    v=a['scores'][score]
    # SHA tie-break fixed before outcomes, independent of error; not a new observation.
    key=hashlib.sha256(f"{r['part']}:{r['world']}:{r['condition']}:{a['h']}".encode()).hexdigest()
    return (float('inf') if v is None else v,key)
def select_match(pairs,score,coverage=COVER):
    k=int(math.floor(coverage*len(pairs)))
    ordered=sorted(range(len(pairs)),key=lambda i:rankkey(pairs[i],score))
    return np.array([i in set(ordered[:k]) and pairs[i][1]['scores'][score] is not None for i in range(len(pairs))])
def cal_cut(rows):
    # Freeze threshold independently of observed errors, using ROUND only. Evaluate all distortions untuned.
    pairs=flat(rows,'ROUND')
    cuts={}
    for s in SCORES:
        vals=sorted(a['scores'][s] for _,a in pairs if a['scores'][s] is not None)
        cuts[s]=float(vals[max(0,int(math.floor(COVER*len(pairs)))-1)])
    return cuts
def cut_mask(pairs,s,cut):return np.array([a['scores'][s] is not None and a['scores'][s]<=cut for _,a in pairs])
def auc(pairs,s,target):
    yy=[a[target]>TOL for _,a in pairs if a['scores'][s] is not None]
    xx=[a['scores'][s] for _,a in pairs if a['scores'][s] is not None]
    return None if len(set(yy))<2 else float(roc_auc_score(yy,xx))
def assess(pairs,mask,target):
    errors=np.array([a[target] for _,a in pairs])
    accepted=int(sum(mask));fail=int(sum((errors>TOL)&mask))
    return dict(total=len(pairs),accepted=accepted,coverage=accepted/len(pairs),fail=fail,
        risk=None if accepted==0 else fail/accepted,mae=None if accepted==0 else float(errors[mask].mean()))
def paired_bootstrap(pairs,left,right,target):
    # cluster resample independent worlds; compute risk at realized (possibly different) masks.
    worlds=sorted(set(r['world'] for r,a in pairs))
    by={w:np.array([i for i,(r,a) in enumerate(pairs) if r['world']==w]) for w in worlds}
    y=np.array([a[target]>TOL for r,a in pairs])
    a=np.array([[sum(left[ix]),sum(y[ix]&left[ix]),sum(right[ix]),sum(y[ix]&right[ix])] for ix in by.values()])
    rng=np.random.default_rng(95021104);draw=a[rng.integers(0,len(worlds),size=(BOOT,len(worlds)))].sum(axis=1)
    good=(draw[:,0]>0)&(draw[:,2]>0);d=draw[good,3]/draw[good,2]-draw[good,1]/draw[good,0]
    return None if not len(d) else [float(v) for v in np.quantile(d,[.005,.995])]
def exact_controls():
    u=np.array([-2.,-1.,0.,1.,2.]);y1=quant(u,1);y2=quant(.8*u,1)
    assert np.array_equal(y1,y2)
    rng=np.random.default_rng(95021105);max_excess=-math.inf;max_affine=0.
    for _ in range(4096):
        h=float(np.exp(rng.uniform(-2,2)));r=float(np.exp(rng.uniform(-2,2)));q=float(np.exp(rng.uniform(-4,2)))
        n=int(rng.integers(1,20));u2=np.repeat([-h,h],n);x=rng.normal(size=2*n)
        y=quant(x,q)
        delta=abs(resp(y,u2,h,r)-resp(x,u2,h,r));bound=q/(2*h*r)
        max_excess=max(max_excess,delta-bound);assert delta<=bound+1e-12
        a=float(np.exp(rng.uniform(-4,4)));b=float(rng.uniform(-2,2))
        max_affine=max(max_affine,abs(resp(a*y+b,u2,h,a*r)-resp(y,u2,h,r)))
        assert abs(q/(2*h*r)-a*q/(2*h*a*r))<=1e-12*max(1,bound)
    return dict(alias=dict(u=u.tolist(),observed=y1.tolist(),latent_slopes=[1,.8],errors=[0,.2],q_iqr=.5),
        bound_random_checks=4096,max_bound_excess=max_excess,max_response_affine_error=max_affine)
def summarize(rows,cuts):
    out={'controls':exact_controls(),'cuts_CAL':cuts,'targets':{},'bound_checks':{},'support':{}}
    for cond in CONDS:
        p=flat(rows,cond)
        b=np.array([a['scores']['BOUND'] for r,a in p]);rr=np.array([a['rounding_error'] for r,a in p])
        finite=np.array([a['sample_error'] for r,a in p]);pop=np.array([a['population_error'] for r,a in p])
        out['bound_checks'][cond]={'n':len(p),'rounding_only_violations':int(sum(rr>b+1e-12)),
            'finite_truth_violations':int(sum(finite>b+1e-12)), 'population_truth_violations':int(sum(pop>b+1e-12)),
            'declared_gate_eligible':cond=='ROUND'}
        out['support'][cond]={k:sum(r['fields'][k] is not None for r in rows if r['condition']==cond) for k in m.f3_ESTIMATOR_CLASSES_29}
    for target in ('sample_error','population_error'):
        tables={}
        for cond in CONDS:
            p=flat(rows,cond);fixed={};matched={};permasks={}
            for s in SCORES:
                mf=cut_mask(p,s,cuts[s]);mm=select_match(p,s);permasks[s]=mm
                fixed[s]=dict(**assess(p,mf,target),auc=auc(p,s,target))
                matched[s]=assess(p,mm,target)
            for s in SCORES:
                if s!='BOUND':matched[s]['risk_difference_minus_BOUND_IC99']=paired_bootstrap(p,permasks['BOUND'],permasks[s],target)
            bound_gate=np.array([a['scores']['BOUND']<=TOL for r,a in p])
            tables[cond]=dict(all=assess(p,np.ones(len(p),dtype=bool),target),
              fixed=fixed,matched=matched,declared_bound_only=assess(p,bound_gate if cond=='ROUND' else np.zeros(len(p),dtype=bool),target),
              hidden_bound_assumption=assess(p,bound_gate,target),
              by_h={str(h):{s:assess(flat(rows,cond,h),cut_mask(flat(rows,cond,h),s,cuts[s]),target) for s in SCORES} for h in HS})
        out['targets'][target]=tables
    t=out['targets']['sample_error']['ROUND'];f=t['fixed']['BOUND'];m=t['matched']
    out['gates']={'G1_math_rounding_contribution':all(v['rounding_only_violations']==0 for v in out['bound_checks'].values()),
        'G2_finite_truth_round_only':out['bound_checks']['ROUND']['finite_truth_violations']==0,
        'G3_frozen_bound_coverage_risk':bool(f['coverage']>=.60 and f['risk'] is not None and f['risk']<=.10),
        'G4_matched_bound_beats_Q_IQR':bool(m['Q_IQR']['risk'] is not None and m['BOUND']['risk'] is not None and m['Q_IQR']['risk']-m['BOUND']['risk']>=.02 and m['Q_IQR']['risk_difference_minus_BOUND_IC99'][0]>0),
        'G5_no_certification_nonround':all(out['targets']['sample_error'][c]['declared_bound_only']['accepted']==0 for c in CONDS if c!='ROUND')}
    return out
def zip_preheld():
    names=['run.py','PROTOCOL_FR.md','ENVIRONMENT.json','dev.json','cal.json','cuts.json','controls.json']
    manifest=''.join(f"{sha(HERE/p)}  {p}\n" for p in names);(HERE/'PREHELD_SHA256SUMS').write_text(manifest)
    with zipfile.ZipFile(HERE/'S95_B_PREHELD.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in names+['PREHELD_SHA256SUMS']:z.write(HERE/p,p)
    write('PREHELD_SHA256.json',{p:sha(HERE/p) for p in names})
def verify_preheld():
    for p,d in json.loads((HERE/'PREHELD_SHA256.json').read_text()).items():assert sha(HERE/p)==d,p
def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['preheld','held','replay']);a=p.parse_args()
    if a.stage=='preheld':
        write('dev.json',generate('dev'));cal=generate('cal');write('cal.json',cal)
        write('cuts.json',cal_cut(cal));write('controls.json',exact_controls());zip_preheld()
    else:
        verify_preheld();cuts=json.loads((HERE/'cuts.json').read_text())
        if a.stage=='held':
            assert not (HERE/'held.json').exists(), 'HELD already exists'
            rows=generate('held');write('held.json',rows);write('results.json',summarize(rows,cuts))
        else:
            rows=json.loads((HERE/'held.json').read_text());fresh=generate('held',4)
            assert js(fresh)==js(rows[:4*len(CONDS)])
            summary=summarize(rows,cuts);assert js(summary)==(HERE/'results.json').read_text()
            write('replay.json',{'held_worlds_recomputed':4,'batteries':4*len(CONDS),'all_scores_summary_exact':True,'held_prefix_exact':True,
                'held_sha256':sha(HERE/'held.json'),'results_sha256':sha(HERE/'results.json')})
if __name__=='__main__':main()
