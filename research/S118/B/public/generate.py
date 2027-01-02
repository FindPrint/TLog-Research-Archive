"""Independent equilibrium classical/finite Suzuki–Trotter Ising generator.
Monte Carlo update index is not physical time. No integration of core.
"""
from __future__ import annotations
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np

def observe(s):
    L=s.shape[1]
    mz=s.mean(axis=(1,2,3));abs_m=np.abs(mz)
    B=(np.mean(s*np.roll(s,1,axis=1),axis=(1,2,3))+np.mean(s*np.roll(s,1,axis=2),axis=(1,2,3)))/2
    map_=s.mean(axis=3); phase=2*np.pi*np.arange(L)/L
    a=np.mean(map_*np.cos(phase)[None,:,None],axis=(1,2))
    b=np.mean(map_*np.sin(phase)[None,:,None],axis=(1,2))
    c=np.mean(map_*np.cos(phase)[None,None,:],axis=(1,2))
    d=np.mean(map_*np.sin(phase)[None,None,:],axis=(1,2))
    C=(a*a+b*b+c*c+d*d)/2
    return np.column_stack((abs_m,B,C,mz))

def heatbath_batch(L,M,Ks,Kt,seed,blocks=12,measurements=256,burn=600,spacing=6):
    n=blocks*3*2
    rng=np.random.default_rng(seed)
    s=(rng.integers(0,2,(n,L,L,M),dtype=np.int8)*2-1).astype(np.int8)
    spatial=np.tile(np.repeat(Ks,2),blocks)[:,None,None,None]
    temporal=np.tile(np.repeat(Kt,2),blocks)[:,None,None,None]
    parity=np.indices((L,L,M)).sum(axis=0)%2
    # M=1 classical: unused temporal bonds are exactly zero.
    def sweep():
        for k in (0,1):
            x=(np.roll(s,1,axis=1)+np.roll(s,-1,axis=1)+np.roll(s,1,axis=2)+np.roll(s,-1,axis=2))
            field=spatial*x
            if M>1:
                field=field+temporal*(np.roll(s,1,axis=3)+np.roll(s,-1,axis=3))
            probability=1/(1+np.exp(-2*field))
            draw=(rng.random(s.shape)<probability).astype(np.int8)*2-1
            s[:,parity==k]=draw[:,parity==k]
    for _ in range(burn):sweep()
    data=np.empty((n,measurements,4))
    for t in range(measurements):
        for _ in range(spacing):sweep()
        data[:,t,:]=observe(s)
    return data.reshape(blocks,3,2,measurements,4)

def physics_selfcheck():
    checks=0
    for L,M in [(4,1),(4,4)]:
        rng=np.random.default_rng(118000)
        s=rng.choice((-1,1),size=(L,L,M));ks=.31;kt=.53 if M>1 else 0.
        def logweight(x):
            return ks*np.sum(x*np.roll(x,1,axis=0)+x*np.roll(x,1,axis=1))+kt*np.sum(x*np.roll(x,1,axis=2))
        for i,j,k in np.ndindex(s.shape):
            plus=s.copy();minus=s.copy();plus[i,j,k]=1;minus[i,j,k]=-1
            field=ks*(s[(i+1)%L,j,k]+s[(i-1)%L,j,k]+s[i,(j+1)%L,k]+s[i,(j-1)%L,k])
            if M>1:field+=kt*(s[i,j,(k+1)%M]+s[i,j,(k-1)%M])
            assert abs(logweight(plus)-logweight(minus)-2*field)<1e-10;checks+=1
        z=observe(s[None,...])[0]
        assert 0<=z[0]<=1 and -1<=z[1]<=1 and 0<=z[2]<=1;checks+=3
    for g in (4.5,3.044,1.5):
        kt=.5*np.log(1/np.tanh(2*g/16))
        assert np.isclose(np.exp(-2*kt),np.tanh(2*g/16),rtol=1e-14);checks+=1
    return checks

def main():
    p=argparse.ArgumentParser();p.add_argument('--protocol',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True);a=p.parse_args()
    d=json.loads(a.protocol.read_text());g=d['groups'];assert g['DEV']==g['HELD']==12
    params=d['physics']
    seeds=np.random.SeedSequence(g['rng_seed']).spawn(4)
    arrays=[];meta=[];selfchecks=physics_selfcheck()
    for i,name in enumerate(('classical','TFIM')):
        ph=params[name];L=ph['L'];M=ph.get('M',1)
        if name=='classical':
            Ks=np.array(ph['beta']);Kt=np.zeros(3);beta=ph['beta']
        else:
            Ks=np.full(3,ph['beta']/M);Kt=.5*np.log(1/np.tanh(ph['beta']*np.asarray(ph['Gamma'])/M));beta=[ph['beta']]*3
        split=[]
        for j,sp in enumerate(('DEV','HELD')):
            ss=seeds[2*i+j]
            z=heatbath_batch(L,M,Ks,Kt,ss,blocks=12,measurements=g['measurements_per_chain'],burn=g['burnin_sweeps'],spacing=g['sweeps_between'])
            assert np.isfinite(z).all() and z.shape==(12,3,2,256,4)
            split.append(z)
            meta.append({'system':name,'split':sp,'L':L,'M':M,'K_space':Ks.tolist(),'K_imaginary':Kt.tolist(),'beta':beta,'seed_entropy':ss.entropy,'seed_spawn_key':list(ss.spawn_key),'n_chains':72})
            print(name,sp,flush=True)
        arrays.append(np.stack(split))
    X=np.stack(arrays);np.savez_compressed(a.out,X=X)
    a.receipt.write_text(json.dumps({'protocol_sha256':hashlib.sha256(a.protocol.read_bytes()).hexdigest(),'data_sha256':hashlib.sha256(a.out.read_bytes()).hexdigest(),'array_shape':list(X.shape),'channels':['abs_magnetization','spatial_positive_bond_correlation','spatial_lowest_mode_intensity','signed_magnetization'],'axes':['system','split','independent_block','control','chain_role_feature_or_reference','Monte_Carlo_measurement','channel'],'seed_metadata':meta,'physics_selfchecks':selfchecks,'n_chains':288,'n_config_measurements':288*256,'real_time':False},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
