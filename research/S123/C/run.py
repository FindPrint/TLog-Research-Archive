"""S123-C frozen synthetic geometry and separate exact time-shell observables."""
import argparse, hashlib, importlib.util, itertools, json, math, sys
from fractions import Fraction
from pathlib import Path
import numpy as np
from scipy.spatial.distance import pdist

CORE_SHA='b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732'
SEED=12363001
DIMS=list(range(1,11)); FAMILIES=['cube','cuboid']; N=320; AMBIENT=12; BUDGET=160
METHODS=['native_twonn','native_lb','pca95','f3_twonn','f3_lb','direct_rank']
VIEWS=['raw','reverse_rows','translate','offset_2p30','offset_2p54','rotate','scale_2p16','projection','stride2','cap160','rotate_cap160']
TRUE_ISOMETRIES=['reverse_rows','translate','rotate','scale_2p16']
DEV_T=(8,16); HELD_T=(32,64)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(path):
    assert sha(path)==CORE_SHA
    spec=importlib.util.spec_from_file_location('tlog_s123_c',str(path)); m=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=m; spec.loader.exec_module(m); return m

def rotation():
    # Deterministic orthogonal mixing with active/inactive coordinates.
    r=np.eye(AMBIENT)
    for shift in (1,5,3):
        a=np.eye(AMBIENT)
        for i,j in [(i,(i+shift)%AMBIENT) for i in range(0,AMBIENT,2)]:
            a[i,i]=3/5; a[i,j]=4/5; a[j,i]=-4/5; a[j,j]=3/5
        r=r@a
    assert np.max(np.abs(r@r.T-np.eye(AMBIENT)))<1e-15
    return r

def retained(cloud,cap,seed):
    c=cloud.copy(); c[c==0.0]=0
    c=c[np.lexsort(c[:,::-1].T)]
    if len(c)>cap:
        idx=np.sort(np.random.Generator(np.random.PCG64(seed)).choice(len(c),size=cap,replace=False))
        c=c[idx]
    return c

def make_world(d,family,split,rep):
    seq=np.random.SeedSequence([SEED,d,FAMILIES.index(family),0 if split=='DEV' else 1,rep])
    rng=np.random.default_rng(seq); base=np.zeros((N,AMBIENT))
    widths=np.ones(d) if family=='cube' else np.geomspace(1.,1./64.,d)
    base[:,:d]=rng.uniform(-.5,.5,(N,d))*widths
    return base

