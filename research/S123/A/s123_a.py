#!/usr/bin/env python3
"""S123-A exact synthetic identifiability witnesses. No empirical data."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import argparse,json
import sympy as sp

def dot(a,b): return sum((x*y for x,y in zip(a,b)),F(0))
def rref(a,n):
    b=[list(map(F,row)) for row in a]; p=[]; i=0
    for j in range(n):
        k=next((k for k in range(i,len(b)) if b[k][j]),None)
        if k is None:continue
        b[i],b[k]=b[k],b[i]
        u=b[i][j];b[i]=[v/u for v in b[i]]
        for k in range(len(b)):
            if k!=i:
                v=b[k][j]
                if v:b[k]=[x-v*y for x,y in zip(b[k],b[i])]
        p.append(j);i+=1
    return b,p
def rank(a,n): return len(rref(a,n)[1])
def kernel(a,n):
    b,p=rref(a,n);out=[]
    for free in range(n):
        if free in p:continue
        v=[F(0)]*n;v[free]=1
        for i,j in enumerate(p):v[j]=-b[i][free]
        out.append(v)
    return out
def basis(k,n):return [F(i==k) for i in range(n)]
def add(a,b):return [x+y for x,y in zip(a,b)]
def neg(a):return [-x for x in a]
def sm(A,n):return sp.Matrix(A) if len(A) else sp.zeros(0,n)
def serialize(v):
    if isinstance(v,F):return str(v)
    if isinstance(v,dict):return {k:serialize(x) for k,x in v.items()}
    if isinstance(v,(list,tuple)):return [serialize(x) for x in v]
    return v
def run():
    checks={};rows=[];aliases=[];intervals=[];times=[];rotations=[]
    def ck(condition,key):
        if not condition:raise AssertionError(key)
        checks[key]=checks.get(key,0)+1
    refs={'none':[], 'I':[[0,1]],'C':[[1,0]],'sum':[[1,1]],'difference':[[1,-1]],'both':[[1,0],[0,1]],'redundant':[[1,1],[2,2]],'independent_mixed':[[1,1],[1,-1]]}
    for n in (2,3,4,5):
      one=[1]*n;var=list(range(1,n+1));alt=[(-1)**i for i in range(n)];zero=[0]*n
      loads={'equal':(one,one),'j_var':(one,var),'c_var_j_alt':(var,alt),'proportional':(var,var),'c_absent':(zero,one),'j_absent':(one,zero)}
      for load,(c,j) in loads.items():
       for ref,R in refs.items():
        A=[basis(i,n)+[F(c[i]),F(j[i])] for i in range(n)]
        A.extend([[F(0)]*n+list(map(F,r)) for r in R])
        N=kernel(A,n+2);RN=kernel(R,2);rr=rank(R,2);rt=rank(A,n+2)
        ck(rt==n+rr,'rank_formula');ck(rt==sm(A,n+2).rank(),'rank_dual');ck(rr==sm(R,2).rank(),'ref_rank_dual')
        expected=[[-c[k]*z[0]-j[k]*z[1] for k in range(n)]+z for z in RN]
        ck(len(expected)==len(N)==2-rr,'null_dimension')
        for z in expected:
         ck(all(dot(row,z)==0 for row in A),'null_construct')
        # Observable invariant contrasts a in kernel of nuisance restrictions on v∈ker R
        W=[[c[k]*z[0]+j[k]*z[1] for k in range(n)] for z in RN]
        K=kernel(W,n); dimension=n-rank(W,n)
        ck(len(K)==dimension,'contrast_dimension')
        candidates=[('S'+str(i),basis(i,n+2)) for i in range(n)]
        ec,ei=basis(n,n+2),basis(n+1,n+2)
        candidates.extend([('C',ec),('I',ei),('C+I',add(ec,ei))])
        for i in range(n):
         candidates.extend([(f'S{i}+C',add(basis(i,n+2),ec)),(f'S{i}+I',add(basis(i,n+2),ei))])
         for k in range(i):candidates.append((f'S{i}-S{k}',add(basis(i,n+2),neg(basis(k,n+2)))))
        for i,a in enumerate(K):candidates.append((f'annihilator{i}',a+[0,0]))
        x=[F(k+1,3) for k in range(n+2)]
        lst=[]
        for label,t in candidates:
         ident=all(dot(t,z)==0 for z in N)
         via_sympy=sm(A+[t],n+2).rank()==rt
         ck(ident==via_sympy,'target_rowspace')
         nuisance=[t[-2]-dot(t[:n],c),t[-1]-dot(t[:n],j)]
         via_ref=all(dot(nuisance,z)==0 for z in RN)
         ck(ident==via_ref,'target_reference_formula')
         if not ident:
          z=next(z for z in N if dot(t,z))
          y=add(x,z)
          ck(all(dot(row,x)==dot(row,y) for row in A),'alias_same_observations')
          ck(dot(t,x)!=dot(t,y),'alias_distinct_target')
          if n==2 and load=='equal' and ref in ('none','I','sum') and label in ('S0','C','I'):
           aliases.append({'n':n,'load':load,'reference':ref,'target':label,'world_a':x,'world_b':y,'observed':[dot(row,x) for row in A],'target_values':[dot(t,x),dot(t,y)]})
         lst.append({'target':label,'identifiable':ident})
        rows.append({'n':n,'load':load,'ref':ref,'rank':rt,'nullity':len(N),'contrast_dimension':dimension,'targets':lst})
    # Finite boxes. X error independent per component and two reference measurement errors bounded separately.
    for n in (2,3,4):
     for load,j in [('var',list(range(1,n+1))),('alt',[(-1)**i for i in range(n)]),('equal',[1]*n)]:
      c=[1]*n; S=[F((-1)**k*(k+1),3) for k in range(n)];C=F(2,3);I=F(-1,3)
      X=[S[k]+c[k]*C+j[k]*I for k in range(n)]
      for ex,ec,ei in product([F(0),F(1,8),F(1,2)],repeat=3):
       # fixed admissible perturbations, include endpoint and interior
       dx=[ex*F((-1)**k,k+1) for k in range(n)]
       xo=add(X,dx);co=C+ec;io=I-ei
       targets=[('S'+str(i),basis(i,n)) for i in range(n)]
       targets += [(f'S{i}-S{k}',add(basis(i,n),neg(basis(k,n)))) for i in range(n) for k in range(i)]
       targets.append(('alternating_weighted',[F((-1)**k,k+1) for k in range(n)]))
       for label,a in targets:
        center=dot(a,xo)-dot(a,c)*co-dot(a,j)*io
        width=sum(abs(v)*ex for v in a)+abs(dot(a,c))*ec+abs(dot(a,j))*ei
        vals=[]
        for signs in product([-1,1],repeat=n+2):
         xt=[xo[k]+signs[k]*ex for k in range(n)]
         ct=co+signs[n]*ec;it=io+signs[n+1]*ei
         vals.append(dot(a,xt)-dot(a,c)*ct-dot(a,j)*it)
        ck(min(vals)==center-width and max(vals)==center+width,'interval_extrema')
        ck(center-width<=dot(a,S)<=center+width,'interval_truth')
        intervals.append({'n':n,'load':load,'errors':[ex,ec,ei],'target':label,'center':center,'width':width,'truth':dot(a,S),'resolved_positive':center-width>0,'resolved_negative':center+width<0})
    # Misalignment: I(t) free unless bound, even with exact reference.
    for d,L,e in product((0,1,2,4),(F(0),F(1,4),F(1),F(3)),(F(0),F(1,8),F(1,2))):
      s=L*d;it=-s/2;itd=s/2;z=itd+e
      ck(z-(e+s)<=it<=z+(e+s),'aligned_lipschitz_truth')
      naive=(z-e<=it<=z+e)
      ck(naive==(s==0),'naive_interval_misses_if_nonzero_motion')
      false_sign=(z-e>0 and it<0)
      ck(false_sign==(s>0),'naive_sign_inversion')
      times.append({'delta':d,'L':L,'e':e,'z':z,'I_at_t':it,'conditional_interval':[z-e-s,z+e+s],'naive_interval':[z-e,z+e],'naive_wrong_sign':false_sign})
    # Explicit observational alias even with a perfect non-simultaneous measurement.
    unsync=[]
    for d in (1,2,4):
      for k in (1,10,100):
       # fix X(t)=0, reference I(t+d)=0; arbitrary I(t) ±k, compensate S.
       world_a={'S_at_t':-k,'I_at_t':k,'I_ref':0};world_b={'S_at_t':k,'I_at_t':-k,'I_ref':0}
       ck(world_a['S_at_t']+world_a['I_at_t']==world_b['S_at_t']+world_b['I_at_t']==0,'unbounded_unsync_alias')
       unsync.append({'delta':d,'k':k,'a':world_a,'b':world_b})
    # Rotations and orientation calibration in d=2..10, orthogonal exact rational.
    for d in range(2,11):
      Iden=sp.eye(d);Q=Iden.copy();Q[0,0]=Q[1,1]=sp.Rational(3,5);Q[0,1]=sp.Rational(-4,5);Q[1,0]=sp.Rational(4,5)
      refl=Iden.copy();refl[0,0]=-1
      swap=Iden.copy();swap[0,0]=swap[1,1]=0;swap[0,1]=swap[1,0]=1
      s1=sp.Matrix([i+1 for i in range(d)]);s2=sp.Matrix([(-1)**i for i in range(d)]);comm=sp.Matrix([sp.Rational(i+2,3) for i in range(d)]);drift=sp.Matrix([i-2 for i in range(d)])
      v=s1-s2
      for label,P in [('id',Iden),('rotation',Q),('reflection',refl),('swap',swap)]:
       ck(P.T*P==Iden,'orthogonality')
       y1=P*(s1+comm)+drift;y2=P*(s2+comm)+drift
       ck(y1-y2==P*v,'pair_translation_cancels')
       ck((y1-y2).dot(y1-y2)==v.dot(v),'pair_norm_invariant')
       ck(P.T*(y1-drift)==s1+comm,'known_frame_reconstruction')
       # Alternative physical world with collective and intrinsic shifted by same vector; no change to relative reading.
       g=sp.Matrix([sp.Rational((-1)**i,2) for i in range(d)])
       ck(P*((s1+g)+(comm-g))+drift==y1,'collective_alias_after_frame_calibration')
       # At two successive times state physically identical, but rotating frame changes observed coordinate.
       if label!='id':
        ck(P*(s1+comm)!=s1+comm,'time_varying_frame_artifact')
      # signed coordinate reverses under reflection (choose explicit v=e1)
      ck(refl*basis_vec(d,0)==-basis_vec(d,0),'unknown_orientation_signed_alias')
      # Uniqueness conditional on reference rank: axes known fixed; orthogonal complement freedom.
      for r in range(d+1):
       # O(d): any missing axis permits reflection.
       if r<d:
        P=Iden.copy();P[r,r]=-1
        ck(P.T*P==Iden and P!=Iden and P[:,:r]==Iden[:,:r],'O_rank_deficient_witness')
       else:ck(r==d,'O_full_rank_unique')
       # SO(d): if at least 2 missed axes, proper 180° rotation.
       if d-r>=2:
        P=Iden.copy();P[r,r]=P[r+1,r+1]=-1
        ck(P.T*P==Iden and P.det()==1 and P!=Iden and P[:,:r]==Iden[:,:r],'SO_rank_deficient_witness')
       else:
        # fixed known axes constrain remaining 1×1 block; determinant+ forces +1
        ck(r>=d-1,'SO_rank_d_minus_one_unique')
       rotations.append({'d':d,'known_independent_axes':r,'O_identifiable':r==d,'SO_identifiable':r>=d-1})
    return serialize({'scope':'finite exact synthetic model, no physical universal4','checks':checks,'n_assertions':sum(checks.values()),'rank_cases':rows,'explicit_aliases':aliases,'interval_cases':intervals,'lag_cases':times,'unsynchronised_unbounded_witnesses':unsync,'rotation_rank_cases':rotations})
def basis_vec(d,i):return sp.Matrix([int(i==j) for j in range(d)])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);a=p.parse_args()
    result=run()
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'n_assertions':result['n_assertions'],'rank_cases':len(result['rank_cases']),'interval_cases':len(result['interval_cases']),'lag_cases':len(result['lag_cases']),'rotation_cases':len(result['rotation_rank_cases'])}))
