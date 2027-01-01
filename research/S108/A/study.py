"""S108-A: independent finite-resolution box collision mass and core point-cloud metrology."""
import argparse
from collections import Counter
import hashlib, importlib.util, json, math, os
from pathlib import Path
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
P=json.loads((HERE/'protocol.json').read_text())
CORE=Path(os.environ.get('TLOG_V346',HERE/'../../s104/root/deliver/TLog_V3_4_6_Universel_Candidate.py')).resolve()
F=P['families']
K=P['digital_depth_observed']
H=P['digital_depth_latent_proxy']

def sha(data):
    return hashlib.sha256(data).hexdigest()

def dump(path,obj):
    path.write_text(json.dumps(obj, sort_keys=True,indent=2,allow_nan=False)+'\n')

def load():
    assert sha(CORE.read_bytes())==P['engine_sha256']
    spec=importlib.util.spec_from_file_location('frozen_tlog',CORE)
    m=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=m
    spec.loader.exec_module(m)
    return m

def base_and_shift(f,d):
    return (3 if f=='cantor_ternary' else 2, np.arange(d)%4 if f=='anisotropic_binary' else np.zeros(d,dtype=int))

def point_codes(f,d,n,split,j):
    base,shift=base_and_shift(f,d)
    rng=np.random.default_rng(np.random.SeedSequence([P['seed'],split,F.index(f),d,j]))
    digit=rng.integers(0,2,size=(n,d,H),dtype=np.int64)*(base-1)
    values=np.sum(digit*base**np.arange(H-1,-1,-1),axis=-1)
    # Integer representation in a common global base^(H+3) grid.
    latent=values*base**(3-shift)
    # Quantize at common global resolution. Coarser instrument than some narrow coordinate widths.
    unit=base**(H+3-K)
    observed=latent//unit
    return base,shift,latent,observed

def analytic_exponent(f,d,k,depth=None):
    base,shift=base_and_shift(f,d)
    active=np.maximum(k-shift,0)
    if depth is not None:
        active=np.minimum(active,np.maximum(depth-shift,0))
    # Exact pair-match probability 2**(-number of visible independent digits).
    return int(active.sum())

def collisions(bin_codes):
    n=len(bin_codes)
    _,ct=np.unique(bin_codes,axis=0,return_counts=True)
    pairs=int(sum(int(i)*(int(i)-1) for i in ct))
    return {'n':n,'occupied':len(ct),'pair_matches':pairs,'pair_total':n*(n-1)}

def profile(codes,base,depth,f,d,observed):
    rows=[]
    for k in P['scales']:
        b=codes//base**(depth-k) if k<=depth else codes*base**(k-depth)
        c=collisions(b)
        c['k']=k
        c['population_exponent_binary']=analytic_exponent(f,d,k,K if observed else None)
        c['population_probability']=2.0**(-c['population_exponent_binary'])
        rows.append(c)
    for a,b in zip(rows[:-1],rows[1:]):
        b['population_slope']=(b['population_exponent_binary']-a['population_exponent_binary'])*math.log(2)/math.log(base)
        b['empirical_slope']=(math.log(a['pair_matches'])-math.log(b['pair_matches']))/math.log(base) if a['pair_matches'] and b['pair_matches'] else None
        b['slope_status']='PAIR_RESOLVED' if b['empirical_slope'] is not None else 'ZERO_PAIR_MATCHES'
    return rows

def measure(m,x):
    a=m.levina_bickel_cloud_detail(x)
    b=m.two_nn_points_detail(x)
    c=m.s46_pca95_cloud_detail(x)
    return {'LB':a['value'],'LB_status':a['status'],'TwoNN':b['value'],'TwoNN_status':b['status'],'PCA95':c['value'],'rank':c.get('rank_numerical'),'PCA_status':c['status']}

def run(m,split,reps):
    out=[]
    for f in F:
        for d in P['dimensions']:
            for j in range(reps):
                base,sh,x,q=point_codes(f,d,max(P['n']),split,j)
                unit=base**(H+3-K)
                for n in P['n']:
                    latent=x[:n]
                    obs=q[:n]
                    # Observation equality is constructive: reuse the observed lattice
                    # as a discrete physical sample at its bin representative.
                    discrete=obs*unit
                    assert np.array_equal(latent//unit,discrete//unit)
                    l=profile(latent,base,H+3,f,d,False)
                    o=profile(obs,base,K,f,d,True)
                    assert all(l[k]['pair_matches']==o[k]['pair_matches'] for k in range(K+1))
                    z=obs.astype(float)/base**K
                    w=latent.astype(float)/base**(H+3)
                    rec={'split':split,'family':f,'D':d,'rep':j,'n':n,'shift':sh.tolist(),
                         'base':base,'continuous_proxy':l,'lattice_observed':o,
                         'observation_exact_alias':True,
                         'alias_sha256':sha(obs.astype('<i8').tobytes()),
                         'core_latent_proxy':measure(m,w),'core_observed':measure(m,z)}
                    if j==0 and n==128:
                        rec['core_reversed']=measure(m,z[::-1])
                        rec['core_duplicated']=measure(m,np.repeat(z,2,axis=0))
                        rec['duplicated_profile']=profile(np.repeat(obs,2,axis=0),base,K,f,d,True)
                    out.append(rec)
        print('split',split,'family',f,'rows',len(out),flush=True)
    return out

def main():
    a=argparse.ArgumentParser()
    a.add_argument('--out',default='results.json')
    args=a.parse_args()
    m=load()
    out={'protocol_sha256':sha((HERE/'protocol.json').read_bytes()),
         'core_sha256':P['engine_sha256'],
         'dev':run(m,0,P['dev_replicates']),
         'held':run(m,1,P['held_replicates'])}
    dump(HERE/args.out,out)
if __name__=='__main__': main()
