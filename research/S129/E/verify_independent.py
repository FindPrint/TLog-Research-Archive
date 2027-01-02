"""Numerical independent audit, using diagonalization and quadrature, not the fraction inverter."""
import json
import sys
import numpy as np
from scipy.integrate import quad
from scipy.linalg import solve_continuous_lyapunov
from fractions import Fraction as F
from pathlib import Path

data=json.loads(Path(sys.argv[1]).read_text());check=0
def close(a,b):
    global check
    assert np.allclose(a,b,rtol=2e-9,atol=2e-11),(a,b)
    check+=1
def graph(n,kind):
    x=np.arange(n);d=np.abs(x[:,None]-x)
    if kind=='path':B=(d==1)
    elif kind=='cycle':B=(d==1)|(d==n-1)
    elif kind=='star':B=((x[:,None]==0)|(x==0))&(d>0)
    else:B=(d>0)
    return np.diag(B.sum(axis=1))-B
memo={}
for n,kind,ls,qs,r0,r1 in data['graphs']:
    l,q=float(F(ls)),float(F(qs));A=graph(n,kind)+l*np.eye(n)
    key=n,kind,ls
    if key not in memo:
        ev=np.linalg.eigvalsh(A)
        p=lambda t: np.exp(-t*ev).mean()
        memo[key]=[quad(p,0,np.inf,epsabs=1e-10)[0],quad(lambda t:t*p(t),0,np.inf,epsabs=1e-10)[0]]
    close(memo[key],[float(F(r0)),float(F(r1))])
    C=solve_continuous_lyapunov(A,2*q*np.eye(n))
    close(np.trace(C)/n,q*float(F(r0)))
    close(solve_continuous_lyapunov(A,2*A),np.eye(n))
    close(solve_continuous_lyapunov(2*A,4*A),np.eye(n))
    close(np.linalg.eigvalsh(2*A),2*np.linalg.eigvalsh(A))
for n,ds,ls,qs,v,d in data['colored']:
    a=float(F(ls))+float(F(ds))*np.arange(n);q=float(F(qs));w=2*q*(np.arange(n)+1)/(n+1)
    close(w.sum(),n*q)
    close(np.mean(w/a)/np.mean(q/a),float(F(v)))
    close(np.mean(w/a**2)/np.mean(q/a**2),float(F(d)))
out={'assertions':check,'quadrature_distinct_graphs':len(memo),'unique_colored_spectra':len({tuple(v[:3]) for v in data['colored']}),'unique_aliases':len({tuple(v[:3]) for v in data['aliases']})}
Path(sys.argv[2]).write_text(json.dumps(out,indent=2)+'\n')
print(out)
