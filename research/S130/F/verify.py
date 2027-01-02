"""Independent exact enumeration of Rademacher trace and covariance; independent JSON re-aggregation."""
import itertools as it,json,sys
from fractions import Fraction as F
from pathlib import Path
from collections import defaultdict
def main():
 z=json.loads(Path(sys.argv[1]).read_text())
 n=0
 def check(c):
  nonlocal n
  assert c;n+=1
 witnesses=[]
 for d,a,b in it.product((2,3,4,5),(F(1,8),F(1,4),F(3,8)),(F(-1,4),F(0),F(1,4))):
  # Strict diagonal dominance ensures SPD, and traces differ by 1/2.
  A=[[F(2) if i==j else (a if abs(i-j)==1 else F(0)) for j in range(d)] for i in range(d)]
  B=[[F(5,2) if i==j else (b if abs(i-j)==1 else F(0)) for j in range(d)] for i in range(d)]
  zs=list(it.product((-1,1),repeat=d))
  def q(M,u):return sum(u[i]*M[i][j]*u[j] for i in range(d) for j in range(d))/d
  X=[q(A,u) for u in zs];Y=[q(B,u) for u in zs]
  E=lambda t:sum(t)/len(t)
  def V(t):
   m=E(t);return E([(x-m)**2 for x in t])
  C=E([(x-E(X))*(y-E(Y)) for x,y in zip(X,Y)])
  expected=lambda M: sum(M[i][i] for i in range(d))/d
  off=lambda P,Q: F(2,d*d)*sum(P[i][j]*Q[i][j] for i in range(d) for j in range(d) if i!=j)
  sep=[y-x for x in X for y in Y];pair=[y-x for x,y in zip(X,Y)]
  check(E(X)==expected(A));check(E(Y)==expected(B));check(E(sep)==E(pair)==F(1,2))
  check(V(X)==off(A,A));check(V(Y)==off(B,B));check(C==off(A,B));check(V(sep)==V(X)+V(Y));check(V(pair)==V(sep)-2*C)
  if b<0:check(V(pair)>V(sep))
  elif b>0:check(V(pair)<V(sep))
  else:check(V(pair)==V(sep))
  witnesses.append({'d':d,'a':str(a),'b':str(b),'paired_var':str(V(pair)),'separate_var':str(V(sep)),'covariance':str(C)})
 rows=z['rows']; agg=defaultdict(list)
 for r in rows:
  check(abs(r['lo']-(r['est']-r['radius']))<1e-12);check(abs(r['hi']-(r['est']+r['radius']))<1e-12)
  check(r['cover']==(r['lo']<=r['delta']<=r['hi']))
  s=int(r['lo']>0)-int(r['hi']<0);check(s==r['sign']);check(r['wrong']==bool(s and s!=r['truth']))
  agg[(r['k'],r['scope'],r['method'])].append(r)
 for s in z['summary']:
  v=agg[(s['k'],s['scope'],s['method'])];check(s['n']==len(v));check(s['cover']==sum(r['cover'] for r in v));check(s['sign_certified']==sum(r['sign']!=0 for r in v));check(s['wrong']==sum(r['wrong'] for r in v));check(abs(s['mae']-sum(abs(r['est']-r['delta']) for r in v)/len(v))<1e-12)
 out=dict(assertions=n,exact_witnesses=len(witnesses),rows=len(rows),witnesses=witnesses)
 Path(sys.argv[2]).write_text(json.dumps(out,indent=2)+'\n')
 print({k:v for k,v in out.items() if isinstance(v,int)})
if __name__=='__main__':main()
