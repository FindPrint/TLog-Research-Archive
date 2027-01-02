#!/usr/bin/env python3
"""Independent audit from reported exact values and algebraic characterisations.
Does not import s123_a.py or use its elimination implementation."""
from fractions import Fraction as F
from pathlib import Path
from itertools import product
import argparse,json,re

def rank2(rows):
    nonzero=[r for r in rows if any(r)]
    if not nonzero:return 0
    x,y=nonzero[0]
    return 2 if any(x*v-y*u for u,v in nonzero[1:]) else 1
def belongs(v,rows):
    return rank2(rows+[v])==rank2(rows)
def loadings(n,label):
    if label=='equal':return [1]*n,[1]*n
    if label=='j_var':return [1]*n,list(range(1,n+1))
    if label=='c_var_j_alt':return list(range(1,n+1)),[(-1)**i for i in range(n)]
    if label=='proportional':return list(range(1,n+1)),list(range(1,n+1))
    if label=='c_absent':return [0]*n,[1]*n
    if label=='j_absent':return [1]*n,[0]*n
    if label=='var':return [1]*n,list(range(1,n+1))
    if label=='alt':return [1]*n,[(-1)**i for i in range(n)]
    raise ValueError(label)

def dd(a,b):return sum(x*y for x,y in zip(a,b))
def coeff(label,n):
    a=[0]*n
    if label=='alternating_weighted':return [F((-1)**k,k+1) for k in range(n)]
    if re.match(r'^S[0-9]+-S[0-9]+$',label):
        i,j=map(int,re.findall(r'\d+',label));a[i]=1;a[j]=-1;return a
    a[int(re.search(r'S(\d+)',label).group(1))]=1;return a

def verify(r):
    refs={'none':[], 'I':[[0,1]],'C':[[1,0]],'sum':[[1,1]],'difference':[[1,-1]],'both':[[1,0],[0,1]],'redundant':[[1,1],[2,2]],'independent_mixed':[[1,1],[1,-1]]}
    checks={}
    def ck(v,k):
        assert v,k
        checks[k]=checks.get(k,0)+1
    for row in r['rank_cases']:
      n=row['n'];c,j=loadings(n,row['load']);R=refs[row['ref']];rr=rank2(R)
      ck(row['rank']==n+rr and row['nullity']==2-rr,'rank')
      # image dimension of map t↦(c·t,j·t) modulo row space of R
      expected=n-(rank2(R+list(map(list,zip(c,j))))-rr)
      ck(row['contrast_dimension']==expected,'contrast_dimension')
      invariants=0
      for t in row['targets']:
       name=t['target']
       if name.startswith('annihilator'):
        ck(t['identifiable'],'annihilator');invariants+=1;continue
       a=coeff(name,n) if name.startswith('S') else [0]*n
       C=1 if name=='C' or '+C' in name or name=='C+I' else 0
       I=1 if name=='I' or '+I' in name else 0
       ck(t['identifiable']==belongs([C-dd(a,c),I-dd(a,j)],R),'target')
      ck(invariants==expected,'basis_count')
    for z in r['explicit_aliases']:
      n=z['n'];a=list(map(F,z['world_a']));b=list(map(F,z['world_b']));y=list(map(F,z['observed']))
      obs=lambda w:[w[i]+w[-2]+w[-1] for i in range(n)]+[u*w[-2]+v*w[-1] for u,v in refs[z['reference']]]
      ck(obs(a)==obs(b)==y,'alias_observed')
      idx=int(z['target'][1:]) if z['target'].startswith('S') else {'C':-2,'I':-1}[z['target']]
      ck(a[idx]!=b[idx] and [a[idx],b[idx]]==list(map(F,z['target_values'])),'alias_target')
    for row in r['interval_cases']:
      n=row['n'];c,j=loadings(n,row['load']);ex,ec,ei=map(F,row['errors']);a=coeff(row['target'],n)
      S=[F((-1)**k*(k+1),3) for k in range(n)];center=dd(a,S)+sum(a[k]*ex*F((-1)**k,k+1) for k in range(n))-dd(a,c)*ec+dd(a,j)*ei
      e=sum(abs(v*ex) for v in a)+abs(dd(a,c)*ec)+abs(dd(a,j)*ei)
      ck([center,e,dd(a,S)]==[F(row[x]) for x in ('center','width','truth')],'interval_reconstruction')
      ck(row['resolved_positive']==(center-e>0) and row['resolved_negative']==(center+e<0),'sign_gate')
    for row in r['lag_cases']:
      x=F(row['z']);y=F(row['I_at_t']);L=F(row['L']);e=F(row['e']);d=row['delta']
      ck(list(map(F,row['conditional_interval']))==[x-e-L*d,x+e+L*d],'lag_bound')
      ck(x-e-L*d<=y<=x+e+L*d,'lag_truth')
      ck(row['naive_wrong_sign']==(x-e>0 and y<0),'naive_gate')
    for row in r['rotation_rank_cases']:
      d=row['d'];rnk=row['known_independent_axes']
      ck(row['O_identifiable']==(rnk==d) and row['SO_identifiable']==(rnk>=d-1),'orientation_rank')
    # Predeclared out-of-support error witness: sign opposite despite nominal resolution.
    x=F(1,4);I=F(0);z=F(1);e=F(1,8)
    lo,hi=x-z-e,x-z+e
    ck(hi<0 and x-I>0 and not lo<=x-I<=hi,'unqualified_reference_wrong_sign')
    # Unknown orientation with same observations, opposite intrinsic signed pair,
    # including proper orientation (180 degrees on two axes), not just reflections.
    witnessed=[]
    for d in range(2,11):
      for determinant in ('O','SO'):
       signs=[-1]+([-1] if determinant=='SO' else [1])+[1]*(d-2)
       S_a=[F(k+1,2) for k in range(d)];T_a=[F(0)]*d
       S_b=[u*v for u,v in zip(signs,S_a)];T_b=[u*v for u,v in zip(signs,T_a)]
       Y_a=S_a;Y_b=[u*v for u,v in zip(signs,S_b)]
       ck(Y_a==Y_b and T_a==T_b,'orientation_observation_alias')
       ck(S_a[0]-T_a[0]==-(S_b[0]-T_b[0]),'orientation_signed_target_alias')
       ck(dd(S_a,S_a)==dd(S_b,S_b),'orientation_norm_target_identical')
       witnessed.append({'d':d,'group':determinant,'sign_first_coordinate':[str(S_a[0]),str(S_b[0])]})
    return {'independent_checks':checks,'n_assertions':sum(checks.values()),'outside_reference_support':{'observed_x':str(x),'true_I':str(I),'reference_z':str(z),'declared_error':str(e),'wrong_interval':[str(lo),str(hi)],'actual_target':str(x-I)},'unknown_orientation_aliases':witnessed}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('result',type=Path);p.add_argument('audit',type=Path);a=p.parse_args();out=verify(json.loads(a.result.read_text()));a.audit.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(out['n_assertions'])
