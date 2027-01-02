"""Exact versus sampled catalogue: joint class questions and causal alias."""
import numpy as np,json,math
from itertools import product
from fractions import Fraction as F
ALPHA=.05
NQ=189
def main():
    bits=np.asarray(list(product([0,1],repeat=6)),dtype=np.int8)
    masks=np.asarray(list(product([0,1],repeat=6))[1:],dtype=np.int8)
    cond=(bits@masks.T)==masks.sum(axis=1)[None,:]
    probs=[np.full(64,1/64),np.array([.5]+[0]*62+[.5])]
    probs.append((probs[0]+probs[1])/2)
    exact=np.stack([p @ cond for p in probs])
    chk=0
    for i,m in enumerate(masks):
        k=m.sum();assert exact[0,i]==2.**(-k);assert exact[1,i]==.5;assert exact[2,i]==(2.**(-k)+.5)/2;chk+=3
    assert np.all(exact[:,masks.sum(1)==1]==.5);chk+=18
    for i,j in product(range(63),repeat=2):
        if np.all(masks[i]<=masks[j]):
            assert np.all(exact[:,j]<=exact[:,i]);chk+=3
    # C2=C1 vs C2=U, observationally identical. Under do(C1=1), different.
    obs1,obs2,d1,d2=[],[],[],[]
    for u in [0,1]:
        c1=u;obs1.append((c1,c1));obs2.append((c1,u))
        d1.append((1,1));d2.append((1,u))
    assert obs1==obs2 and d1!=d2;chk+=2
    effect1=F(sum(y for x,y in d1)-sum(y for x,y in obs1),2)
    effect2=F(sum(y for x,y in d2)-sum(y for x,y in obs2),2)
    assert effect1==F(1,2) and effect2==0;chk+=2
    rng=np.random.default_rng(125000)
    stats=[]
    for n in (64,256,1024,4096):
        rad=math.sqrt(math.log(2*NQ/ALPHA)/(2*n))
        simultaneous=0;maxerr=[];certain_joint=[];mean_err=[]
        for rep in range(64):
            # Separate experiments per scale, same questions for every replica.
            empirical=np.stack([cond[rng.choice(64,size=n,p=p)].mean(0) for p in probs])
            err=np.abs(empirical-exact)
            lows=np.maximum(0,empirical-rad); highs=np.minimum(1,empirical+rad)
            assert (lows<=highs).all() and (empirical>=lows).all() and (empirical<=highs).all();chk+=3*3*63
            simultaneous+=bool((err<=rad).all());maxerr.append(float(err.max()));mean_err.append(float(err.mean()))
            # Conservative distinction between A and B joint probabilities only.
            dif=bool(np.all(highs[0,masks.sum(1)>=2] < lows[1,masks.sum(1)>=2]))
            certain_joint.append(dif)
            assert np.array_equal(cond[::-1][63-np.arange(64)],cond);chk+=64*63
        stats.append(dict(draws_per_scale=n,reps=64,radius=rad,simultaneous_covered=simultaneous,max_error=max(maxerr),mean_max_error=float(np.mean(maxerr)),mean_abs_error=float(np.mean(mean_err)),all_non_single_joint_distinctions=int(sum(certain_joint))))
    return dict(schema="s125-root-class-joint-v1",checks=chk,questions=NQ,causal_alias=dict(observational=obs1,do_direct=d1,do_confound=d2,mean_effect=[str(effect1),str(effect2)]),marginal=.5,all6_joint=exact[:,-1].tolist(),statistics=stats,scope="conditional finite catalogue, not physical class diagnosis")
if __name__=="__main__":print(json.dumps(main(),indent=2,sort_keys=True))
