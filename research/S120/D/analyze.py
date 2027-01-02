"""S120-D independent Fourier kernels and frozen reference comparisons."""
from __future__ import annotations
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,collections,hashlib,itertools,json,math
from pathlib import Path
import numpy as np
from scipy.special import roots_legendre,i0e
from scipy.optimize import nnls
SCALES=np.array([16,64,256,1024,4096],dtype=np.int64)
PHYS={f'D{d}_z{z:g}':(d,z) for d in range(1,6) for z in (1.25,1.5,2.)}
BASE='D4_z1.5';CONTROL=('D4_z1.5_wrap8','D4_z1.5_projection2','D4_z1.5_cadence4','D4_z1.5_bins2')
REFS=(1.,1.25,1.5,2.,2.5,3.,4.,5.,6.)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,j):p.write_text(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n')
def kernel(rate,z,d,nodes,torus=None):
    t=np.arange(8193,dtype=float)
    if torus is None:
        x,w=roots_legendre(nodes);k=(x+1)*np.pi/2
        # sin form avoids cancellation around k=0.
        psi=(2*rate*np.sin(k/2)**2)**(z/2)
        # integrate over [0,π], normalized by π.
        out=np.empty(len(t))
        for low in range(0,len(t),256):
            out[low:low+256]=np.exp(-t[low:low+256,None]*psi[None,:])@(w/2)
        out[0]=1.
    else:
        k=2*np.pi*np.arange(torus)/torus;psi=(2*rate*np.sin(k/2)**2)**(z/2)
        out=np.exp(-t[:,None]*psi).mean(axis=1)
    return out**d
def expectation(P,step):
    out=[]
    for N in SCALES:
        n=int(N)//step;ii=np.arange(2*n+1);w=np.minimum(ii+1,2*n-ii+1)
        out.append([float(P[2*step*np.arange(n+1)].sum()),float(np.dot(w,P[step*ii]))])
    return np.asarray(out)
def basis(g):
    u=np.log(SCALES/16.)
    return u if g==0 else np.expm1(g*u)/g
def fit(v,w,g):
    X=np.column_stack((np.ones(5),basis(g)));f,_=nnls(X[:3],v[:3]);pred=X@f
    err=np.log(np.maximum(pred[3:],np.finfo(float).tiny))-np.log(w[3:])
    return {'exponent':float(g),'a':float(f[0]),'b':float(f[1]),'predictions':pred.tolist(),'DEV_SSE':float(np.sum((pred[:3]-v[:3])**2)),
            'HELD_log_MAE':float(np.mean(abs(err)))}
def constant(v,w):
    m=float(v[:3].mean());return {'predictions':[m]*5,'HELD_log_MAE':float(np.mean(abs(np.log(m)-np.log(w[3:]))))}
def volume(d,r):
    c=np.bincount(np.arange(-r,r+1)**2,minlength=r*r+1).astype(np.int64);z=np.zeros(r*r+1,np.int64);z[0]=1
    for _ in range(d):z=np.convolve(z,c)[:r*r+1]
    return int(z.sum())
def transport(z,name):
    p=z[f'endpoint_{name}'];m=z[f'valid_{name}'];values=[]
    if name==CONTROL[0]:
        # Periodic displacement is minimal-image, not unwrapped transport.
        p=np.minimum(p,8-p)
    for q in (.5,.75):
        v=[float(np.quantile(np.linalg.norm(x[mk].astype(float),axis=1),q)) for x,mk in zip(p,m)]
        estimate=None;held=None
        if all(x>0 for x in v):
            s=float(np.polyfit(np.log(SCALES[:3]),np.log(v[:3]),1)[0])
            h=float(np.polyfit(np.log(SCALES[3:]),np.log(v[3:]),1)[0])
            estimate=1/s if s>0 else None;held=1/h if h>0 else None
        values.append({'quantile':q,'radius':v,'z_DEV':estimate,'z_HELD_descriptive':held})
    return {'n_valid_per_scale':m.sum(axis=1).tolist(),'quantiles':values}
def summary(data):
    good=(data>=0).all(axis=(2,3));bm=[]
    for g,x in zip(good,data):
        if g.any():bm.append(x[g].mean(axis=0))
    assert len(bm)==16
    x=data[good];assert np.all(np.diff(x,axis=1)>=0) and np.all(x[:,:,1]>=x[:,:,0])
    return {'n_valid':len(x),'n_refused':int(good.size-good.sum()),'mean':x.mean(axis=0).tolist(),'block_SE':(np.std(bm,axis=0,ddof=1)/4).tolist()},np.asarray(bm)
def main():
    p=argparse.ArgumentParser();p.add_argument('pairs',type=Path);p.add_argument('transport',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--private',type=Path,required=True);a=p.parse_args()
    z=np.load(a.pairs,allow_pickle=False);t=np.load(a.transport,allow_pickle=False)
    geom={};checks=0
    for d in range(1,6):
        radii=[2,4,8,16];v=[volume(d,r) for r in radii];geom[str(d)]={'radii':radii,'counts':v,'local_dimension':(np.diff(np.log(v))/np.diff(np.log(radii))).tolist()}
        for r in (1,2):
            brute=sum(sum(x*x for x in q)<=r*r for q in itertools.product(range(-r,r+1),repeat=d));assert brute==volume(d,r);checks+=1
    out={};details={}
    for name,(d,zz) in {**PHYS,**{n:PHYS[BASE] for n in CONTROL}}.items():
        obsD=2 if name==CONTROL[1] else d;step=4 if name==CONTROL[2] else 1;wrap=8 if name==CONTROL[0] else None
        d_est=transport(t,name);zhat=d_est['quantiles'][0]['z_DEV'] # preregistered median estimator; q75 separate sensitivity
        P=None;exp=None;kernel_guard=None;quadrature_error=None
        if name!=CONTROL[3]:
            P=kernel(1/d,zz,obsD,1024,torus=wrap);q=kernel(1/d,zz,obsD,512,torus=wrap)
            quadrature_error=float(np.max(abs(P-q)/P));kernel_guard=quadrature_error<=1e-6
            if kernel_guard:exp=expectation(P,step)
            if zz==2 and wrap is None:
                exact=i0e(np.arange(len(P))/d)**obsD;assert np.allclose(P,exact,rtol=1e-6,atol=1e-12);checks+=1
        S={}
        for split in ('DEV','HELD'):
            d0,bm=summary(z[f'{name}_{split}']);S[split]=d0;details[f'{name}:{split}']=bm.tolist();checks+=2
            if exp is not None:
                E=np.asarray(d0['mean'])-exp;se=np.asarray(d0['block_SE'])
                zs=np.divide(E,se,out=np.full_like(E,np.nan),where=se>0)
                d0['z_against_kernel']=[[float(x) if np.isfinite(x) else None for x in v] for v in zs]
        vv=np.asarray(S['DEV']['mean']);ww=np.asarray(S['HELD']['mean'])
        duel={}
        if name!=CONTROL[3]:
            for i,obs in enumerate(('S_sync','O_async')):
                v=vv[:,i];w=ww[:,i];factor=i+1
                pair={'constant':constant(v,w)}
                free=[fit(v,w,float(round(g,1))) for g in np.linspace(-2.,3.,51)]
                pair['free_power_DEV']=min(free,key=lambda q:(q['DEV_SSE'],q['exponent']))
                for label,dim in [('declared_D',d),('observed_D',obsD)]:
                    pair[label]={'fixed_refs':{f'R{r:g}':fit(v,w,(r-dim)/zz) for r in REFS},
                      'model_specific_R':factor*zz,'model_specific':fit(v,w,(factor*zz-dim)/zz)}
                    if zhat is not None and name!=CONTROL[0]:
                        pair[label]['empirical_z_R']=factor*zhat
                        pair[label]['empirical_z_model_specific']=fit(v,w,(factor*zhat-dim)/zhat)
                if exp is not None:pair['analytic_kernel_HELD_log_MAE']=float(np.mean(abs(np.log(exp[3:,i])-np.log(w[3:]))))
                duel[obs]=pair
        out[name]={'declared_D':d,'observed_D':obsD,'declared_z':zz,'transport':d_est,'sample_cadence':step,'physical_endpoints':SCALES.tolist(),'sample_counts':(SCALES//step+1).tolist(),
                   'return_kernel_qualified':kernel_guard,'relative_quadrature_error':quadrature_error,
                   'kernel_return_at_endpoints':P[SCALES].tolist() if P is not None else None,
                   'return_power_local':(-np.diff(np.log(P[SCALES]))/np.diff(np.log(SCALES))).tolist() if P is not None else None,
                   'kernel_expected_counts':exp.tolist() if exp is not None else None,'pair_counts':S,'duel':duel,
                   'support':'FINITE_TORUS_INFINITE_APPROX_MISSPECIFIED' if wrap else 'BINNED_REFUSED_PHYSICAL_KERNEL' if name==CONTROL[3] else 'INFINITE_LATTICE_CONDITIONAL'}
    ranks={}
    for group in ('all',1.25,1.5,2.):
        names=[n for n,(d,zz) in PHYS.items() if group=='all' or zz==group]
        for obs in ('S_sync','O_async'):
            q=[out[n]['duel'][obs] for n in names]
            ranks[f'{group}:{obs}']={'fixed':{f'R{r:g}':float(np.mean([v['declared_D']['fixed_refs'][f'R{r:g}']['HELD_log_MAE'] for v in q])) for r in REFS},
              'model_specific':float(np.mean([v['declared_D']['model_specific']['HELD_log_MAE'] for v in q])),
              'independent_z_plugin':float(np.mean([v['declared_D']['empirical_z_model_specific']['HELD_log_MAE'] for v in q if 'empirical_z_model_specific' in v['declared_D']])),
              'constant':float(np.mean([v['constant']['HELD_log_MAE'] for v in q])),
              'free_power_DEV':float(np.mean([v['free_power_DEV']['HELD_log_MAE'] for v in q])),
              'analytic_kernel':float(np.mean([v['analytic_kernel_HELD_log_MAE'] for v in q if 'analytic_kernel_HELD_log_MAE' in v])) if any('analytic_kernel_HELD_log_MAE' in v for v in q) else None,'analytic_kernel_n_qualified':sum('analytic_kernel_HELD_log_MAE' in v for v in q)}
    pairs={}
    for split in ('DEV','HELD'):
        x=z[f'{BASE}_{split}'];valid=(x>=0).all(axis=(2,3));D={}
        for n in CONTROL:
            y=z[f'{n}_{split}'];assert np.array_equal(valid,(y>=0).all(axis=(2,3)));checks+=1
            if n==CONTROL[2]:assert np.all(y[valid]<=x[valid]);m=(y[valid]<x[valid])
            else:assert np.all(y[valid]>=x[valid]);m=(y[valid]>x[valid])
            checks+=1;D[n]=m.sum(axis=0).tolist()
        pairs[split]={'n_valid_pairs':int(valid.sum()),'strict_change_counts_by_scale_and_observable':D}
    write(a.private,details)
    write(a.out,{'pair_sha256':sha(a.pairs),'transport_sha256':sha(a.transport),'geometry':geom,'conditions':out,'reference_duel':ranks,
      'paired_controls':pairs,'checks':checks,'real_validation':False,'reference4_universal':False})
if __name__=='__main__':main()
