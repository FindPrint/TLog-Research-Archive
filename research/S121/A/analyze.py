"""S121-A independent graph heat kernels, finite-scale guards and fixed-reference comparison."""
from __future__ import annotations
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,collections,hashlib,itertools,json,math
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
from scipy.optimize import nnls
SCALES=np.array([16,64,256,1024,4096]);REFS=(2,3,4,5,6)
CONDITIONS={**{f'gasket_m{m}_k{k}':(f'gasket_m{m}',k,'corner','symmetric') for m in (4,6) for k in (1,2,3,4)},
  'gasket_m3_k3':('gasket_m3',3,'corner','symmetric'),'gasket_m6_k3_common_uniform':('gasket_m6',3,'common_uniform','symmetric'),
  'gasket_m4_k2_stationary_independent':('gasket_m4',2,'independent_uniform','symmetric'),'cycle128_k4':('cycle128',4,'corner','symmetric'),
  'gasket_m4_k1_normalized':('gasket_m4',1,'corner','normalized')}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,j):p.write_text(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n')
def adjacency(g,n):
    deg=g[n+'_deg'];e=g[n+'_edges'];V=len(deg);A=np.zeros((V,V));A[e[:,0],e[:,1]]=1.;A[e[:,1],e[:,0]]=1.
    assert np.array_equal(A.sum(axis=1),deg) and np.array_equal(A,A.T)
    return A,deg
def kernel(A,deg):
    V=len(deg);P=np.eye(V)-(np.diag(deg)-A)/8.;assert np.allclose(P.sum(axis=1),1.) and np.min(P)>=0
    lam,Q=np.linalg.eigh(P);assert lam[0]>=-1e-12 and lam[-1]<=1+1e-12
    lam=np.clip(lam,0,1);p=np.empty((8193,2));w=np.column_stack((Q[0]**2,np.full(V,1/V)))
    for lo in range(0,len(p),256):
        ti=np.arange(lo,min(lo+256,len(p)))
        p[lo:lo+len(ti)]=np.power(lam[None,:],ti[:,None])@w
    assert np.max(abs(p[0]-1))<1e-12
    return p,{'lambda_min':float(lam[0]),'lambda_max':float(lam[-1]),'stationary_uniform':1/V}
def expected(P):
    out=[]
    for n in SCALES:
        i=np.arange(2*n+1)
        out.append([float(np.sum(P[2*np.arange(n+1)])),float(np.dot(np.minimum(i+1,2*n-i+1),P[i]))])
    return np.asarray(out)
def normalized(A,deg):
    V=len(deg);P=.5*np.eye(V)+.5*A/deg[:,None];pi=deg/deg.sum()
    assert np.allclose(pi[:,None]*P,pi[None,:]*P.T) and np.allclose(P.sum(axis=1),1.)
    trans=csr_matrix(P.T);p=np.zeros(V);p[0]=1.;row=np.empty((8193,V));row[0]=p
    for t in range(1,8193):p=trans@p;row[t]=p
    weight=pi[0]/pi
    raw=[];weighted=[]
    for n in SCALES:
        q=row[:n+1];tot=q.sum(axis=0)
        raw.append([float(np.sum(q*q)),float(np.dot(tot,tot))])
        weighted.append([float(np.sum(q*q*weight)),float(np.dot(tot*tot,weight))])
    raw=np.asarray(raw);weighted=np.asarray(weighted);expected_return=expected(row[:,0])
    assert np.allclose(weighted,expected_return,rtol=1e-12,atol=1e-11)
    return raw,weighted,row[:,0],{'pi_corner':float(pi[0]),'stationary_unweighted_meeting':float(np.dot(pi,pi)),'uniform_meeting_if_wrong':1/V,
      'weighted_return_identity_max_abs_error':float(np.max(abs(weighted-expected_return))),
      'raw_vs_return_identity_max_abs_difference':float(np.max(abs(raw-expected_return))),
      'stationary_plateau_return_pi_corner':float(pi[0])}
def geometry(dist,k):
    rad=[2,4,8,16,32];c=np.bincount(dist,minlength=max(rad)+1).astype(np.int64)[:33];v=np.zeros(33,np.int64);v[0]=1
    for _ in range(k):v=np.convolve(v,c)[:33]
    vs=[int(v[:r+1].sum()) for r in rad]
    slope=(np.diff(np.log(vs))/np.diff(np.log(rad))).tolist()
    return {'radii_L1':rad,'exact_volume':vs,'local_volume_dimensions':slope,'DEV_volume_slope_4to16':float(np.log(vs[3]/vs[1])/np.log(16/4))}
def independent_endpoint(T,g,name,config):
    gn,k,law,mode=config;ep=T['endpoint_'+name];start=T['start_'+name]
    ret=np.all(ep==start[None,...],axis=2).sum(axis=1);N=ep.shape[1]
    ds=None
    if ret[0]>=20 and ret[2]>=20:ds=float(-2*np.log(ret[2]/ret[0])/np.log(256/16))
    dist=geo_trans=None
    if law=='corner':
        dist=np.sum(g[gn+'_dist0'][ep],axis=2)
        med=np.median(dist,axis=1).tolist();z=None
        if min(med[:3])>0:
            slope=np.polyfit(np.log(SCALES[:3]),np.log(med[:3]),1)[0];z=float(1/slope) if slope>0 else None
        geo_trans={'median_graph_distance':med,'walk_exponent_DEV':z}
    return {'n_walkers':int(N),'return_counts':ret.tolist(),'empirical_spectral_d_DEV':ds,'empirical_spectral_qualified':ds is not None,'transport':geo_trans}
def direct_summary(x):
    assert np.all(x>=0) and np.all(x[:,:,:,1]>=x[:,:,:,0]) and np.all(np.diff(x,axis=2)>=0)
    bm=x.mean(axis=1);mu=bm.mean(axis=0);se=bm.std(axis=0,ddof=1)/4
    return {'n_pairs':int(x.shape[0]*x.shape[1]),'mean':mu.tolist(),'block_SE':se.tolist()},bm
def basis(alpha):
    u=np.log(SCALES/16.);return u if alpha==0 else np.expm1(alpha*u)/alpha
def fit(v,w,alpha):
    X=np.column_stack((np.ones(5),basis(alpha)));ab,_=nnls(X[:3],v[:3]);q=X@ab;err=np.log(np.maximum(q[3:],np.finfo(float).tiny))-np.log(w[3:])
    return {'exponent':float(alpha),'a':float(ab[0]),'b':float(ab[1]),'predictions':q.tolist(),'DEV_SSE':float(np.sum((q[:3]-v[:3])**2)),
        'HELD_log_MAE':float(np.mean(abs(err)))}
def constant(v,w):
    pred=np.full(5,np.mean(v[:3]));return {'HELD_log_MAE':float(np.mean(abs(np.log(pred[3:])-np.log(w[3:])))),'predictions':pred.tolist()}
def main():
    p=argparse.ArgumentParser();p.add_argument('graphs',type=Path);p.add_argument('pairs',type=Path);p.add_argument('transport',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--private',type=Path,required=True);a=p.parse_args()
    g=np.load(a.graphs,allow_pickle=False);z=np.load(a.pairs,allow_pickle=False);T=np.load(a.transport,allow_pickle=False)
    K={};checks=0;meta={}
    for name in ('gasket_m3','gasket_m4','gasket_m6','cycle128'):
        A,deg=adjacency(g,name);P,m=kernel(A,deg);K[name]=P;meta[name]=m;checks+=3
    raw,wgt,normP,normmeta=normalized(*adjacency(g,'gasket_m4'))
    out={};detail={}
    for name,config in CONDITIONS.items():
        gn,k,law,mode=config;V=len(g[gn+'_deg']);gasket=gn.startswith('gasket')
        df0=math.log(3)/math.log(2) if gasket else 1.;dw=math.log(5)/math.log(2) if gasket else 2.;ds0=2*df0/dw
        geometry_info=geometry(g[gn+'_dist0'],k);endpoint=independent_endpoint(T,g,name,config)
        p0=K[gn][:,0] if law!='common_uniform' else K[gn][:,1]
        if mode=='normalized':p0=normP
        dslocal=-2*np.diff(np.log(p0[SCALES]))/np.diff(np.log(SCALES));dsDev=float(-2*np.log(p0[256]/p0[16])/np.log(256/16))*k
        plateau=1/V if mode=='symmetric' else normmeta['pi_corner']
        finite={'factor_return_over_plateau_at_8192':float(p0[8192]/plateau),'factor_DEV_spectral_slope_difference':float(abs(dslocal[1]-dslocal[0])),
                'qualified':bool(mode=='symmetric' and law!='independent_uniform' and p0[8192]/plateau>=5 and abs(dslocal[1]-dslocal[0])<=.35)}
        if law=='independent_uniform':
            Vtot=V**k;n=SCALES+1;ex=np.column_stack((n/Vtot,n.astype(float)**2/Vtot));physical_model='independent_stationary_collision_floor'
        elif mode=='normalized':ex=raw;physical_model='normalized_ordinary_row_history'
        else:ex=expected(p0**k);physical_model='symmetric_common_start_return'
        variants={name:ex}
        if mode=='normalized':variants[name+'_weighted']=wgt
        for v,exx in variants.items():
            S={}
            for sp in ('DEV','HELD'):
                d,bm=direct_summary(z[f'{v}_{sp}']);S[sp]=d;detail[f'{v}:{sp}']=bm.tolist();checks+=3
                e=np.asarray(d['mean'])-exx;se=np.asarray(d['block_SE']);zz=np.divide(e,se,out=np.full_like(e,np.nan),where=se>0)
                d['standardized_deviation']=[[float(q) if np.isfinite(q) else None for q in s] for s in zz]
            vv=np.array(S['DEV']['mean']);ww=np.array(S['HELD']['mean']);duel={}
            for i,obs in enumerate(('S_sync','O_async')):
                a0=vv[:,i];b0=ww[:,i];target=exx[:,i]
                if not (np.all(a0>0) and np.all(b0>0)):
                    duel[obs]={'status':'REFUSED_ZERO_LOG_SUPPORT','analytic_kernel_HELD_log_MAE':None};continue
                pair={'status':'DESCRIPTIVE_ONLY','constant':constant(a0,b0),'analytic_kernel_HELD_log_MAE':float(np.mean(abs(np.log(target[3:])-np.log(b0[3:]))))}
                free=[fit(a0,b0,float(round(gam,1))) for gam in np.linspace(-2,3,51)]
                pair['free_power_DEV']=min(free,key=lambda s:(s['DEV_SSE'],s['exponent']))
                if law!='independent_uniform':
                    for label,dim in [('DEV_return_spectral',dsDev),('theoretical_spectral',k*ds0),('geometric_fractal',k*df0),('ambient_embedding',2*k),('finite_volume_DEV',geometry_info['DEV_volume_slope_4to16'])]:
                        pair[label]={f'R{r}':fit(a0,b0,(r-dim)/2) for r in REFS}
                    if endpoint['empirical_spectral_qualified']:
                        dim=endpoint['empirical_spectral_d_DEV'];pair['empirical_return_spectral']={f'R{r}':fit(a0,b0,(r-dim)/2) for r in REFS}
                else:pair['reference_duel_refused']='INDEPENDENT_STATIONARY_START_NOT_COMMON_START_RETURN'
                duel[obs]=pair
            out[v]={'graph':gn,'factors':k,'start_law':law,'transition':mode,'vertices_per_factor':V,'ambient_embedding_convention':2*k,'theoretical_fractal_dimension':k*df0,'theoretical_walk_exponent':dw,'theoretical_spectral_dimension':k*ds0,
                     'finite_volume':geometry_info,'independent_endpoint':endpoint,'finite_qualification':finite if mode=='symmetric' else {**finite,'qualified':False},
                     'factor_return_at_scales':p0[SCALES].tolist(),'finite_product_d_s_local':(dslocal*k).tolist(),'finite_product_d_s_DEV':dsDev,
                     'expected_meeting':exx.tolist(),'expected_model':('normalized_weighted_return_identity' if v.endswith('_weighted') else physical_model),
                     'counts':S,'duel':duel}
    # aggregate predeclared main factorial conditions; no favorable-class selection.
    main_names=[n for n in CONDITIONS if n.startswith(('gasket_m4_k','gasket_m6_k')) and CONDITIONS[n][2]=='corner' and CONDITIONS[n][3]=='symmetric']
    groups={'all_main':main_names,'operationally_qualified':[n for n in main_names if out[n]['finite_qualification']['qualified']]}
    agg={}
    for gr,names in groups.items():
        if not names:agg[gr]={'n_conditions':0,'status':'REFUSED_NO_QUALIFIED_CONDITIONS'};continue
        agg[gr]={'n_conditions':len(names),'conditions':names}
        for obs in ('S_sync','O_async'):
            q=[out[n]['duel'][obs] for n in names]
            agg[gr][obs]={k:{f'R{r}':float(np.mean([v[k][f'R{r}']['HELD_log_MAE'] for v in q])) for r in REFS} for k in ('DEV_return_spectral','theoretical_spectral','geometric_fractal','ambient_embedding','finite_volume_DEV')}
            agg[gr][obs]['analytic_kernel']=float(np.mean([v['analytic_kernel_HELD_log_MAE'] for v in q]))
            agg[gr][obs]['free_power_DEV']=float(np.mean([v['free_power_DEV']['HELD_log_MAE'] for v in q]))
            agg[gr][obs]['constant']=float(np.mean([v['constant']['HELD_log_MAE'] for v in q]))
    write(a.private,detail)
    write(a.out,{'graph_sha256':sha(a.graphs),'pair_sha256':sha(a.pairs),'transport_sha256':sha(a.transport),'kernels':meta,'normalized_degree_control':normmeta,'conditions':out,'main_reference_duel':agg,
                 'checks':checks,'real_world_validation':False,'reference4_universal':False})
if __name__=='__main__':main()
