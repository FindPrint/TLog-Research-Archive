"""Secondary numerical quadrature correction and independent return spectral coordinate."""
from __future__ import annotations
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
from scipy.special import roots_legendre
from scipy.optimize import nnls
SCALES=np.array([16,64,256,1024,4096],np.int64)
def transformed(rate,z,d,nodes,torus=None):
    t=np.arange(8193,dtype=float)
    if torus:
        k=2*np.pi*np.arange(torus)/torus;psi=(2*rate*np.sin(k/2)**2)**(z/2)
        return np.exp(-t[:,None]*psi).mean(axis=1)**d
    x,w=roots_legendre(nodes);u=(x+1)/2;k=np.pi*u**4
    weight=w/2*(4*u**3);psi=(2*rate*np.sin(k/2)**2)**(z/2)
    out=np.empty(len(t))
    for low in range(0,len(t),256):out[low:low+256]=np.exp(-t[low:low+256,None]*psi[None,:])@weight
    out[0]=1.
    return out**d
def expected(P,step):
    o=[]
    for end in SCALES:
        n=end//step;i=np.arange(2*n+1)
        o.append([float(P[2*step*np.arange(n+1)].sum()),float(np.dot(np.minimum(i+1,2*n-i+1),P[step*i]))])
    return np.array(o)
def secondary(v,w,ds,rs):
    g=(rs-ds)/2;u=np.log(SCALES/16.);h=u if g==0 else np.expm1(g*u)/g
    A=np.column_stack((np.ones(5),h));ab,_=nnls(A[:3],v[:3]);pred=A@ab
    return {'spectral_reference':rs,'spectral_dimension':ds,'exponent':g,'HELD_log_MAE':float(np.mean(abs(np.log(np.maximum(pred[3:],np.finfo(float).tiny))-np.log(w[3:]))))}
def main():
    p=argparse.ArgumentParser();p.add_argument('results',type=Path);p.add_argument('transport',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    j=json.loads(a.results.read_text());z=np.load(a.transport,allow_pickle=False);assert hashlib.sha256(a.transport.read_bytes()).hexdigest()==j['transport_sha256']
    out={};checks=0
    for name,r in j['conditions'].items():
        d=r['declared_D'];obs=r['observed_D'];zz=r['declared_z'];step=r['sample_cadence'];wrap=8 if 'wrap8' in name else None
        ep=z['endpoint_'+name];valid=z['valid_'+name]
        counts=np.sum(np.all(ep==0,axis=2)&valid,axis=1);total=valid.sum(axis=1)
        qualify=bool(np.all(total==2048) and counts[0]>=20 and counts[2]>=20 and 'bins2' not in name)
        ds_emp=float(-2*np.log((counts[2]/total[2])/(counts[0]/total[0]))/np.log(256/16)) if qualify else None
        info={'declared_asymptotic_spectral_d':2*obs/zz if wrap is None and 'bins2' not in name else None,
            'empirical_return_counts':counts.tolist(),'empirical_n_valid':total.tolist(),'empirical_d_s_DEV':ds_emp,'empirical_d_s_qualified':qualify,
            'median_transport_z_DEV':r['transport']['quantiles'][0]['z_DEV'],
            'independent_geometry_transport_spectral_plugin':2*obs/r['transport']['quantiles'][0]['z_DEV'] if r['transport']['quantiles'][0]['z_DEV'] and wrap is None and 'bins2' not in name else None,
            'original_quadrature_qualified':r['return_kernel_qualified']}
        if 'bins2' not in name:
            P=transformed(1/d,zz,obs,1024,wrap);q=transformed(1/d,zz,obs,512,wrap);err=float(np.max(abs(P-q)/P));ok=err<=1e-6
            info.update({'transformed_quadrature_relative_error':err,'transformed_quadrature_qualified':ok})
            if ok:
                ex=expected(P,step);ds=float(-2*np.log(P[256]/P[16])/np.log(256/16))
                info['finite_scale_d_s_from_independent_kernel']=ds;info['kernel_expected_counts']=ex.tolist()
                info['kernel_return_at_endpoints']=P[SCALES].tolist()
                if r['return_kernel_qualified']:
                    old=np.asarray(r['kernel_return_at_endpoints']);delta=float(np.max(abs(old-P[SCALES])/P[SCALES]))
                    assert delta<=1e-6;checks+=1;info['accepted_original_vs_transformed_relative_difference']=delta
                sd={}
                for split in ('DEV','HELD'):
                    v=np.asarray(r['pair_counts'][split]['mean']);se=np.asarray(r['pair_counts'][split]['block_SE'])
                    zd=np.divide(v-ex,se,out=np.full_like(v,np.nan),where=se>0)
                    sd[split]=[[float(q) if np.isfinite(q) else None for q in s] for s in zd]
                info['standardized_deviations']=sd
                v=np.asarray(r['pair_counts']['DEV']['mean']);w=np.asarray(r['pair_counts']['HELD']['mean'])
                info['held_kernel_logMAE']=np.mean(abs(np.log(ex[3:])-np.log(w[3:])),axis=0).tolist()
                if not wrap:
                    info['secondary_spectral_fits']={k:{'finite_kernel_d_s':secondary(v[:,i],w[:,i],ds,2*(i+1)),
                        'empirical_return_d_s':secondary(v[:,i],w[:,i],ds_emp,2*(i+1)) if qualify else None}
                           for i,k in enumerate(('S_sync','O_async'))}
        out[name]=info
    phys=[k for k in out if all(x not in k for x in ('wrap8','projection2','cadence4','bins2'))]
    qualified=[k for k in phys if out[k].get('transformed_quadrature_qualified')]
    agg=np.mean([out[k]['held_kernel_logMAE'] for k in qualified],axis=0).tolist() if qualified else None
    result={'source_results_sha256':hashlib.sha256(a.results.read_bytes()).hexdigest(),'independent_transport_sha256':hashlib.sha256(a.transport.read_bytes()).hexdigest(),'conditions':out,
       'supplementary_analytic_physical_conditions_qualified':len(qualified),'supplementary_analytic_equal_condition_HELD_logMAE_S_O':agg,
       'empirical_d_s_physical_conditions_qualified':sum(out[k]['empirical_d_s_qualified'] for k in phys),'checks':checks,
       'primary_refits_or_threshold_changes':False,'conditional_spectral_identity':'d_s=2D/z implies reference2(sync) and4(async) for the declared return law; finite-scale estimate may differ'}
    a.out.write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':main()
