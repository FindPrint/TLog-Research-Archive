#!/usr/bin/env python3
"""Independent exact check of Gaussian Takens covariance; no import of original."""
import json,hashlib,itertools,collections
from fractions import Fraction as Q
from pathlib import Path
P=Path(__file__).resolve().parent.parent;C=collections.Counter()
def ck(k,x):
 if not bool(x):raise AssertionError(k)
 C[k]+=1
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
for l in (P/'SHA256SUMS_EMBEDDING.txt').read_text().splitlines():
 h,f=l.split(maxsplit=1);ck('manifest',sha(P/f)==h)
for l in (P/'GEL_EMBEDDING.sha256').read_text().splitlines():
 h,f=l.split(maxsplit=1);ck('gel',sha(P/Path(f).name)==h)
o=json.loads((P/'embedding.json').read_text())
ck('replay_exact',(P/'embedding.json').read_bytes()==(P/'embedding_replay.json').read_bytes())
def bareiss(A):
 a=[r.copy() for r in A];n=len(a);den=Q(1);sgn=1
 if n==1:return a[0][0]
 for k in range(n-1):
  if a[k][k]==0:
   j=next((j for j in range(k+1,n) if a[j][k]),None)
   if j is None:return Q(0)
   a[k],a[j]=a[j],a[k];sgn=-sgn
  pivot=a[k][k]
  for i in range(k+1,n):
   for j in range(k+1,n):a[i][j]=(pivot*a[i][j]-a[i][k]*a[k][j])/den
  for i in range(k+1,n):a[i][k]=0
  den=pivot
 return sgn*a[-1][-1]
def rank(A):
 a=[r.copy() for r in A];n=len(a);r=0
 for k in range(n):
  ix=next((i for i in range(r,n) if a[i][k]),None)
  if ix is None:continue
  a[r],a[ix]=a[ix],a[r];u=a[r][k];a[r]=[x/u for x in a[r]]
  for i in range(r+1,n):
   v=a[i][k];a[i]=[x-v*y for x,y in zip(a[i],a[r])]
  r+=1
 return r
grid=list(itertools.product(range(1,11),range(1,5),[Q(-3,4),Q(-1,2),Q(0),Q(1,4),Q(1,2),Q(3,4),Q(15,16)],[Q(1,4),Q(1),Q(4)]))
ck('grid_count',len(grid)==o['gaussian_configurations']==len(o['rows'])==840)
cnt=collections.Counter();original_count=0
for r,(m,tau,phi,q) in zip(o['rows'],grid):
 ck('row_parameters',(r['m'],r['tau'],Q(r['phi']),Q(r['q']))==(m,tau,phi,q))
 S=q/(1-phi*phi);z=phi**tau
 A=[[S*z**abs(i-j) for j in range(m)] for i in range(m)]
 # Independent transform B to one initial AR sample + independent lagged increments.
 B=[[Q(int(i==j))-(z if i==j+1 else Q(0)) for j in range(m)] for i in range(m)]
 for i in range(m):
  for j in range(m):
   v=sum(B[i][k]*A[k][l]*B[j][l] for k in range(max(0,i-1),i+1) for l in range(max(0,j-1),j+1))
   ck('innovation_congruence',v==(S if i==j==0 else S*(1-z*z) if i==j else 0))
 d=bareiss(A)
 ck('determinant_exact',d==Q(r['det'])==S**m*(1-z*z)**(m-1)>0)
 ck('exact_rank',rank(A)==r['full_support_rank']==m)
 for k in range(1,m+1):ck('positive_leading_minor',bareiss([rr[:k] for rr in A[:k]])>0)
 ck('reference_sign',r['relative4_sign']==(1 if m>4 else -1 if m<4 else 0))
 cnt['dimensions_below4' if m<4 else 'dimensions_equal4' if m==4 else 'dimensions_above4']+=1;original_count+=2+m
for phi,tau,m in itertools.product((Q(-1),Q(1)),range(1,5),range(2,11)):
 z=phi**tau;A=[[z**abs(i-j) for j in range(m)] for i in range(m)]
 ck('deterministic_zero_det',bareiss(A)==0);ck('deterministic_rank1',rank(A)==1)
 for i in range(m):
  for j in range(m):ck('rank1_outer_product',A[i][j]==z**i*z**j)
 cnt['deterministic_rank1']+=1;original_count+=1+m*m
ck('reported_counts',dict(cnt)==o['counts']);ck('original_assertions',original_count==o['assertions']==9444)
out={'all_passed':True,'assertions':sum(C.values()),'checks':dict(C),'counts':dict(cnt),'scope':'independent fraction-free Bareiss determinant, rank via pivoting, innovations congruence, exact stored rows, seal and replay; no finite estimator or physical D inference'}
Path(__file__).with_name('review_I.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(out)