def view(base,d,mode):
    p=base.copy(); cap=N; obs=d
    if mode=='reverse_rows': p=p[::-1]
    elif mode=='translate': p=p+3.25
    elif mode=='offset_2p30': p=p+2.0**30
    elif mode=='offset_2p54': p=p+2.0**54
    elif mode in ('rotate','rotate_cap160'):
        p=p@rotation()
        if mode=='rotate_cap160': cap=BUDGET
    elif mode=='scale_2p16': p=p*2.0**16
    elif mode=='projection':
        obs=max(1,d//2); p[:,obs:]=0
    elif mode=='stride2': p=p[::2]
    elif mode=='cap160': cap=BUDGET
    return p,cap,obs

def entry(m,name,value,status,**extra):
    return {'value':None if value is None else float(value),'status':str(status),**extra}

def measure(m,p,cap):
    n=len(p); r=retained(p,cap,SEED)
    f=m.s80_f3_cloud_detail(p,order='unordered',max_points=cap,seed=SEED,k=10,theiler=0)
    assert f['n_retained']==len(r) or f['n_retained']==0
    expected=hashlib.sha256(np.ascontiguousarray(r,dtype='<f8').tobytes(order='C')).hexdigest()
    if f['selected_multiset_sha256'] is not None: assert f['selected_multiset_sha256']==expected
    t=m.two_nn_points_detail(r); l=m.levina_bickel_cloud_detail(r,k=10); pc=m.s46_pca95_cloud_detail(r)
    # Direct numerical rank, no inference of original geometry on projection.
    rank=pc['rank_numerical']
    direct=entry(m,'rank',rank,'AVAILABLE_DESCRIPTIVE' if rank is not None else pc['status'])
    return {'native_twonn':entry(m,'t',t['value'],t['status']),
            'native_lb':entry(m,'l',l['value'],l['status']),
            'pca95':entry(m,'pca',pc['value'],pc['status']),
            'f3_twonn':entry(m,'ft',f['TwoNN']['value'],f['TwoNN']['status']),
            'f3_lb':entry(m,'fl',f['LevinaBickel']['value'],f['LevinaBickel']['status']),
            'direct_rank':direct}, expected, len(r), len(np.unique(r,axis=0)),dists_metric(r)
def dists_metric(p):
    # Diagnostic only, for first retained 24 canonical rows; no target leakage.
    s=np.std(p,axis=0); act=s>0
    if np.count_nonzero(act)==0: return None
    z=(p[:,act]-p[0:1,act])/s[act]
    return float(np.mean(pdist(z[:24])))

def geometry(m):
    checks={'isometry_distances':0,'collapse':0,'projection_rank':0,'unordered_reversal_exact':0,'same_retained':0}
    rows=[]
    for split,reps in [('DEV',3),('HELD',4)]:
        for d,family,rep in itertools.product(DIMS,FAMILIES,range(reps)):
            raw=make_world(d,family,split,rep)
            dp=pdist(raw[:24]); this={}
            for mode in VIEWS:
                p,cap,obs=view(raw,d,mode)
                if mode in ('translate','rotate','scale_2p16'):
                    z=p[:24]/(2.0**16 if mode=='scale_2p16' else 1.)
                    err=float(np.max(np.abs(dp-pdist(z)))); assert err<1e-12, (d,mode,err)
                    checks['isometry_distances']+=1
                elif mode=='offset_2p54':
                    assert len(np.unique(p,axis=0))==1; checks['collapse']+=1
                elif mode=='projection':
                    assert np.linalg.matrix_rank(p-p[0:1])==obs; checks['projection_rank']+=1
                fields,h,n,unique,metric=measure(m,p,cap)
                checks['same_retained']+=1
                if mode=='reverse_rows':
                    assert h==this['raw']['retained_sha256']
                    for name in ['f3_twonn','f3_lb']:
                        assert fields[name]==this['raw']['fields'][name], (d,family,name)
                        checks['unordered_reversal_exact']+=1
                row={'split':split,'d':d,'family':family,'rep':rep,'view':mode,'d_observed':obs,
                     'n_input':len(p),'n_retained':n,'unique_retained':unique,
                     'retained_sha256':h,'canonical_metric_distance_mean24':metric,
                     'fields':fields}
                this[mode]=row; rows.append(row)
    return rows,checks

def avg(a): return float(np.mean(a)) if len(a) else None
def fitcal(rows):
    out={}
    for name in METHODS:
        x=[]; y=[]
        for r in rows:
            v=r['fields'][name]['value']
            if r['split']=='DEV' and r['view']=='raw' and v is not None: x.append(v); y.append(r['d'])
        if len(x)<2 or np.ptp(x)==0: out[name]={'status':'NOT_ESTIMABLE','n':len(x)}; continue
        a,b=np.linalg.lstsq(np.column_stack((np.ones(len(x)),x)),np.array(y),rcond=None)[0]
        out[name]={'status':'FIT_DEV_RAW_ONLY','a':float(a),'b':float(b),'n':len(x)}
    return out

def geo_summary(rows,cal):
    out={}
    held=[r for r in rows if r['split']=='HELD']
    raw={(r['d'],r['family'],r['rep']):r for r in held if r['view']=='raw'}
    for mode in VIEWS:
        sel=[r for r in held if r['view']==mode]; dest={}
        for name in METHODS:
            e=[]; ec=[]; eorig=[]; delta=[]; flips=0; raw_abs=[]
            for r in sel:
                v=r['fields'][name]['value']; rb=raw[(r['d'],r['family'],r['rep'])]['fields'][name]['value']
                if v is None: continue
                e.append(abs(v-r['d_observed'])); eorig.append(abs(v-r['d']))
                c=cal[name]
                if c['status']=='FIT_DEV_RAW_ONLY': ec.append(abs(c['a']+c['b']*v-r['d_observed']))
                if rb is not None:
                    delta.append(abs(v-rb)); flips+=int(np.sign(v-4)!=np.sign(rb-4)); raw_abs.append(abs(rb-r['d']))
            med=float(np.median(delta)) if delta else None
            avail=len(e)/len(sel); pair_avail=len(delta)/len(sel)
            pass_gate=bool(mode in TRUE_ISOMETRIES and delta and med<=.05 and np.mean(np.array(delta)<=.15)>=.9 and pair_avail>=.9)
            dest[name]={'n':len(sel),'available':len(e),'joint_available':len(delta),'mae_observed':avg(e),
                        'mae_underlying':avg(eorig),'cal_mae_observed':avg(ec),
                        'median_abs_delta':med,'max_abs_delta':max(delta) if delta else None,
                        'fraction_delta_le_015':avg([d<=.15 for d in delta]),'sign4_flips':flips,
                        'engineering_invariance_gate':pass_gate if mode in TRUE_ISOMETRIES else None}
        out[mode]=dest
    return out
def physical():
    rows=[]
    # Exact 1-dimensional lazy-walk return; product independence across coordinates.
    P={t:Fraction(math.comb(2*t,t),1<<(2*t)) for t in range(1,4*max(HELD_T)+1)}
    for d,q,T in itertools.product(DIMS,(0,1,2),DEV_T+HELD_T):
        a=sum((t**q*P[t]**d for t in range(T,2*T)),Fraction(0))
        b=sum((t**q*P[t]**d for t in range(2*T,4*T)),Fraction(0))
        h=math.log2(float(b/a))
        direct=-2*math.log2(float(P[2*T]**d / P[T]**d))
        rows.append({'d':d,'q':q,'T':T,'split':'DEV' if T in DEV_T else 'HELD',
                     'h':h,'q_shell1_exact_sha256':hashlib.sha256(str(a).encode()).hexdigest(),
                     'q_shell2_exact_sha256':hashlib.sha256(str(b).encode()).hexdigest(),
                     'd_return_lag':direct})
    return rows
def phy_summary(rows,geo,cal):
    refs=list(range(1,11)); out={}
    for split in ['DEV','HELD']:
        s=[r for r in rows if r['split']==split]; out[split]={}
        for q in [None,0,1,2]:
            z=s if q is None else [r for r in s if r['q']==q]
            loss={str(R):avg([abs((R-r['d'])/2-r['h']) for r in z]) for R in refs}
            out[split][str(q)]={'ref_mae':loss,'best_ref':min(loss,key=lambda k:loss[k])}
    choices={k:v['best_ref'] for k,v in out['DEV'].items()}
    out['dev_choices']=choices
    out['held_dev_choice_mae']={k:out['HELD'][k]['ref_mae'][v] for k,v in choices.items()}
    hrows=[r for r in rows if r['split']=='HELD']
    # Cross-product of independent synthetic geometry acquisitions and time shells.
    g=[r for r in geo if r['split']=='HELD' and r['view'] in ('raw','projection')]
    mapy={(r['d'],r['q'],r['T']):r for r in hrows}
    scores={}
    for mode in ('raw','projection'):
        gg=[r for r in g if r['view']==mode]
        for name in METHODS+['known_observed_dim','known_intrinsic_dim','direct_return_lag']:
            err=[]; errcal=[]; err_intrinsic=[]
            for r in gg:
                for q,T in itertools.product((0,1,2),HELD_T):
                    ref=2*(q+1); z=mapy[(r['d_observed'],q,T)]; zintr=mapy[(r['d'],q,T)]
                    if name=='known_observed_dim': v=r['d_observed']
                    elif name=='known_intrinsic_dim': v=r['d']
                    elif name=='direct_return_lag': v=z['d_return_lag']
                    else: v=r['fields'][name]['value']
                    if v is None:continue
                    px=(ref-v)/2; err.append(abs(px-z['h'])); err_intrinsic.append(abs(px-zintr['h']))
                    if name in cal and cal[name]['status']=='FIT_DEV_RAW_ONLY':
                        c=cal[name]['a']+cal[name]['b']*v; errcal.append(abs((ref-c)/2-z['h']))
            scores[mode+':'+name]={'n':len(err),'mae_observed_shell':avg(err),'mae_latent_shell':avg(err_intrinsic),
                                  'cal_mae_observed_shell':avg(errcal)}
    out['geometry_to_shell']=scores
    # Demonstrate count changes alter formal exposure but not independent clock.
    out['count_scale_witness']=[{'d':d,'q':1,'n_obs':n,'T':64,'h_clock':mapy[d,1,64]['h'],
                                 'T_log_count_reference4':(d-4)*math.log(n)}
                                for d,n in itertools.product((2,4,6),(160,320,640))]
    return out
def main():
    p=argparse.ArgumentParser(); p.add_argument('--core',required=True);p.add_argument('--output',required=True); args=p.parse_args()
    m=load(args.core); rows,checks=geometry(m); cal=fitcal(rows); ph=physical()
    result={'core_sha256':CORE_SHA,'protocol_sha256':sha(Path(__file__).parent/'protocol.md'),
            'geometry_rows':rows,'geometry_checks':checks,'calibration':cal,'geometry_summary':geo_summary(rows,cal),
            'physical_rows':ph,'physical_summary':phy_summary(ph,rows,cal),
            'scope':'synthetic finite geometry; exact independent random-walk shell; given measurement model, not universal result'}
    Path(args.output).write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n')
    print(len(rows),len(ph),checks)
if __name__=='__main__': main()
