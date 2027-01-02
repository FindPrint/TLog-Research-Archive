from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json,sys
from joint_direction import matmul

def go():
    confirmations=0; rows=[]; schedules=0
    for k in (2,3,4):
      states=list(product(range(k),repeat=2)); n=len(states)
      for name,w in [('uniform',[1]*k),('triangular',list(range(1,k+1))),('geometric',[2**i for i in range(k)])]:
        p=[F(i,sum(w)) for i in w]; pi=[p[x]*p[y] for x,y in states]
        E=[pi[:] for _ in states]
        for r in [F(0),F(1,4),F(1,2),F(1)]:
          P=[[p[u]*(r*(v==x)+(1-r)*p[v]) for u,v in states] for x,y in states]
          Q=[[p[v]*(r*(u==y)+(1-r)*p[u]) for u,v in states] for x,y in states]
          powers=[]
          for A in (P,Q):
            X=A; tables={1:A}
            for ell in range(2,6):
              X=matmul(X,A); tables[ell]=X
              for i,j in product(range(n),repeat=2):
                assert X[i][j]==E[i][j]; confirmations+=1
            powers.append(tables)
          TV=sum(pi[i]*abs(P[i][j]-Q[i][j]) for i,j in product(range(n),repeat=2))/2
          assert (TV==0)==(r==0); confirmations+=1
          for gaps in product([1,2,3],repeat=3):
            # Full observed law is product iff all transition matrices equal
            # in both models (positive pi and stationarity at every sampled time).
            matrix_agreement=all(powers[0][g]==powers[1][g] for g in gaps)
            expect=(r==0 or min(gaps)>=2)
            assert matrix_agreement==expect; confirmations+=1; schedules+=1
          # For a single adjacent pair, the other observations factor pi.
          assert powers[0][2]==powers[1][2]==powers[0][3]==powers[1][3]==E
          confirmations+=1
          rows.append({'k':k,'p':name,'rho':str(r),'n':4,'duration':6,'even_risk':'1/2','irregular_risk':str((1-TV)/2),'tv_pair':str(TV)})
    return dict(checks=confirmations,schedules=schedules,rows=rows,scope='known finite stationary copy mechanism, exact distribution only')
if __name__=='__main__':
    r=go(); Path(sys.argv[1]).write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');print(r['checks'],r['schedules'],len(r['rows']))
