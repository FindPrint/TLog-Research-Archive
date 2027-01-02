"""Independent path overlap audit with tuple counters and Skellam kernel implementation."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,collections,hashlib,itertools,json
from pathlib import Path
import numpy as np
from scipy.stats import skellam
SCALES=[32,128,512,2048,8192]
PHYS={**{f'D{k}':np.full(k,1/k) for k in range(1,7)},'D5_aniso':np.array([.2495]*4+[.002])}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def count_tuples(a,b,n,step=1):
    x=list(map(tuple,a[:n+1:step]));y=list(map(tuple,b[:n+1:step]))
    s=sum(u==v for u,v in zip(x,y));ca=collections.Counter(x);cb=collections.Counter(y)
    return s,sum(z*cb.get(u,0) for u,z in ca.items())
def main():
    p=argparse.ArgumentParser();p.add_argument('pairs',type=Path);p.add_argument('transport',type=Path);p.add_argument('results',type=Path);p.add_argument('measurements',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    z=np.load(a.pairs,allow_pickle=False);j=json.loads(a.results.read_text());assert j['pair_sha256']==sha(a.pairs) and j['transport_sha256']==sha(a.transport)
    tests=2;views=0
    seeds=np.random.SeedSequence(1195107).spawn(len(PHYS)*2*16)
    for (name,split,k),ss in zip(((name,sp,k) for name in PHYS for sp in ('DEV','HELD') for k in range(16)),seeds):
        rates=PHYS[name];rng=np.random.default_rng(ss);shape=(2,8192,len(rates));lam=rates[None,None,:]/2
        # Independent direct tuple counting, no bit packing/sorting reused.
        incr=rng.poisson(lam,size=shape)-rng.poisson(lam,size=shape)
        walk=np.concatenate((np.zeros((2,1,len(rates)),dtype=np.int64),np.cumsum(incr,axis=1)),axis=1)
        candidates={name:(walk[0],walk[1],1)}
        if name=='D5':
            candidates['D5_projection3']=(walk[0,:,:3],walk[1,:,:3],1)
            candidates['D5_cadence4']=(walk[0],walk[1],4)
        for view,(x,y,dt) in candidates.items():
            result=[count_tuples(x,y,n,dt) for n in SCALES]
            assert np.array_equal(result,z[f'{view}_{split}'][k,0]);tests+=10;views+=1
    # Independent library PMF for kernel and expectations, sampling exact times (incl origin).
    max_error=0.
    for name,info in j['conditions'].items():
        rates=np.array(PHYS.get(name,PHYS['D5'][:3] if name=='D5_projection3' else PHYS['D5']))
        dt=info['sample_cadence'];ts=np.arange(2*8192+1,dtype=np.float64)
        p0=np.ones(len(ts))
        for rate in rates:p0[1:]*=skellam.pmf(0,rate*ts[1:]/2,rate*ts[1:]/2)
        exp=[]
        for n in SCALES:
            m=n//dt
            s=sum(p0[2*dt*np.arange(m+1)])
            q=sum((min(i+1,2*m-i+1)*p0[dt*i] for i in range(2*m+1)))
            exp.append((s,q))
        v=np.array(info['analytic_expected_S_and_O']);w=np.array(exp)
        assert np.allclose(w,v,rtol=2e-13,atol=2e-13);tests+=10
        max_error=max(max_error,float(np.max(abs(w-v)/v)))
    # Independently verify the projection information-loss witness for all 29 typed records.
    m=json.loads(a.measurements.read_text());idx={(r['condition'],r['independent_path']):r['views'] for r in m}
    nslots=0
    for k in range(8):
        for n in (128,256,512):
            x=idx['D5',k][f'X1:{n}'];y=idx['D5_projection3',k][f'X1:{n}']
            assert x['status']==y['status'];tests+=1
            for f in x['fields']:
                assert x['fields'][f]==y['fields'][f];tests+=1;nslots+=1
    assert nslots==696;tests+=1
    a.out.write_text(json.dumps({'independent_assertions':tests,'first_pair_each_block_direct_overlap_views':views,'direct_collision_counts_checked':10*views,
      'Skellam_kernel_max_relative_error':max_error,'projection_X1_29_slots_compared_equal':nslots,'results_sha256':sha(a.results),'measurement_sha256':sha(a.measurements)},sort_keys=True,indent=2)+'\n')
    print('checks',tests,'views',views)
if __name__=='__main__':main()
