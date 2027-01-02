"""Exact Gaussian-delay covariance and ambient rank controls."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from collections import Counter
import json,sys
R=Path(__file__).resolve().parent

def det(a):
 a=[list(r) for r in a];v=F(1);m=len(a)
 for i in range(m):
  p=next((j for j in range(i,m) if a[j][i]),None)
  if p is None:return F(0)
  if p!=i:a[i],a[p]=a[p],a[i];v=-v
  d=a[i][i];v*=d
  for j in range(i+1,m):
   f=a[j][i]/d
   for k in range(i,m):a[j][k]-=f*a[i][k]
 return v

def mat(m,S,c):return [[S*c**abs(i-j) for j in range(m)] for i in range(m)]
def run():
 out=[];checks=0;c=Counter()
 for m,tau,phi,q in product(range(1,11),range(1,5),[F(-3,4),F(-1,2),F(0),F(1,4),F(1,2),F(3,4),F(15,16)],[F(1,4),F(1),F(4)]):
  S=q/(1-phi*phi);z=phi**tau;A=mat(m,S,z);d=det(A);theory=S**m*(1-z*z)**(m-1)
  assert d==theory>0;checks+=2
  for k in range(1,m+1):
   assert det([row[:k] for row in A[:k]])>0;checks+=1
  c['dimensions_below4' if m<4 else 'dimensions_equal4' if m==4 else 'dimensions_above4']+=1
  out.append({'m':m,'tau':tau,'phi':str(phi),'q':str(q),'det':str(d),'full_support_rank':m,'relative4_sign':int(m>4)-int(m<4)})
 for phi,tau,m in product([F(-1),F(1)],range(1,5),range(2,11)):
  z=phi**tau;A=mat(m,F(1),z);assert det(A)==0;checks+=1
  # all columns equal up to ± sign and first nonzero: rank 1
  assert all(A[i][j]==z**j*A[i][0] for i in range(m) for j in range(m));checks+=m*m;c['deterministic_rank1']+=1
 return {'assertions':checks,'gaussian_configurations':len(out),'counts':dict(c),'rows':out,'scope':'nondegenerate stationary Gaussian Takens delay vector ambient support dimension; not finite LB estimation or physical spatial dimension'}
if __name__=='__main__':
 o=run();p=Path(sys.argv[1]) if len(sys.argv)>1 else R/'embedding.json';p.write_text(json.dumps(o,indent=2,sort_keys=True)+'\n');print({k:v for k,v in o.items() if k!='rows'})
