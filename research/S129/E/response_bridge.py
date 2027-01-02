"""S129-E: exact conditional finite-dimensional response / covariance audit."""
import itertools as it
import json
import sys
from fractions import Fraction as F
from pathlib import Path

def eye(n): return [[F(i==j) for j in range(n)] for i in range(n)]
def add(a,b): return [[x+y for x,y in zip(i,j)] for i,j in zip(a,b)]
def mul(a,b): return [[sum(x*y for x,y in zip(r,c)) for c in zip(*b)] for r in a]
def scale(a,t): return [[v*t for v in r] for r in a]
def tr(a): return sum(a[i][i] for i in range(len(a)))
def inv(a):
    n=len(a);aug=[r+s for r,s in zip([r[:] for r in a],eye(n))]
    for i in range(n):
        k=next(k for k in range(i,n) if aug[k][i]);aug[i],aug[k]=aug[k],aug[i]
        z=aug[i][i];aug[i]=[v/z for v in aug[i]]
        for j in range(n):
            if j!=i:
                z=aug[j][i];aug[j]=[x-z*y for x,y in zip(aug[j],aug[i])]
    return [r[n:] for r in aug]
def lap(n,kind):
    g=[[F(0) for j in range(n)] for i in range(n)]
    edges=set()
    if kind=='path': edges={(i,i+1) for i in range(n-1)}
    elif kind=='cycle': edges={(min(i,(i+1)%n),max(i,(i+1)%n)) for i in range(n)}
    elif kind=='star': edges={(0,i) for i in range(1,n)}
    else: edges={(i,j) for i in range(n) for j in range(i+1,n)}
    for i,j in edges:
        g[i][j]-=1;g[j][i]-=1;g[i][i]+=1;g[j][j]+=1
    return g

def main():
    count=0; spec=[]; graphs=[]; alias=[]; colored=[]
    def check(cond):
        nonlocal count
        assert cond;count+=1
    # The trace is normalized by system size, independent of observation count.
    for n,delta,lam,q in it.product((2,3,4,6,8),(F(1,2),F(1),F(2)),(F(1,8),F(1,2),F(2)),(F(1,3),F(1),F(3))):
        a=[lam+i*delta for i in range(n)]
        r0=sum(1/x for x in a)/n;r1=sum(1/x**2 for x in a)/n
        v=sum(q/x for x in a)/n
        check(v==q*r0)
        # R0(λ)-R0(λ+h) over h = mean 1/a(a+h), exact.
        for h in (F(1,16),F(1,128),F(1,4096)):
            fd=(r0-sum(1/(x+h) for x in a)/n)/h
            check(fd==sum(1/(x*(x+h)) for x in a)/n)
            check(sum(1/(x+h)**2 for x in a)/n<fd<r1)
        spec.append([n,str(delta),str(lam),str(q),str(r0),str(r1)])
        # Same total diffusion budget, but redistribute forcing across modes.
        qc=[q*(i+1)*F(2,n+1) for i in range(n)]
        check(sum(qc)==n*q)
        v_col=sum(z/x for z,x in zip(qc,a))/n
        drv_col=sum(z/x**2 for z,x in zip(qc,a))/n
        check(v_col<q*r0);check(drv_col<q*r1)
        colored.append([n,str(delta),str(lam),str(q),str(v_col/(q*r0)),str(drv_col/(q*r1))])
    for n,kind,lam,q in it.product((3,4,5,6,8),('path','cycle','star','complete'),(F(1,8),F(1,2),F(2)),(F(1,3),F(1),F(3))):
        I=eye(n); K=lap(n,kind);A=add(K,scale(I,lam));Ai=inv(A); A2=mul(Ai,Ai)
        check(mul(A,Ai)==I);C=scale(Ai,q)
        check(add(mul(A,C),mul(C,A))==scale(I,2*q))
        r0=tr(Ai)/n;r1=tr(A2)/n;check(tr(C)/n==q*r0)
        h=F(1,256);Bi=inv(add(A,scale(I,h)));check(mul(add(A,scale(I,h)),Bi)==I)
        fd=(r0-tr(Bi)/n)/h
        check(fd==tr(mul(Ai,Bi))/n);check(tr(mul(Bi,Bi))/n<fd<r1)
        graphs.append([n,kind,str(lam),str(q),str(r0),str(r1)])
        # Alias: change relaxation A->2A, tune Q=2A. Both stationary covariances I.
        Afast=scale(A,F(2));Qslow=scale(A,F(2));Qfast=scale(Afast,F(2))
        check(add(mul(A,I),mul(I,A))==Qslow)
        check(add(mul(Afast,I),mul(I,Afast))==Qfast)
        check(Qslow!=Qfast);check(inv(Afast)==scale(Ai,F(1,2)))
        alias.append([n,kind,str(lam),str(q),'same_C_I',str(r0),str(r0/2),str(r1),str(r1/4)])
    out={'checks':count,'spectral_configurations':len(spec),'graph_configurations':len(graphs),'same_covariance_distinct_response':len(alias),'same_budget_colored_forcing':len(colored),'columns':{'spectra':['n_modes','spacing','lambda','q','R0','R1'],'graphs':['vertices','type','lambda','q','R0','R1'],'aliases':['vertices','type','lambda','q_unused_repeat','observation','R0_slow','R0_fast','R1_slow','R1_fast'],'colored':['n_modes','spacing','lambda','q','variance_ratio','derivative_ratio']},'spectra':spec,'graphs':graphs,'aliases':alias,'colored':colored}
    Path(sys.argv[1]).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    print({k:v for k,v in out.items() if isinstance(v,int)})
if __name__=='__main__':main()
