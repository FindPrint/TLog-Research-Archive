"""S122-B exact rational torus chains and independent simulated stationary paths."""
from __future__ import annotations
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,json
from pathlib import Path
import numpy as np
MECH=('drift','vortex');LS=(8,12);SIGNS=(-1,0,1)
def phase(xy):
    x=xy[...,0]%2;y=xy[...,1]%2
    return np.where(y==0,x,3-x)
def reflect(xy,L,mechanism):
    v=xy.copy()
    if mechanism=='drift':v[...,0]=(-v[...,0])%L
    else:v[...,1]=L-1-v[...,1]
    return v
def torus(L,mechanism,sign):
    xy=np.array(list(np.ndindex((L,L))),np.int64)
    offsets=np.array(((0,0),(1,0),(-1,0),(0,1),(0,-1)),np.int64)
    ng=(xy[:,None,:]+offsets[None,:,:])%L;ids=ng[...,0]*L+ng[...,1]
    w=np.tile(np.array([8,2,2,2,2],np.int64),(L*L,1))
    if mechanism=='drift':
        w[:,1]+=sign;w[:,2]-=sign
    else:
        p=phase(xy);p2=phase(ng);same=(ng[...,0]//2==xy[:,None,0]//2)&(ng[...,1]//2==xy[:,None,1]//2)
        forward=same&((p2-p[:,None])%4==1);back=same&((p2-p[:,None])%4==3)
        assert np.all(forward.sum(axis=1)==1) and np.all(back.sum(axis=1)==1)
        w+=sign*(forward.astype(int)-back.astype(int))
    N=np.zeros((L*L,L*L),np.int64);N[np.arange(L*L)[:,None],ids]=w
    assert np.all(N>=0) and np.all(N.sum(axis=0)==16) and np.all(N.sum(axis=1)==16)
    return xy,ids,w,N
def oracle():
    out={};checks=0
    for L in LS:
        for mech in MECH:
            xy,_,_,plus=torus(L,mech,1);_,_,_,minus=torus(L,mech,-1);_,_,_,zero=torus(L,mech,0)
            assert np.array_equal(plus.T,minus) and np.array_equal(zero.T,zero);checks+=2
            refl=reflect(xy,L,mech);perm=refl[:,0]*L+refl[:,1]
            assert np.array_equal(plus,minus[np.ix_(perm,perm)]);checks+=1
            axis=1 if mech=='drift' else 0;assert np.array_equal(xy[:,axis],refl[:,axis]);checks+=1
            # Exact stationary oriented model current via integer transition weights.
            E=[];entropy=[]
            for N in (minus,zero,plus):
                c=[];ent=0.
                for i,j in zip(*np.nonzero(N)):
                    a=xy[i];b=xy[j];delta=(b-a+L//2)%L-L//2
                    if mech=='drift':v=int(delta[0])
                    else:
                        same=np.all(a//2==b//2);d=(int(phase(b))-int(phase(a)))%4
                        v=(1 if d==1 else -1 if d==3 else 0) if same else 0
                    c.append(int(N[i,j])*v)
                    ent+=int(N[i,j])/16/(L*L)*np.log(N[i,j]/N[j,i])
                E.append(sum(c)/(16*L*L));entropy.append(float(ent))
            assert E==[-.125,0.,.125];checks+=1
            # Explicit numerical corroboration of exact transpose theorem.
            errors=[];diag=[];diagzero=[]
            for t in (1,2,8,64,256):
                a=np.diag(np.linalg.matrix_power(plus/16.,t));b=np.diag(np.linalg.matrix_power(minus/16.,t))
                e=float(np.max(abs(a-b)));assert e<1e-13;checks+=1;errors.append(e);diag.append(float(np.mean(a)));diagzero.append(float(np.mean(np.diag(np.linalg.matrix_power(zero/16.,t)))))
            out[f'{mech}:L{L}']={'integer_transpose':True,'integer_reflection_conjugacy':True,'projection_axis_preserved':axis,
               'stationary_uniform':1/(L*L),'true_oriented_current':E,'entropy_production_nats_per_tick':entropy,
               'return_times':[1,2,8,64,256],'mean_return_plus_minus':diag,'mean_return_reversible':diagzero,'return_diag_max_abs_difference':errors}
    return out,checks
def gen():
    ss=np.random.SeedSequence(1224107).spawn(192);X=np.empty((2,2,2,8,3,256,2),np.int16)
    for inds,seed in zip(np.ndindex(X.shape[:5]),ss):
        i,j,sp,k,o=inds;L=LS[j];mech=MECH[i];xy,ng,w,_=torus(L,mech,SIGNS[o]);cum=np.cumsum(w,axis=1)
        rng=np.random.default_rng(seed);s=int(rng.integers(L*L));x=[xy[s]]
        for _ in range(255):
            u=int(rng.integers(16));s=ng[s,int(np.searchsorted(cum[s],u,side='right'))];x.append(xy[s])
        X[inds]=np.asarray(x)
    # Paired hidden sensor interventions only on HELD, no new independent path.
    rng=np.random.default_rng(1224209);noise=X[:, :,1].copy();coarse=noise.copy();refl=noise.copy()
    for i,j,k,o in np.ndindex(noise.shape[:4]):
        p=X[i,j,1,k,o].astype(int);L=LS[j]
        e=(rng.random(p.shape)<.1)*rng.choice((-1,1),size=p.shape)
        noise[i,j,k,o]=(p+e)%L;coarse[i,j,k,o]=2*(p//2);refl[i,j,k,o]=reflect(p,L,MECH[i])
        axis=1 if MECH[i]=='drift' else 0
        assert np.array_equal(p[:,axis],refl[i,j,k,o,:,axis])
    return X,noise,coarse,refl
def main():
    p=argparse.ArgumentParser();p.add_argument('--protocol',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--oracle',type=Path,required=True);a=p.parse_args()
    cfg=json.loads(a.protocol.read_text());assert cfg['groups']['seed']==1224107 and cfg['groups']['DEV_blocks_each']==8
    exact,checks=oracle();X,N,C,R=gen();np.savez_compressed(a.out,X=X,noise=N,coarse=C,reflected=R)
    def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
    a.oracle.write_text(json.dumps({'protocol_sha256':sha(a.protocol),'data_sha256':sha(a.out),'axes':['mechanism','geometry','partition','independent_block','orientation','tick','xy'],
      'n_paths':192,'n_independent_held_paths':96,'paired_interventions_not_independent':True,'oracle':exact,'assertions':checks},sort_keys=True,indent=2)+'\n')
    print('paths',192,'oracle checks',checks)
if __name__=='__main__':main()
