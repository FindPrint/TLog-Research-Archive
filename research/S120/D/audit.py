"""Independent tuple occupancy and Fourier quadrature/Laplace-transform checks."""
from __future__ import annotations
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,collections,hashlib,itertools,json,math
from pathlib import Path
import numpy as np
from scipy.integrate import quad
SCALES=[16,64,256,1024,4096]
PHYS={f'D{d}_z{z:g}':(d,z) for d in range(1,6) for z in (1.25,1.5,2.)}
B='D4_z1.5'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def direct(a,b,n,step):
    x=list(map(tuple,a[:n+1:step]));y=list(map(tuple,b[:n+1:step]))
    c=collections.Counter(x);d=collections.Counter(y)
    return sum(v==w for v,w in zip(x,y)),sum(c[k]*d.get(k,0) for k in c)
def stable_clocks(rng,beta,dt,shape):
    if beta==1:return np.full(shape,dt)
    u=rng.random(shape)*np.pi;v=rng.exponential(1.,size=shape)
    l=np.log(np.sin(beta*u))-np.log(np.sin(u))/beta+(1-beta)/beta*(np.log(np.sin((1-beta)*u))-np.log(v))+math.log(dt)/beta
    assert np.all(np.isfinite(l)) and np.all(l<=math.log(1e16))
    return np.exp(l)
def first_pair(rng,d,z):
    shape=(2,4096,d);clock=stable_clocks(rng,z/2,1.,shape)
    rate=1/d;lam=rate*clock/2
    x=rng.poisson(lam)-rng.poisson(lam)
    return np.concatenate((np.zeros((2,1,d),np.int64),np.cumsum(x,axis=1,dtype=np.int64)),axis=1)
def main():
    p=argparse.ArgumentParser();p.add_argument('pairs',type=Path);p.add_argument('transport',type=Path);p.add_argument('results',type=Path);p.add_argument('spectral',type=Path);p.add_argument('measurements',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    j=json.loads(a.results.read_text());r=json.loads(a.spectral.read_text());X=np.load(a.pairs,allow_pickle=False)
    assert j['pair_sha256']==sha(a.pairs) and j['transport_sha256']==sha(a.transport) and r['source_results_sha256']==sha(a.results)
    tests=3;views=0
    seeds=np.random.SeedSequence(1204107).spawn(len(PHYS)*2*16)
    for (name,sp,k),seed in zip(((name,sp,k) for name in PHYS for sp in ('DEV','HELD') for k in range(16)),seeds):
        d,z=PHYS[name];pp=first_pair(np.random.default_rng(seed),d,z);x,y=pp
        candidates={name:(x,y,1)}
        if name==B:
            candidates.update({B+'_wrap8':(x%8,y%8,1),B+'_projection2':(x[:,:2],y[:,:2],1),B+'_cadence4':(x,y,4),B+'_bins2':(x//2,y//2,1)})
        for n,(u,v,step) in candidates.items():
            direct_results=[direct(u,v,N,step) for N in SCALES]
            assert np.array_equal(direct_results,X[f'{n}_{sp}'][k,0]),(n,sp,k)
            views+=1;tests+=10
    # independent adaptive quadrature on selected endpoints, not Gauss-Legendre.
    errs=[]
    for name,v in j['conditions'].items():
        comp=r['conditions'][name]
        if not comp.get('transformed_quadrature_qualified'):continue
        d=v['declared_D'];obs=v['observed_D'];zz=v['declared_z'];rate=1/d
        for i,t in enumerate(SCALES):
            if 'wrap8' in name:
                one=sum(math.exp(-t*(rate*(1-math.cos(2*math.pi*k/8)))**(zz/2)) for k in range(8))/8
            else:
                one=quad(lambda u:4*u**3*math.exp(-t*(2*rate*math.sin(math.pi*u**4/2)**2)**(zz/2)),0,1,epsabs=1e-13,epsrel=1e-12,limit=200)[0]
            pred=one**obs;target=comp['kernel_return_at_endpoints'][i]
            err=abs(pred-target)/target;assert err<1e-9,(name,t,err);errs.append(err);tests+=1
    # Independent distribution diagnostic: Laplace transform over raw stable-clock samples.
    rng=np.random.default_rng(1204907);laplace=[]
    for beta in (.625,.75,1.):
        for dt in (1.,4.):
            T=stable_clocks(rng,beta,dt,(100000,))
            for s in (.2,1.,5.):
                q=np.exp(-s*T);mu=float(q.mean());se=float(q.std(ddof=1)/np.sqrt(len(q)))
                exact=math.exp(-dt*s**beta);zscore=(mu-exact)/se if se>1e-14 else None
                laplace.append({'beta':beta,'dt':dt,'s':s,'mean':mu,'expected':exact,'SE':se,'standardized_deviation':zscore})
    out=json.loads(a.measurements.read_text());ix={(v['condition'],v['independent_path']):v['views'] for v in out};slots=0
    for k,n in itertools.product(range(4),(256,512)):
        x=ix[B,k][f'X1:{n}'];y=ix[B+'_projection2',k][f'X1:{n}'];assert x==y;tests+=1
        for f in x['fields']:assert x['fields'][f]==y['fields'][f];slots+=1;tests+=1
    assert slots==232;tests+=1
    a.out.write_text(json.dumps({'assertions':tests,'independent_tuple_count_views':views,'direct_counts_checked':10*views,'max_adaptive_quad_relative_difference':max(errs),'adaptive_quad_points':len(errs),'Laplace_diagnostic':laplace,'projection_field_slots_equal':slots,
      'results_sha256':sha(a.results),'spectral_sha256':sha(a.spectral),'measurements_sha256':sha(a.measurements)},sort_keys=True,indent=2,allow_nan=False)+'\n')
    print('assertions',tests,'direct counts',views*10,'max quad difference',max(errs))
if __name__=='__main__':main()
