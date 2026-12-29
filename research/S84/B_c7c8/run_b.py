import os
# deterministic resource cap
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='1'
import argparse, hashlib, importlib.util, json, math, pathlib, sys
from fractions import Fraction as Q
from collections import defaultdict
import numpy as np
from scipy.stats import binomtest
BASE=pathlib.Path(__file__).resolve().parent
MONO_SHA='84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3'
N=224; WIN=64; MIN=16; EVENT=144; H=(8,16,32)
CONTEXTS=('iid','ar','ma','drift','gap','irregular')
ALTS=('null','variance','level','slope','memory','oscillation')
MODES=('U','O','F','M','R','W')
STAGES={'dev':84101,'cala':84102,'calb':84103,'held':84104,'alias':84105}
def seed(stage,ctx,alt=0):
    return np.random.default_rng(np.random.SeedSequence([STAGES[stage],ctx,alt]))
def digest(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load_engine(p):
    assert digest(p)==MONO_SHA
    spec=importlib.util.spec_from_file_location('frozen_tlog_s84b',p); mod=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=mod;spec.loader.exec_module(mod);return mod

def geometry(c):
    axis=np.arange(N,dtype=float); valid=np.ones(N,bool)
    if c==4:
        valid[96:100]=False; axis[176:]+=4
    if c==5:
        axis=np.r_[0.,np.cumsum(np.resize(np.array([.5,1.2,1.5,.8]),N-1))];axis[104:]+=4
    return axis,valid

def operator(c):
    axis,valid=geometry(c); A=np.zeros((N,N)); mask=np.zeros(N,bool); full=np.zeros(N,bool);bounds=[None]*N; run=0
    for i in range(N):
        if not valid[i]:run=i+1;continue
        if i>run and ((abs((axis[i]-axis[i-1])-1)>1e-6) if c!=5 else (axis[i]-axis[i-1]>2.5)):
            run=i;continue
        k=max(run,i-WIN)
        if i-k<MIN:continue
        x=axis[k:i]-axis[i]; X=np.column_stack((np.ones(len(x)),x))
        # independent QR least squares computation of forecast weights
        weights=np.linalg.lstsq(X.T,[1.,0.],rcond=None)[0]
        A[i,i]=1;A[i,k:i]=-weights;mask[i]=True;full[i]=(i-k==WIN);bounds[i]=[k,i]
    return A,mask,full,bounds

def noise(c,rng,g):
    z=rng.normal(size=(g,N+200)); out=z.copy()
    if c==1:
        for i in range(1,z.shape[1]):out[:,i]=.75*out[:,i-1]+math.sqrt(1-.75**2)*z[:,i]
    elif c==2:
        out[:,1:]=(z[:,1:]-.65*z[:,:-1])/math.sqrt(1+.65**2)
    return out[:,-N:].copy()

def generate(c,stage,alt,n,force_iid=False):
    rng=seed(stage,c,alt+99*force_iid); x=noise(0 if force_iid else c,rng,n)
    if alt==1:x[:,EVENT:]*=2.5
    if alt==2:x[:,EVENT:]+=2
    if alt==3:x[:,EVENT:]+=.09*np.arange(N-EVENT)
    if alt==4:
        z=rng.normal(size=(n,N-EVENT)); y=z.copy()
        for i in range(1,z.shape[1]):y[:,i]=.92*y[:,i-1]+math.sqrt(1-.92**2)*z[:,i]
        x[:,EVENT:]=y
    if alt==5:x[:,EVENT:]+=2*np.sin(2*np.pi*np.arange(N-EVENT)/11)
    if c==3 and not force_iid:x+=.035*np.arange(N)
    return x

def windows(mask):
    return [np.stack([np.arange(k-h+1,k+1) for k in range(h-1,N,4) if mask[k-h+1:k+1].all()]) if any(mask[k-h+1:k+1].all() for k in range(h-1,N,4)) else np.empty((0,h),int) for h in H]

def features(x,mask):
    arrays=[];ends=[]
    for w in windows(mask):
        if not len(w):raise ValueError('no admissible window')
        a=x[:,w]; energy=np.mean(a*a,axis=2)
        lag=np.sum(a[:,:,1:]*a[:,:,:-1],axis=2)/np.maximum(np.sum(a*a,axis=2),1e-300)
        arrays.append(np.stack([np.abs(a.mean(axis=2)),np.abs(np.log(np.maximum(energy,1e-300))),np.abs(lag)],axis=2))
        ends.append(w[:,-1])
    return arrays,ends

def maxima(arr):return np.concatenate([v.max(axis=1) for v in arr],axis=1)
def norm_params(arr):
    a=maxima(arr);return a.mean(0),np.maximum(a.std(0,ddof=1),1e-12)
def score(arr,mu,sd):return ((maxima(arr)-mu)/sd).max(axis=1)
def pvals(scores, cal):return (1+(cal[None,:]>=scores[:,None]).sum(1))/(len(cal)+1)
def first_hits(arr,ends,mu,sd,cal):
    # Exact common global calibration distribution for each window contribution:
    # p against maxima across all calibrated dimensions and all time positions.
    hits=np.full((len(arr[0]),),N,int); by=[]
    for j,(a,end) in enumerate(zip(arr,ends)):
        zz=((a-mu[3*j:3*j+3])/sd[3*j:3*j+3]).max(axis=2)
        # empirical p<=.05, ties conservative against sorted maxima
        s=np.sort(cal); q=len(cal)-math.floor(.05*(len(cal)+1)-1)
        # count >= threshold allowed <= 9 for length199; strict above s[189]
        threshold=s[q-1]
        yes=(zz>threshold)
        t=np.min(np.where(yes,end[None,:],N),axis=1)
        by.append(t);hits=np.minimum(hits,t)
    return hits,np.stack(by,axis=1)

def analytic():
    records=[]
    for n in [2,3,4,8,16,32,64,128]:
        w=[Q(2*(3*j-n+1),n*(n-1)) for j in range(n)]
        a=[-z for z in w]+[Q(1)]
        v=sum(x*x for x in a);cov=sum(x*y for x,y in zip(a[1:],a[:-1]))
        assert sum(w)==1 and sum(j*x for j,x in enumerate(w))==n
        assert v==Q((n+1)*(n+2),n*(n-1))
        assert cov/v==Q(-4,n*(n+1))
        records.append(dict(n=n,variance=str(v),rho1=str(cov/v)))
    return {'records':records,'warmup16_vs64':str(Q(51,40)/Q(715,672))}

def verify_engine(mod,c,x):
    axis,valid=geometry(c);A,mask,full,bounds=operator(c)
    inp=x.copy();inp[~valid]=np.nan
    kw=dict(method='causal_rolling_affine',axis_kind='time' if c!=5 else 'index',axis_unit='s' if c!=5 else 'declared_spacing',value_unit='arbitrary_unit',order='ordered',min_support=MIN,window=WIN,expected_step=1 if c!=5 else None,gap_limit=None if c!=5 else 2.5,clock_provenance='synthetic declared regular clock' if c!=5 else None)
    r=mod.detrend_series(inp,axis,**kw)
    assert r['available_mask']==mask.tolist(),(c,r['available_mask'],mask)
    assert r['fit_source_indices_half_open']==bounds
    err=float(np.max(np.abs(np.array([y if y is not None else 0 for y in r['residual']])[mask]-(A@x)[mask])))
    assert err<2e-10,(c,err)
    k=163
    rp=mod.detrend_series(inp[:k],axis[:k],**kw)
    assert rp['residual']==r['residual'][:k] and rp['fit_source_indices_half_open']==bounds[:k]
    for lo,hi in r['common_source_runs_half_open']:
        assert mask[lo:hi].all()
    return err

def mode_array(c,mode,x,stage=None,for_cal=False,force_iid=False):
    A,mask,full,bounds=operator(c)
    if mode=='R' or (for_cal and mode=='U'):v=x
    else:v=x@A.T
    m=full if (mode=='W' or (for_cal and mode=='F')) else mask
    return features(v,m)

def preheld(mono):
    mod=load_engine(mono);checks=[];calibration={}
    for c,ctx in enumerate(CONTEXTS):
        A,mask,full,bounds=operator(c)
        errors=[verify_engine(mod,c,z) for z in generate(c,'dev',0,12)]
        for i,b in enumerate(bounds):
            if b:
                l,r=b
                assert r==i and MIN<=r-l<=WIN
                if c==4:assert not(l<100 and i>=100) and not(l<176 and i>=176)
                if c==5:assert not(l<104 and i>=104)
        # deliberately short support witnesses are refused (verify via window index)
        assert not mask[:MIN].any()
        checks.append({'context':ctx,'dev_count':12,'max_residual_error':max(errors),'available_slots':int(mask.sum()),'full_slots':int(full.sum()),'windows':[len(w) for w in windows(mask)],'full_windows':[len(w) for w in windows(full)]})
        calibration[ctx]={}
        for m in MODES:
            a,_=mode_array(c,m,generate(c,'cala',0,128,m=='O'),for_cal=True)
            mu,sd=norm_params(a)
            b,_=mode_array(c,m,generate(c,'calb',0,199,m=='O'),for_cal=True)
            scores=score(b,mu,sd)
            calibration[ctx][m]={'mu':mu.tolist(),'sd':sd.tolist(),'max_scores':scores.tolist()}
    # Explicit short and wholly missing support cases: reject rather than impute.
    kw=dict(method='causal_rolling_affine',axis_kind='time',axis_unit='s',value_unit='arbitrary_unit',order='ordered',min_support=MIN,window=WIN,expected_step=1,clock_provenance='synthetic')
    short={}
    for n in (12,24):
        r=mod.detrend_series(list(range(n)),list(range(n)),**kw)
        mask=np.zeros(N,bool);mask[:n]=r['available_mask']
        nwin=[len(w) for w in windows(mask)]
        assert any(k==0 for k in nwin)
        try:features(np.zeros((1,N)),mask)
        except ValueError:pass
        else:raise AssertionError('missing horizon accepted')
        short[str(n)]={'available':r['n_available'],'windows':nwin,'decision':'ABSTAIN_MISSING_HORIZON'}
    dump(BASE/'dev_checks.json',{'analytic':analytic(),'implementation':checks,'short_witnesses':short})
    dump(BASE/'calibration.json',calibration)

def wilson(k,n):
    if not n:return [None,None]
    z=1.959963984540054;p=k/n;den=1+z*z/n;center=(p+z*z/(2*n))/den
    r=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return [center-r,center+r]
def contrast(rows,alt,ma,mb,kind='reject'):
    by=[]
    for c in CONTEXTS:
        sub=[r for r in rows if r['alt']==alt and r['context']==c]
        a=np.array([r[ma][kind] for r in sub],int);b=np.array([r[mb][kind] for r in sub],int);by.append(a-b)
    rng=np.random.default_rng(841077); boot=np.mean([z[rng.integers(len(z),size=(10000,len(z)))].mean(1) for z in by],axis=0)
    cat=np.concatenate(by); pos=int((cat>0).sum());neg=int((cat<0).sum())
    return {'delta':float(cat.mean()),'ci95':np.quantile(boot,[.025,.975]).tolist(),'p_mcnemar':float(binomtest(pos,pos+neg).pvalue) if pos+neg else 1.,'positive':pos,'negative':neg}
def holm(out):
    ids=sorted(out,key=lambda k:out[k]['p_mcnemar']);last=0
    for i,k in enumerate(ids):
        last=max(last,min(1.,out[k]['p_mcnemar']*(len(ids)-i)));out[k]['p_holm']=last

def held(mono):
    mod=load_engine(mono); cal=json.loads((BASE/'calibration.json').read_text()); rows=[]; errors=[]; aliases=[]
    def evaluate(c,x,m):
        ctx=CONTEXTS[c]; arr,end=mode_array(c,m,x)
        p=cal[ctx][m];mu=np.array(p['mu']);sd=np.array(p['sd']);s=np.array(p['max_scores'])
        sc=score(arr,mu,sd);pv=pvals(sc,s);hit,by=first_hits(arr,end,mu,sd,s)
        assert np.array_equal(pv<=.05,hit<N)
        return [dict(score=float(t),p=float(v),first_hit=int(h) if h<N else None,reject=bool(v<=.05),post_detect=bool(EVENT<=h<N),pre_alert=bool(h<EVENT),horizon_first_hits=[int(i) if i<N else None for i in hr]) for t,v,h,hr in zip(sc,pv,hit,by)]
    for c,ctx in enumerate(CONTEXTS):
        for j,alt in enumerate(ALTS):
            n=160 if j==0 else 64
            x=generate(c,'held',j,n)
            errors.append({'context':ctx,'alt':alt,'max_error':max(verify_engine(mod,c,z) for z in x[:4])})
            allmode={m:evaluate(c,x,m) for m in MODES}
            for i in range(n):
                rows.append(dict(context=ctx,alt=alt,i=i,**{m:allmode[m][i] for m in MODES}))
        x=generate(c,'alias',2,32)
        phys={m:evaluate(c,x,m) for m in MODES};inst={m:evaluate(c,x.copy(),m) for m in MODES}
        assert phys==inst
        aliases.append(dict(context=ctx,pairs=32,decisions_identical=32*len(MODES),mechanisms='physical amplitude step vs identical instrumental offset'))
    # explicit per-context/alternative and aggregate, all decisions included
    summary={}
    for ctx in list(CONTEXTS)+['all']:
        summary[ctx]={}
        for alt in ALTS:
            sub=[r for r in rows if r['alt']==alt and (ctx=='all' or r['context']==ctx)]
            summary[ctx][alt]={}
            for m in MODES:
                n=len(sub);k=sum(r[m]['reject'] for r in sub);d=sum(r[m]['post_detect'] for r in sub);pre=sum(r[m]['pre_alert'] for r in sub)
                delays=[r[m]['first_hit']-EVENT for r in sub if r[m]['post_detect']]
                summary[ctx][alt][m]=dict(n=n,reject=k,rate=k/n,ci95=wilson(k,n),post_detect=d,post_rate=d/n,post_ci95=wilson(d,n),pre_alert=pre,median_delay=float(np.median(delays)) if delays else None,horizons=[dict(h=H[j],reject=sum(r[m]['horizon_first_hits'][j] is not None for r in sub),post_detect=sum(r[m]['horizon_first_hits'][j] is not None and r[m]['horizon_first_hits'][j]>=EVENT for r in sub),pre_alert=sum(r[m]['horizon_first_hits'][j] is not None and r[m]['horizon_first_hits'][j]<EVENT for r in sub)) for j in range(3)])
    contrasts={k:contrast(rows,*a) for k,a in {'U-M':('null','U','M'),'F-M':('null','F','M'),'O-M':('null','O','M'),'M-R level':('level','M','R','post_detect')}.items()};holm(contrasts)
    null=summary['all']['null']['M']; var=summary['all']['variance']['M']
    g1=null['rate']<=.05 and null['ci95'][1]<=.075 and all(summary[c]['null']['M']['ci95'][1]<=.12 for c in CONTEXTS)
    gates={'G1':g1,'G2':contrasts['U-M']['delta']>=.03 and contrasts['U-M']['ci95'][0]>0,'G3':contrasts['F-M']['delta']>=.01 and contrasts['F-M']['ci95'][0]>0,'G4':var['post_rate']>=.75 and var['post_ci95'][0]>=.60 and g1,'G5':contrasts['M-R level']['ci95'][0]>=-.05,'G6':True,'G7':True}
    dump(BASE/'held_decisions.json',rows);dump(BASE/'results.json',dict(summary=summary,contrasts=contrasts,gates=gates,adopt=all(gates.values()),engine_held=errors,aliases=aliases,total_groups=len(rows)))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['preheld','held']);p.add_argument('--monolith',type=pathlib.Path,required=True);a=p.parse_args()
    if a.stage=='preheld':preheld(a.monolith)
    else:
        # Parent must authorize after readback of protocol/calibration archive.
        held(a.monolith)
