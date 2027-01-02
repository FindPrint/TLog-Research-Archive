"""Exact scale-coordinate relation and independent finite-t quadrature."""
from fractions import Fraction as F
from collections import Counter,defaultdict
from itertools import product
from pathlib import Path
from scipy.integrate import quad
from scipy.special import gamma
import math,json
R=Path(__file__).resolve().parent
def fmt(x):return str(x.numerator) if x.denominator==1 else str(x)
def sign(x):return int(x>0)-int(x<0)
def profiles(D):
 return {'iso1':[1]*D,'iso2':[2]*D,'iso4':[4]*D,'half2_4':[2]*(D-D//2)+[4]*(D//2),'cyclic1_2_4':[[1,2,4][j%3] for j in range(D)]}
def weights(D):
 return {'neg':[F(-1,2)]*D,'zero':[F(0)]*D,'pos':[F(1,2)]*D,'alternating':[F((-1)**(j+1),2) for j in range(D)]}
def norm(a,b,c=1):return 2/a*c**(-(1+b)/a)*gamma((1+b)/a)
def direct_factor(a,b,t,c=1):
 # log-coordinates, truncated tails with explicit exponential decay; finite domain
 # integration chosen to avoid oscillatory or singular raw endpoint.
 lo=-80.;hi=8.
 v,err=quad(lambda x:2*math.exp((1+b)*x-t*c*math.exp(a*x)),lo,hi,epsabs=1e-10,epsrel=1e-10,limit=250)
 return v,err
def moment(s,T):
 if s==0:return math.log(T)
 return math.expm1(float(s)*math.log(T))/float(s)
def main():
 checks=0
 def ck(ok):
  nonlocal checks
  assert ok
  checks+=1
 cases=[]; tally=Counter(); aliases=defaultdict(set);qual=Counter();qs=[F(0),F(1,3),F(1,2),F(1),F(2),F(3)]
 for D in range(1,11):
  for name,av in profiles(D).items():
   for w,bv in weights(D).items():
    H=sum(F(1,a) for a in av);B=sum(b/a for a,b in zip(av,bv));HW=H+B;ck(HW>0)
    for p in [3,4,5,6,8]:
     W=F(p-2,2);rg=F(p,p-2);y=F(p,2)-W*H;ck(y==W*(rg-H))
     qmatch=rg-1+B
     qual['qmatch_admissible' if qmatch>=0 else 'qmatch_negative']+=1
     aliases[fmt(rg)].add((D,name,w,p))
     if qmatch>=0:
      ret=qmatch+1-B;ck(ret==rg);ck(sign(H-rg)==sign(H-ret))
     for q in qs:
      ret=q+1-B;s=q+1-HW
      ck(ret-H==s)
      ck(rg-ret==qmatch-q)
      sr=sign(H-rg);sm=sign(H-ret)
      tally['same' if sr==sm else 'opposite' if sr*sm==-1 else 'one_zero']+=1
      cases.append(dict(D=D,profile=name,weight=w,p=p,q=fmt(q),H=fmt(H),B=fmt(B),HW=fmt(HW),RG=fmt(rg),RET=fmt(ret),RG_sign=sr,RET_sign=sm))
 # Isotropic reference in spatial D and extra per-direction length relationship
 for D,a,p in product(range(1,11),(1,2,4),(3,4,5,6,8)):
  H=F(D,a);r=F(p*a,p-2);w=F(p-2,2)
  ck(a*w*(H-F(p,p-2))==w*(D-r))
 # Quadrature independent of Gamma formula on fixed nontrivial mixed profiles.
 errmax=0.;momerr=0.;qpts=0;mp=0
 for D in (1,3,6,10):
  for nam,av in profiles(D).items():
   bv=weights(D)['alternating'];H=sum(F(1,a) for a in av);B=sum(b/a for a,b in zip(av,bv));HW=H+B
   n=math.prod(norm(a,float(b),1+j/10) for j,(a,b) in enumerate(zip(av,bv)))
   for t in (.5,1,2,4):
    vals=[direct_factor(a,float(b),t,1+j/10)[0] for j,(a,b) in enumerate(zip(av,bv))]
    true=n*t**(-float(HW));rel=abs(math.prod(vals)/true-1);errmax=max(errmax,rel);ck(rel<1e-8);qpts+=1
   for q in [F(0),F(1),F(2)]:
    s=q+1-HW
    for T in (2,4,16):
     v=quad(lambda t:t**float(q-HW),1,T,epsabs=1e-10,epsrel=1e-10)[0]
     rel=abs(v/moment(s,T)-1);momerr=max(momerr,rel);ck(rel<1e-8);mp+=1
     # Gap always decreases finite-window moment; asymptote finite for every tested q,H_w.
     gap=quad(lambda t:t**float(q-HW)*math.exp(-.2*t),1,math.inf,epsabs=1e-10)[0]
     finite=quad(lambda t:t**float(q-HW)*math.exp(-.2*t),1,T)[0]
     ck(math.isfinite(gap) and 0<finite<gap and finite<v)
 return {'assertions':checks,'fixed_cases':len(cases),'qualifications':dict(qual),'sign_comparison':dict(tally),'quadrature_points':qpts,'moment_points':mp,'max_heat_rel_error':errmax,'max_moment_rel_error':momerr,'examples':[c for c in cases if (c['D'],c['profile'],c['weight'],c['p'],c['q']) in [(4,'iso2','zero',4,'1'),(3,'iso2','zero',6,'1/2'),(6,'iso2','zero',3,'2'),(2,'iso2','zero',6,'1'),(4,'half2_4','zero',4,'1'),(4,'iso2','pos',4,'1')]],'cases':cases,'scope':'Exact anisotropic Gaussian scaling and mathematical return moments only; no interacting physical validation.'}
if __name__=='__main__':print(json.dumps(main(),indent=2,sort_keys=True))
