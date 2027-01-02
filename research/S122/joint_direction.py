from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import sys

def matmul(A,B):
    n=len(A)
    return [[sum((A[i][k]*B[k][j] for k in range(n) if A[i][k] and B[k][j]),F(0)) for j in range(n)] for i in range(n)]

def pair(A, pi, states, fi, gi, shift):
    # shift=0 same state, +1/+2 earlier X then Y; negative swaps order
    out={(a,b):F(0) for a in sorted(set(fi)) for b in sorted(set(gi))}
    for i,(x,y) in enumerate(states):
        for j,(u,v) in enumerate(states):
            if shift==0 and i!=j: continue
            a,b=(fi[x],gi[v]) if shift>=0 else (fi[u],gi[y])
            out[a,b]+=pi[i]*(A[i][j] if shift else F(1))
    return out

def marginal_words(P,pi,states,coord,p):
    n=len(P); good=0
    def rec(v,prob,depth):
        nonlocal good
        for a in range(len(p)):
            filt=[v[i] if states[i][coord]==a else F(0) for i in range(n)]
            q=prob*p[a]
            assert sum(filt)==q
            good+=1
            if depth<4:
                vnext=[sum((filt[i]*P[i][j] for i in range(n) if filt[i] and P[i][j]),F(0)) for j in range(n)]
                rec(vnext,q,depth+1)
    rec(pi,F(1),1)
    return good

def covariance(j,pA,pB):
    return sum(F(a*b)*v for (a,b),v in j.items())-sum(F(a)*v for a,v in pA.items())*sum(F(b)*v for b,v in pB.items())

def encprobs(p,f):
    return {a:sum(p[i] for i in range(len(p)) if f[i]==a) for a in set(f)}

def valid():
    counts=dict(stationarity=0,stochastic=0,reverse=0,returns=0,marginal_words=0,joint_pairs=0,bayes=0,covariance=0)
    records=[]
    for k in [2,3,4]:
        states=list(product(range(k),repeat=2))
        for family,weights in [('uniform',[1]*k),('triangular',list(range(1,k+1))),('geometric',[2**i for i in range(k)])]:
            p=[F(w,sum(weights)) for w in weights]; pi=[p[x]*p[y] for x,y in states]
            for rho in [F(0),F(1,4),F(1,2),F(1)]:
                P=[[p[u]*(rho*(v==x)+(1-rho)*p[v]) for u,v in states] for x,y in states]
                Q=[[p[v]*(rho*(u==y)+(1-rho)*p[u]) for u,v in states] for x,y in states]
                n=len(states)
                for A in [P,Q]:
                    for j in range(n):
                        assert sum(pi[i]*A[i][j] for i in range(n))==pi[j]
                        assert sum(A[j])==1
                        counts['stationarity']+=1; counts['stochastic']+=1
                    for coord in [0,1]:
                        counts['marginal_words']+=marginal_words(A,pi,states,coord,p)
                for i,j in product(range(n),repeat=2):
                    assert pi[i]*P[i][j]==pi[j]*Q[j][i]
                    counts['reverse']+=1
                PP,QQ=P,Q
                powers={1:(P,Q)}
                for ell in range(1,6):
                    for i in range(n):
                        assert PP[i][i]==QQ[i][i]
                        counts['returns']+=1
                    if ell<5: PP,QQ=matmul(PP,P),matmul(QQ,Q); powers[ell+1]=(PP,QQ)
                identity=tuple(range(k)); binary=tuple(int(i>=k//2) for i in range(k)); inverse=tuple(1-i for i in binary)
                enc=[('identity',identity,identity),('same_binary',binary,binary),('inverse_binary',binary,inverse)]
                if k==4: enc.append(('different_bits',(0,0,1,1),(0,1,0,1)))
                for name,f,g in enc:
                    pA,pB=encprobs(p,f),encprobs(p,g)
                    independent={(a,b):pA[a]*pB[b] for a,b in product(pA,pB)}
                    same={(a,b):sum(p[i] for i in range(k) if (f[i],g[i])==(a,b)) for a,b in independent}
                    linked={ab:(1-rho)*v+rho*same[ab] for ab,v in independent.items()}
                    obs={}
                    for s in [-2,-1,0,1,2]:
                        A,B=powers[max(1,abs(s))]
                        U=pair(A,pi,states,f,g,s)
                        V=pair(B,pi,states,f,g,s)
                        assert U==(linked if s==1 else independent)
                        assert V==(linked if s==-1 else independent)
                        counts['joint_pairs']+=len(U)+len(V)
                        if s==1: obs=(U,V)
                    U,V=obs
                    tv=sum(abs(U[ab]-V[ab]) for ab in U)/2
                    risk=(1-tv)/2
                    assert risk==sum(min(U[ab],V[ab]) for ab in U)/2
                    counts['bayes']+=1
                    if name=='identity':
                        assert tv==rho*(1-sum(v*v for v in p))
                        counts['bayes']+=1
                    cv=covariance(U,pA,pB)-covariance(V,pA,pB)
                    meanf=sum(F(f[i])*p[i] for i in range(k)); meang=sum(F(g[i])*p[i] for i in range(k))
                    truth=rho*(sum(F(f[i]*g[i])*p[i] for i in range(k))-meanf*meang)
                    assert cv==truth; counts['covariance']+=1
                    if family=='uniform' and name=='different_bits':
                        assert tv==0 and risk==F(1,2) and cv==0; counts['bayes']+=1
                    if name=='same_binary' and rho>0: assert cv>0; counts['covariance']+=1
                    if name=='inverse_binary' and rho>0: assert cv<0; counts['covariance']+=1
                    records.append({'k':k,'p':family,'rho':str(rho),'encoding':name,'bayes_error':str(risk),'covariance_delta':str(cv),'total_variation':str(tv)})
    return {'checks':counts,'assertions':sum(counts.values()),'cases':len(records),'records':records,'scope':'finite exact declared model; no physical dimension or causal certification'}
if __name__=='__main__':
    result=valid()
    Path(sys.argv[1]).write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(result['assertions'], result['cases'],result['checks'])
