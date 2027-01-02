"""S119-E independent geometric/transport/return calculations and frozen reference duel."""
from __future__ import annotations
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
from scipy.special import i0e
from scipy.optimize import nnls

SCALES=np.array([32,128,512,2048,8192],dtype=np.int64)
RADIUS=(2,4,8,16)
REFS=(2,3,4,5,6)
RATE={**{f'D{d}':np.full(d,1/d) for d in range(1,7)},'D5_aniso':np.array([.2495]*4+[.002]),'D5_projection3':np.full(3,.2),'D5_cadence4':np.full(5,.2)}
PHYS_D={k:len(v) if k!='D5_projection3' else 5 for k,v in RATE.items()}
OBS_D={k:len(v) for k,v in RATE.items()}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,o):p.write_text(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+'\n')
def lattice_ball_count(d,r):
    c=np.bincount(np.arange(-r,r+1,dtype=np.int64)**2,minlength=r*r+1).astype(np.int64)
    z=np.zeros(r*r+1,dtype=np.int64);z[0]=1
    for _ in range(d):z=np.convolve(z,c)[:r*r+1]
    return int(z.sum())
def return_probability(rates,t):
    t=np.asarray(t,float)
    return np.prod(i0e(t[...,None]*rates),axis=-1)
def exact_expectation(rates,step=1):
    out=[]
    for end in SCALES:
        n=int(end)//step
        j=np.arange(n+1)
        s=float(return_probability(rates,2*step*j).sum())
        t=np.arange(2*n+1);w=np.minimum(t+1,2*n-t+1)
        overlap=float(np.dot(w,return_probability(rates,step*t)))
        out.append((s,overlap))
    return np.array(out)
def estimate(x):
    assert x.ndim==4 and x.shape[0]==16 and x.shape[2:]==(5,2)
    good=(x>=0).all(axis=(2,3));block=[]
    for g,a in zip(good,x):
        if np.any(g):block.append(a[g].mean(axis=0))
    bm=np.array(block);assert len(bm)==16
    # All pair groups have equal size unless explicitly refused. No uneven group reweighting hidden.
    mu=x[good].mean(axis=0)
    se=bm.std(axis=0,ddof=1)/np.sqrt(len(bm))
    return mu,se,int(good.sum()),int(good.size-good.sum()),bm
def basis(alpha,scales=SCALES):
    u=np.log(scales/32.)
    return u if alpha==0. else np.expm1(alpha*u)/alpha
def evaluate(ydev,yheld,alpha):
    g=basis(alpha);matrix=np.column_stack((np.ones(len(g)),g))
    fit,_=nnls(matrix[:3],ydev[:3])
    pred=matrix@fit
    err=np.log(np.maximum(pred[3:],np.finfo(float).tiny))-np.log(yheld[3:])
    return {'alpha':float(alpha),'a':float(fit[0]),'b':float(fit[1]),'predictions_at_all_scales':pred.tolist(),
      'DEV_raw_SSE':float(np.sum((pred[:3]-ydev[:3])**2)),'HELD_log_MAE':float(np.mean(abs(err))),
      'HELD_log_errors':err.tolist()}
def constant(ydev,yheld):
    pred=np.full(5,np.mean(ydev[:3]));err=np.log(pred[3:])-np.log(yheld[3:])
    return {'predictions_at_all_scales':pred.tolist(),'DEV_raw_SSE':float(np.sum((pred[:3]-ydev[:3])**2)),
            'HELD_log_MAE':float(np.mean(abs(err))),'HELD_log_errors':err.tolist()}
def geometry():
    out={}
    for d in range(1,7):
        v=np.array([lattice_ball_count(d,r) for r in RADIUS],np.int64)
        out[str(d)]={'radii':list(RADIUS),'exact_volume':v.tolist(),'local_volume_dimension':(np.diff(np.log(v))/np.diff(np.log(RADIUS))).tolist()}
    # Independent exact checks at small radii by explicit integer enumeration.
    import itertools
    checks=0
    for d in range(1,5):
        for r in (1,2,3):
            brute=sum(sum(x*x for x in p)<=r*r for p in itertools.product(range(-r,r+1),repeat=d))
            assert brute==lattice_ball_count(d,r);checks+=1
    return out,checks
