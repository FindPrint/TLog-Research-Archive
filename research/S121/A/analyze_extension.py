"""Predeclared size-extension after finite-scale NO-GO; sparse corner return."""
from __future__ import annotations
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,json,math
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix,diags
import analyze as base
SCALES=base.SCALES
REFS=base.REFS
CONDITIONS={f'gasket_m{m}_k{k}':(f'gasket_m{m}',k,'corner','symmetric') for m in (7,8) for k in (1,2,3,4)}
def sparse_return(g,gn):
    deg=g[gn+'_deg'];e=g[gn+'_edges'];V=len(deg)
    row=np.r_[e[:,0],e[:,1]];col=np.r_[e[:,1],e[:,0]]
    P=coo_matrix((np.full(len(row),1/8),(row,col)),shape=(V,V)).tocsr()+diags(1-deg/8)
    assert np.allclose(np.asarray(P.sum(axis=1)).ravel(),1.) and (P-P.T).nnz==0
    p=np.zeros(V);p[0]=1.;out=[1.]
    for t in range(1,8193):p=P@p;out.append(float(p[0]))
    assert np.allclose(p.sum(),1.,rtol=1e-12,atol=1e-12)
    return np.asarray(out)
def main():
    p=argparse.ArgumentParser();p.add_argument('graphs',type=Path);p.add_argument('pairs',type=Path);p.add_argument('transport',type=Path);p.add_argument('--initial-graphs',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--private',type=Path,required=True);a=p.parse_args()
    g=np.load(a.graphs,allow_pickle=False);z=np.load(a.pairs,allow_pickle=False);T=np.load(a.transport,allow_pickle=False);initial=np.load(a.initial_graphs,allow_pickle=False)
    p0=sparse_return(initial,'gasket_m4');e,_=base.kernel(*base.adjacency(initial,'gasket_m4'))
    error=float(np.max(abs(p0-e[:,0])));assert error<1e-11
    K={n:sparse_return(g,n) for n in ('gasket_m7','gasket_m8')}
    df0=math.log(3)/math.log(2);dw=math.log(5)/math.log(2);ds0=2*df0/dw
    out={};detail={}
    for name,config in CONDITIONS.items():
        gn,k,law,mode=config;V=len(g[gn+'_deg']);P=K[gn]
        dslocal=-2*np.diff(np.log(P[SCALES]))/np.diff(np.log(SCALES));dsDev=float(-2*np.log(P[256]/P[16])/np.log(16))*k
        f={'factor_return_over_plateau_at_8192':float(P[8192]*V),'factor_DEV_spectral_slope_difference':float(abs(dslocal[1]-dslocal[0])),
           'qualified':bool(P[8192]*V>=5 and abs(dslocal[1]-dslocal[0])<=.35)}
        vgeo=base.geometry(g[gn+'_dist0'],k);endpoint=base.independent_endpoint(T,g,name,config);ex=base.expected(P**k)
        S={}
        for sp in ('DEV','HELD'):
            d,bm=base.direct_summary(z[f'{name}_{sp}']);S[sp]=d;detail[f'{name}:{sp}']=bm.tolist()
            E=np.asarray(d['mean'])-ex;se=np.asarray(d['block_SE']);zz=np.divide(E,se,out=np.full_like(E,np.nan),where=se>0)
            d['standardized_deviation']=[[float(q) if np.isfinite(q) else None for q in s] for s in zz]
        v=np.asarray(S['DEV']['mean']);w=np.asarray(S['HELD']['mean']);duel={}
        for i,obs in enumerate(('S_sync','O_async')):
            x,y=v[:,i],w[:,i]
            if not (np.all(x>0) and np.all(y>0)):duel[obs]={'status':'REFUSED_ZERO_LOG_SUPPORT'};continue
            pair={'status':'DESCRIPTIVE_ONLY','constant':base.constant(x,y),'analytic_kernel_HELD_log_MAE':float(np.mean(abs(np.log(ex[3:,i])-np.log(y[3:]))))}
            free=[base.fit(x,y,float(round(ga,1))) for ga in np.linspace(-2,3,51)];pair['free_power_DEV']=min(free,key=lambda q:(q['DEV_SSE'],q['exponent']))
            for label,dim in [('DEV_return_spectral',dsDev),('theoretical_spectral',k*ds0),('geometric_fractal',k*df0),('ambient_embedding',2*k),('finite_volume_DEV',vgeo['DEV_volume_slope_4to16'])]:
                pair[label]={f'R{r}':base.fit(x,y,(r-dim)/2) for r in REFS}
            if endpoint['empirical_spectral_qualified']:
                dim=endpoint['empirical_spectral_d_DEV'];pair['empirical_return_spectral']={f'R{r}':base.fit(x,y,(r-dim)/2) for r in REFS}
            duel[obs]=pair
        out[name]={'graph':gn,'factors':k,'vertices_per_factor':V,'theoretical_fractal_dimension':k*df0,'theoretical_walk_exponent':dw,'theoretical_spectral_dimension':k*ds0,
                   'finite_volume':vgeo,'independent_endpoint':endpoint,'finite_qualification':f,'factor_return_at_scales':P[SCALES].tolist(),
                   'finite_product_d_s_local':(dslocal*k).tolist(),'finite_product_d_s_DEV':dsDev,'expected_meeting':ex.tolist(),'counts':S,'duel':duel}
    agg={}
    groups={'extension_all':list(CONDITIONS),'extension_qualified':[n for n,v in out.items() if v['finite_qualification']['qualified']]}
    for gr,names in groups.items():
        agg[gr]={'n_conditions':len(names),'conditions':names}
        if not names:continue
        for obs in ('S_sync','O_async'):
            q=[out[n]['duel'][obs] for n in names];agg[gr][obs]={k:{f'R{r}':float(np.mean([v[k][f'R{r}']['HELD_log_MAE'] for v in q])) for r in REFS} for k in ('DEV_return_spectral','theoretical_spectral','geometric_fractal','ambient_embedding','finite_volume_DEV')}
            agg[gr][obs]['analytic_kernel']=float(np.mean([v['analytic_kernel_HELD_log_MAE'] for v in q]));agg[gr][obs]['free_power_DEV']=float(np.mean([v['free_power_DEV']['HELD_log_MAE'] for v in q]));agg[gr][obs]['constant']=float(np.mean([v['constant']['HELD_log_MAE'] for v in q]))
    base.write(a.private,detail);base.write(a.out,{'graph_sha256':base.sha(a.graphs),'pair_sha256':base.sha(a.pairs),'transport_sha256':base.sha(a.transport),'sparse_vs_dense_initial_m4_max_abs_error':error,'conditions':out,'reference_duel':agg,
        'original_no_go_preserved':True,'real_world_validation':False,'reference4_universal':False})
if __name__=='__main__':main()
