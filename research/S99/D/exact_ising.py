"""Independent small-lattice partition function enumerator and finite-sample audit."""
import numpy as np, math, itertools,json
from pathlib import Path
SHAPES=[(2,2),(2,3),(2,4),(3,2),(4,2)]
BETA=[0.,.025,.1,.2,.4,.6]
NS=[32,128,512,2048]
SEED=991200
NREP=64
CHECKS=0
def assert_check(x):
    global CHECKS
    assert bool(x)
    CHECKS+=1
def stats_mom(m2,m4,sk,L,D):
    if not all(math.isfinite(x) for x in (m2,m4,sk)) or m2<=0 or sk<=0:return dict(status="NON_ESTIMABLE_MOMENT",S0=m2,Smin=sk,U=None,xi=None,u=None)
    U=1-m4/(3*m2*m2)
    ratio=m2/sk-1
    if ratio<=64*np.finfo(float).eps:return dict(status="NON_ESTIMABLE_XI",S0=m2,Smin=sk,U=U,xi=None,u=None)
    xi=math.sqrt(ratio)/(2*math.sin(math.pi/L))
    if U<=0:return dict(status="NON_ESTIMABLE_BINDER",S0=m2,Smin=sk,U=U,xi=xi,u=None)
    u=3*U*(L/xi)**D
    return dict(status="AVAILABLE_DESCRIPTIVE",S0=m2,Smin=sk,U=U,xi=xi,u=u)
def lattice(D,L):
    V=L**D;coords=np.array(list(itertools.product(range(L),repeat=D)),dtype=np.int64)
    ind=np.arange(V).reshape((L,)*D)
    targets=np.column_stack([np.roll(ind,-1,axis=d).reshape(-1) for d in range(D)])
    bits=((np.arange(1<<V,dtype=np.uint32)[:,None] >> np.arange(V,dtype=np.uint32))&1)
    spins=2*bits.astype(np.int8)-1
    E=-sum(np.sum(spins*spins[:,targets[:,d]],axis=1,dtype=np.int64) for d in range(D))
    M=np.sum(spins,axis=1,dtype=np.int64).astype(float)
    m2=M*M/V;m4=m2*m2
    sk=np.mean([(spins @ np.cos(2*np.pi*coords[:,d]/L))**2+(spins @ np.sin(2*np.pi*coords[:,d]/L))**2 for d in range(D)],axis=0)/V
    # Exact symmetry and ground-state convention.
    assert_check(E[0]==E[-1]==-D*V)
    assert_check(np.array_equal(E,E[::-1]));assert_check(np.array_equal(m2,m2[::-1]))
    assert_check(np.max(np.abs(sk-sk[::-1]))<1e-12)
    # Independent Fourier definition and explicit positive-bond loop.
    for j in np.linspace(0,len(E)-1,11).astype(int):
        s=spins[j];ei=0;ks=[]
        for d in range(D):
            ks.append(abs(sum(int(s[k])*complex(np.exp(2j*np.pi*coords[k,d]/L)) for k in range(V)))**2/V)
            for k,c in enumerate(coords):
                c2=c.copy();c2[d]=(c2[d]+1)%L;ei-=int(s[k])*int(s[np.ravel_multi_index(c2,(L,)*D)])
        assert_check(ei==E[j]);assert_check(abs(np.mean(ks)-sk[j])<1e-12)
    return E,m2,m4,sk
def estimate(i,m2,m4,sk,L,D):
    return stats_mom(float(np.mean(m2[i])),float(np.mean(m4[i])),float(np.mean(sk[i])),L,D)
def errsummary(vals):
    return None if not vals else dict(median=float(np.median(vals)),q90=float(np.quantile(vals,.90)),max=float(np.max(vals)))
def main():
    rr=np.random.default_rng(SEED);out=[];finite=[]
    for D,L in SHAPES:
        V=L**D;E,m2,m4,sk=lattice(D,L)
        assert_check(len(E)==2**V)
        for beta in BETA:
            weight=np.exp(-beta*(E-E.min()));p=weight/weight.sum()
            total=stats_mom(float(p@m2),float(p@m4),float(p@sk),L,D)
            if beta==0.:
                assert_check(abs(total['S0']-1)<1e-12)
                assert_check(abs(total['Smin']-1)<1e-12)
                assert_check(abs(total['U']-2/(3*V))<1e-12)
                assert_check(total['u'] is None)
            # Derivative E wrt beta = -var(E) check via central difference.
            h=1e-5
            def ebar(b):
                w=np.exp(-b*(E-E.min()));return float(w@E/w.sum())
            derivative=(ebar(beta+h)-ebar(beta-h))/(2*h)
            var=float(p@np.square(E-float(p@E)))
            assert_check(abs(derivative+var)<max(1e-6,1e-6*var))
            out.append(dict(D=D,L=L,beta=beta,volume=V,E=float(p@E),var_E=var,**total))
            true=total['u']
            for n in NS:
                avail=keep=0;errors=[];kept_errors=[]
                for _ in range(NREP):
                    idx=rr.choice(len(E),size=n,replace=True,p=p)
                    full=estimate(idx,m2,m4,sk,L,D)
                    u=full['u']
                    if u is None:continue
                    avail+=1
                    halves=[estimate(i,m2,m4,sk,L,D)['u'] for i in np.split(idx,2)]
                    ok=all(q is not None and abs(q-u)<=.25*u for q in halves)
                    if ok:keep+=1
                    if true is not None:
                        e=abs(u/true-1)
                        errors.append(e)
                        if ok:kept_errors.append(e)
                assert_check(0<=keep<=avail<=NREP)
                finite.append(dict(D=D,L=L,beta=beta,n=n,reps=NREP,available=avail,retained=keep,exact_u=true,errors=errsummary(errors),retained_errors=errsummary(kept_errors)))
    res=dict(ensemble=out,finite_sample=finite,independent_assertions=CHECKS,configurations=len(finite),draw_ensembles=len(finite)*NREP,scope='tiny periodic lattices, exact distribution, IID draws, fixed split-half descriptive check')
    print(json.dumps(res,indent=2,sort_keys=True,allow_nan=False))
if __name__=='__main__':main()