def main():
    p=argparse.ArgumentParser();p.add_argument('pairs',type=Path);p.add_argument('transport',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--private',type=Path,required=True);a=p.parse_args()
    z=np.load(a.pairs,allow_pickle=False);t=np.load(a.transport,allow_pickle=False);geo,checks=geometry()
    out={};detail={};ranks={}
    for name,rates in RATE.items():
        d=PHYS_D[name];obsd=OBS_D[name];step=4 if name=='D5_cadence4' else 1
        ep=t[f'endpoint_{name}'];sq=np.sum(ep.astype(float)**2,axis=2)
        msd=sq.mean(axis=1);se_msd=sq.std(axis=1,ddof=1)/np.sqrt(sq.shape[1]);alpha=np.polyfit(np.log(SCALES),np.log(msd),1)[0]
        ds=-2*np.diff(np.log(return_probability(rates,SCALES)))/np.diff(np.log(SCALES))
        ds_dev=float(-2*(np.log(return_probability(rates,SCALES[2]))-np.log(return_probability(rates,SCALES[0])))/np.log(SCALES[2]/SCALES[0]))
        exp=exact_expectation(rates,step)
        D={}
        for split in ('DEV','HELD'):
            x=z[f'{name}_{split}'];m,se,n,ref,bm=estimate(x)
            # Structural monotonicity in nested physical endpoints, direct collision counts.
            good=(x>=0).all(axis=(2,3));assert np.all(np.diff(x[good],axis=1)>=0)
            assert np.all(x[good,:,1]>=x[good,:,0]);checks+=2
            zs=np.divide(m-exp,se,out=np.full_like(m,np.nan),where=se>0)
            D[split]={'n_pairs':n,'n_refused':ref,'mean':m.tolist(),'block_SE':se.tolist(),
                      'mean_minus_analytic_expectation':(m-exp).tolist(),'standardized_deviation':[[float(q) if np.isfinite(q) else None for q in p] for p in zs]}
            detail[f'{name}:{split}']={'block_means':bm.tolist()}
        ydev=np.array(D['DEV']['mean']);yheld=np.array(D['HELD']['mean'])
        models={}
        for j,obs in enumerate(('S_sync','O_async')):
            v=ydev[:,j];w=yheld[:,j]
            candidates={'constant':constant(v,w)}
            free=[evaluate(v,w,float(round(q,1))) for q in np.linspace(-2.,2.,41)]
            candidates['free_power_DEV_grid']=min(free,key=lambda s:(s['DEV_raw_SSE'],s['alpha']))
            for label,dim in [('declared_spatial',float(d)),('observed_spatial',float(obsd)),('independent_spectral_DEV',ds_dev)]:
                candidates[label]={f'R{r}':evaluate(v,w,(r-dim)/2) for r in REFS}
            candidates['analytic_kernel_log_MAE']=float(np.mean(abs(np.log(exp[3:,j])-np.log(w[3:]))))
            models[obs]=candidates
        out[name]={'declared_D':d,'observed_D':obsd,'sample_cadence':step,'physical_endpoints':SCALES.tolist(),'sample_counts_including_origin':(SCALES//step+1).tolist(),
                   'MSD_independent':msd.tolist(),'MSD_SE':se_msd.tolist(),'MSD_exact':(SCALES*sum(rates)).tolist(),'MSD_exponent':float(alpha),'transport_z_estimate':float(2/alpha),
                   'return_probability_exact':return_probability(rates,SCALES).tolist(),'spectral_dimension_local':ds.tolist(),'spectral_dimension_DEV_32to512':ds_dev,
                   'analytic_expected_S_and_O':exp.tolist(),'direct_pair_counts':D,'frozen_reference_models':models}
    # Reference ranking across exactly the isotropic six conditions, not tuned by selecting favorable dimensions.
    for obs in ('S_sync','O_async'):
        for label in ('declared_spatial','observed_spatial','independent_spectral_DEV'):
            ranks[f'{obs}:{label}']={f'R{r}':float(np.mean([out[f'D{d}']['frozen_reference_models'][obs][label][f'R{r}']['HELD_log_MAE'] for d in range(1,7)])) for r in REFS}
        ranks[f'{obs}:baselines']={k:float(np.mean([out[f'D{d}']['frozen_reference_models'][obs][k]['HELD_log_MAE'] if isinstance(out[f'D{d}']['frozen_reference_models'][obs][k],dict) else out[f'D{d}']['frozen_reference_models'][obs][k] for d in range(1,7)])) for k in ('constant','free_power_DEV_grid','analytic_kernel_log_MAE')}
    # Same physical paths: verify projection/cadence inequalities across every valid pair/scale/observable.
    pairing={}
    for split in ('DEV','HELD'):
        b=z[f'D5_{split}'];qq=z[f'D5_projection3_{split}'];c=z[f'D5_cadence4_{split}']
        valid=(b>=0).all(axis=(2,3))
        assert np.array_equal(valid,(qq>=0).all(axis=(2,3))) and np.array_equal(valid,(c>=0).all(axis=(2,3)));checks+=2
        assert np.all(qq[valid]>=b[valid]) and np.all(c[valid]<=b[valid]);checks+=2
        pairing[split]={'paired_pairs':int(valid.sum()),'projection_strictly_increases':np.sum(qq[valid]>b[valid],axis=0).tolist(),'cadence_strictly_decreases':np.sum(c[valid]<b[valid],axis=0).tolist()}
    write(a.private,detail)
    write(a.out,{'pair_sha256':sha(a.pairs),'transport_sha256':sha(a.transport),'geometric_ball_count':geo,'conditions':out,'isotropic_reference_duel_equal_condition_weight':ranks,
                 'paired_adversarial_observations':pairing,'checks':checks,'reference4_universal':False,'real_physical_validation':False})
if __name__=='__main__':main()
