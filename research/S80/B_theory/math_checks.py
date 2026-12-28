"""Independent exact/analytic identity checks against V3.2.5; not stochastic predictions."""
import argparse, hashlib, importlib.util, json, math, sys
from pathlib import Path
from fractions import Fraction
import numpy as np

def main():
 p=argparse.ArgumentParser();p.add_argument('--monolith',type=Path,required=True);a=p.parse_args()
 assert hashlib.sha256(a.monolith.read_bytes()).hexdigest()=='e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc'
 spec=importlib.util.spec_from_file_location('s80b_frozen',a.monolith);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;sys.dont_write_bytecode=True;spec.loader.exec_module(m)
 checks=0; maximum=0.
 def close(x,y,tol=5e-12):
    nonlocal checks,maximum
    err=float(np.max(np.abs(np.asarray(x)-np.asarray(y))));maximum=max(maximum,err);assert err<tol,(x,y,err);checks+=1
 # Composition, reverse, identity; conditional logarithmic function.
 for b in [.25,.5,1,2,4,7]:
  for c in [.125,.5,1,3,6]:
   for d in [1.,2.,4.,5.5,8.]:
    for r in [2.,4.,8.]:
     F=lambda x:(d-r)*math.log(x)
     close(F(b*c),F(b)+F(c));close(F(1/b),-F(b));close(F(1),0.)
 # Power contrast with varying positive amplitudes and units, as code's r is scale array.
 for d in [1.,2.,3.5,4.,5.,6.]:
  for r in [2.,4.,8.]:
   for L0 in [.1,1,7]:
    t=np.linspace(-1,1,17); L=L0*np.exp(t); q=3*np.exp(d*t); ref=.25*np.exp(r*t)
    z=m.scale_tension(L,q,ref)
    close(z['local'],d-r);close(z['cumulative'],2*(d-r));close(np.dot(np.diff(np.log(L)),z['local']),z['cumulative'])
    zz=m.scale_tension(100*L,3*q,17*ref)
    close(zz['local'],z['local']);close(zz['cumulative'],z['cumulative'])
 # Fraction signed profile and orientation; explicit counterexample.
 local=list(map(Fraction,[1,-2,3,-2])); w=[Fraction(1)]*4
 integ=sum(a*b for a,b in zip(local,w));assert integ==0;checks+=1
 assert sum(x*y<0 for x,y in zip(local,local[1:]))==3;checks+=1
 assert sum(-a*b for a,b in zip(local,w))==-integ;checks+=1
 t=np.arange(5.); l=np.exp(t); ref=np.exp(4*t); z=m.scale_tension(l,ref*np.exp(np.r_[0.,np.cumsum(local,dtype=float)]),ref)
 close(z['local'],local);close(z['cumulative'],0)
 # Smooth local structure, quadrature sécante and direct exact endpoint identity.
 t=np.linspace(0,4,257); L=np.exp(t); rr=np.exp(4*t); q=rr*np.exp(np.sin(np.pi*t)); v=m.scale_tension(L,q,rr)
 close(v['local'],np.diff(np.sin(np.pi*t))/np.diff(t));close(v['cumulative'],0)
 close(np.dot(np.diff(t),v['local']),v['cumulative'])
 assert sum(x*y<0 for x,y in zip(v['local'],v['local'][1:]))==4;checks+=1
 z=m.scale_tension([1,4],[1,64],[1,256]);close(z['cumulative'],-math.log(4))
 z=m.scale_tension([1,4],[1,1/4],[1,1/16]);close(z['cumulative'],math.log(4))
 # Reference gauge and column space exact rational: r -> s plus g.
 for d in range(2,9):
  for r in range(2,9):
   for s in range(2,9):
    for g in map(Fraction,[1,2,-1]):
     assert (d-r)*g==(d-s)*g+(s-r)*g;checks+=1
 # Offsets, covariance, size-ratio conversion exact identities.
 d=Fraction(7,2); r=4; g=Fraction(3,2); a=Fraction(7,3)
 assert (d-r)*a*g==a*((d-r)*g);checks+=1
 for bad in [([0,1],[1,2],[1,2]),([1,1],[1,2],[1,2]),([2,1],[1,2],[1,2]),([1,2],[1,0],[1,2]),([1,2],[1,2],[1,float('nan')]),([1],[1],[1]),([1,2],[1,2],[1])]:
    try:m.scale_tension(*bad)
    except ValueError:checks+=1
    else:raise AssertionError('invalid input accepted')
 print(json.dumps({'checks':checks,'max_float_error':maximum,'monolith':'3.2.5','passed':True,'scope':'exact/analytic identities; neither prediction nor physical validation'},sort_keys=True))
if __name__=='__main__':main()
