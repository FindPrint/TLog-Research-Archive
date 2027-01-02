"""Independent integer transition-path and held-score audit."""
from __future__ import annotations
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,collections,itertools,hashlib,json,math
from pathlib import Path
import numpy as np
MECH=('drift','vortex');LS=(8,12);SIGNS=(-1,0,1)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def graph(L,mechanism,sign):
    # Independent transition construction using an explicit clockwise corner table.
    cycle=[(0,0),(1,0),(1,1),(0,1)]
    T=np.zeros((L*L,L*L),np.int64);neigh=np.empty((L*L,5),np.int64);weights=np.empty_like(neigh)
    for x,y in np.ndindex(L,L):
        i=x*L+y;ls=[(x,y),((x+1)%L,y),((x-1)%L,y),(x,(y+1)%L),(x,(y-1)%L)]
        a=[8,2,2,2,2]
        if mechanism=='drift':a[1]+=sign;a[2]-=sign
        else:
            c=cycle.index((x%2,y%2));f=cycle[(c+1)%4];b=cycle[(c-1)%4];p=(x//2*2,y//2*2)
            f=(p[0]+f[0],p[1]+f[1]);b=(p[0]+b[0],p[1]+b[1])
            a[ls.index(f)]+=sign;a[ls.index(b)]-=sign
        for n,(u,v) in enumerate(ls):T[i,u*L+v]=a[n];neigh[i,n]=u*L+v;weights[i,n]=a[n]
    return T,neigh,weights
def inverse_reflection(x,L,m):
    v=x.copy()
    if m=='drift':v[...,0]=(-v[...,0])%L
    else:v[...,1]=L-1-v[...,1]
    return v
def direct_score(p,L,m,variant):
    score=[]
    for a,b in zip(p[:-1],p[1:]):
        dx=int((int(b[0])-int(a[0])+L//2)%L-L//2);dy=int((int(b[1])-int(a[1])+L//2)%L-L//2)
        if m=='drift':
            if abs(dx)!=L//2:score.append(dx)
        else:
            if variant=='coarse':return None
            if abs(dx)+abs(dy)>1:continue
            if (a//2==b//2).all():
                cycle=[(0,0),(1,0),(1,1),(0,1)]
                d=(cycle.index(tuple(b%2))-cycle.index(tuple(a%2)))%4
                score.append(1 if d==1 else -1 if d==3 else 0)
            else:score.append(0)
    return float(np.mean(score)) if score else None

def main():
    p=argparse.ArgumentParser();p.add_argument('paths',type=Path);p.add_argument('oracle',type=Path);p.add_argument('measurements',type=Path);p.add_argument('results',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    z=np.load(a.paths,allow_pickle=False);X=z['X'];o=json.loads(a.oracle.read_text());r=json.loads(a.results.read_text());rows=json.loads(a.measurements.read_text())
    assert o['data_sha256']==sha(a.paths) and r['measurements_sha256']==sha(a.measurements);checks=2
    T={}
    for L,m in itertools.product(LS,MECH):
        T[L,m]={s:graph(L,m,s) for s in SIGNS};A=T[L,m][1][0];B=T[L,m][-1][0]
        assert np.array_equal(A,B.T);checks+=1
        V=L*L;xyz=np.array(list(np.ndindex(L,L)))
        perm=inverse_reflection(xyz,L,m);pidx=perm[:,0]*L+perm[:,1]
        assert np.array_equal(A,B[np.ix_(pidx,pidx)]);checks+=1
        for s in SIGNS:
            M=T[L,m][s][0];assert np.all(M.sum(axis=0)==16) and np.all(M.sum(axis=1)==16);checks+=2
            cur=[0,0]
            for i,j in zip(*np.nonzero(M)):
                u,v=xyz[i],xyz[j];delta=(v-u+L//2)%L-L//2
                cur[0]+=M[i,j]*delta[0];cur[1]+=M[i,j]*delta[1]
            assert abs(cur[0]/(16*V)-(s/8 if m=='drift' else 0))<1e-14 and cur[1]==0;checks+=2
    seeds=np.random.SeedSequence(1224107).spawn(192);paths=0;path_probabilities=0
    for key,seed in zip(np.ndindex(X.shape[:5]),seeds):
        i,j,sp,b,o0=key;L=LS[j];m=MECH[i];s=SIGNS[o0];M,ng,w=T[L,m][s]
        rng=np.random.default_rng(seed);st=int(rng.integers(L*L));seq=[st]
        for _ in range(255):
            u=int(rng.integers(16));c=0
            for k in range(5):
                c+=int(w[st,k])
                if u<c:st=int(ng[st,k]);break
            seq.append(st)
        obs=X[key];ids=obs[:,0].astype(np.int64)*L+obs[:,1]
        assert np.array_equal(seq,ids);checks+=1;paths+=1
        # Exact path probability numerator under P vs P* on reversed path, equal initial stationary denominator.
        rev=T[L,m][-s][0]
        n1=math.prod(int(M[x,y]) for x,y in zip(ids[:-1],ids[1:]))
        n2=math.prod(int(rev[y,x]) for x,y in zip(ids[:-1],ids[1:]))
        assert n1==n2 and n1>0;checks+=1;path_probabilities+=1
        reflected=inverse_reflection(obs,L,m);rid=reflected[:,0].astype(int)*L+reflected[:,1]
        n3=math.prod(int(rev[x,y]) for x,y in zip(rid[:-1],rid[1:]));assert n3==n1;checks+=1
        if sp==1:assert np.array_equal(reflected,z['reflected'][i,j,b,o0]);checks+=1
    by={(tuple(q['key']),q['variant']):q for q in rows}
    for i,m in enumerate(MECH):
        for variant in ('clean','noise','coarse','reflected'):
            keyname='mean_dx' if i==0 else 'local_plaquette_current'
            for j,k,oo in np.ndindex(2,8,3):
                v=X[i,j,1,k,oo] if variant=='clean' else z[variant][i,j,k,oo]
                expected=direct_score(v,LS[j],m,variant);actual=by[(i,j,1,k,oo),variant]['views']['256']['current'][keyname]
                assert expected==actual;checks+=1
    for k,v in r['prediction'].items():
        assert len(v)==48;checks+=1
        for alt,q in v.items():
            for m,data in q['models'].items():
                for variant,score in data.items():
                    assert math.isclose(np.mean(score['block_brier']),score['brier'],rel_tol=1e-14,abs_tol=1e-15)
                    assert 0<=score['brier']<=1 and 0<=score['accuracy']<=1 and score['n_independent_L_block_groups']==16
                    checks+=4
    result={'independent_assertions':checks,'reconstructed_stationary_paths':paths,'exact_numerator_time_reverse_probabilities':path_probabilities,
      'oracle_sha256':sha(a.oracle),'results_sha256':sha(a.results),'projection_reflection_exact_verified':True}
    a.out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(checks)
if __name__=='__main__':main()
