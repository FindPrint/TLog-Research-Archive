"""Stationary AR controls, exact rational covariance; no physical assertion."""
from fractions import Fraction as F
from itertools import product,combinations
from collections import Counter,defaultdict
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parent

def fr(x):return str(x)
def cov(phi,q,r,k):return q/(1-phi**2)*phi**abs(k)+(r if k==0 else 0)
def csequence(phi,S,psi,R,lags):return tuple(S*phi**k+R*psi**k for k in lags)
def cross(phi,S,lags):return tuple(S*phi**k for k in lags)

def run():
 checks=0;cases=[];counts=Counter();examples={};phis=[F(i,16) for i in range(-15,16)];qs=[F(1,4),F(1),F(4)];rs=[F(0),F(1,8),F(1),F(8)]
 def ck(x):
  nonlocal checks
  assert x;checks+=1
 for p,q,r in product(phis,qs,rs):
  S=q/(1-p*p);g=[cov(p,q,r,k) for k in range(5)]
  ck(S==p*p*S+q)
  for k in range(1,5):ck(g[k]==S*p**k);ck(g[k]==p*(g[k-1]-(r if k==1 else 0)))
  inc=2*(g[0]-g[1]);ck(inc==2*q/(1+p)+2*r)
  ck(inc/g[0]==2*(1-g[1]/g[0]))
  if g[1]:
   rec=g[2]/g[1];ck(rec==p);ck(g[1]/rec==S);ck(g[0]-g[1]/rec==r);ck((g[1]/rec)*(1-rec**2)==q);counts['recovered_phi_q_r']+=1
  else:
   ck(p==0);counts['zero_lag_ratio_undefined']+=1
  ck(cross(p,S,range(5))[0]==S);ck(cross(p,S,range(5))[1]/S==p)
  cases.append(dict(phi=fr(p),q=fr(q),r=fr(r),var_level=fr(g[0]),var_increment=fr(inc),rho1=fr(g[1]/g[0]),gamma2=fr(g[2])))
 for a,b in zip([p for p in phis if p>0],[p for p in phis if p>0][1:]):
  for q in qs:
   ck(cov(a,q,0,0)<cov(b,q,0,0));ck(2*q/(1+a)>2*q/(1+b));counts['fixed_q_opposing_signs']+=1
  for S in qs:
   ck(cov(a,S*(1-a*a),0,0)==cov(b,S*(1-b*b),0,0));ck(2*S*(1-a)>2*S*(1-b));counts['fixed_S_flat_decreasing']+=1
 for p,q in product([p for p in phis if p>0],qs):
  for a,b in zip(rs,rs[1:]):
   ck(cov(p,q,a,1)/cov(p,q,a,0)>cov(p,q,b,1)/cov(p,q,b,0));ck(cov(p,q,a,2)/cov(p,q,a,1)==cov(p,q,b,2)/cov(p,q,b,1));counts['sensor_noise_changes_observed_rho1']+=1
 # Fixed true persistence but instrument noise declining: lag1 rises and variance of increments declines.
 a,b=F(8),F(1,8); p=F(1,2);q=F(1);g0=[cov(p,q,r,0) for r in (a,b)];g1=[cov(p,q,r,1) for r in (a,b)]
 ck(g1[1]/g0[1]>g1[0]/g0[0]);ck(2*(g0[1]-g1[1])<2*(g0[0]-g1[0]));examples['same_phi_noise_drop']={'phi':fr(p),'r':[fr(a),fr(b)],'rho1':list(map(fr,[g1[0]/g0[0],g1[1]/g0[1]])),'variance_level':list(map(fr,g0)),'variance_increment':list(map(fr,[2*(g0[0]-g1[0]),2*(g0[1]-g1[1])]))}
 # Alias in two second moments; lag2 is an independent observable under this model.
 f=[]
 for p in [F(1,4),F(1,3),F(1,2),F(2,3),F(3,4)]:
  S=1/p;q=S*(1-p*p);r=5-S;g=[cov(p,q,r,k) for k in range(3)]
  ck(g[0]==5 and g[1]==1 and r>=0);ck(g[2]/g[1]==p);f.append({'phi':fr(p),'q':fr(q),'r':fr(r),'var':fr(g[0]),'rho1':fr(g[1]/g[0]),'increment_var':fr(2*(g[0]-g[1])),'gamma2':fr(g[2])})
 ck(len({row['gamma2'] for row in f})==5);examples['two_moment_aliases']=f
 # Colored independent noise can exactly exchange identity with latent signal.
 cs=[F(-3,4),F(-1,4),F(1,4),F(3,4)];vs=[F(1,2),F(1),F(2),F(4)];lags=range(17);evenlags=range(0,17,2)
 worlds=list(product(cs,vs,cs,vs));groups=defaultdict(list);even_groups=defaultdict(list)
 for p,S,psi,R in worlds:
  a=csequence(p,S,psi,R,lags);sw=csequence(psi,R,p,S,lags)
  ck(a==sw)
  ck(a[0]==S+R);ck(a[1]==S*p+R*psi)
  ck(a[2]-(p+psi)*a[1]+p*psi*a[0]==0)
  groups[a].append((p,S,psi,R));even_groups[csequence(p,S,psi,R,evenlags)].append((p,S,psi,R))
  cc=cross(p,S,lags);ck(cc[0]==S and cc[1]/cc[0]==p)
  ck(cross(p,S,evenlags)==cross(-p,S,evenlags));
  if p!=psi or S!=R:counts['signal_noise_swap_distinct_world']+=1
 for seq,ws in groups.items():
  if len(ws)>1:counts['single_sensor_alias_sets']+=1
  for a,b in combinations(ws,2):
   counts['single_sensor_alias_pairs']+=1
   ca=cross(a[0],a[1],lags);cb=cross(b[0],b[1],lags)
   ck((ca==cb)==(a[:2]==b[:2]))
   if a[:2]!=b[:2]:
    counts['distinct_latent_alias_pairs']+=1
    if ca!=cb:counts['independent_sensor_distinguishes_pairs']+=1
   # Two copies of same unknown/common error: identical covariance, so second sensor adds no state information.
   ck(csequence(*a,lags)==csequence(*b,lags))
 for seq,ws in even_groups.items():
  for a,b in combinations(ws,2):
   if a[:2]!=b[:2]:
    counts['even_cadence_distinct_latent_alias_pairs']+=1
    ca=cross(a[0],a[1],evenlags);cb=cross(b[0],b[1],evenlags)
    ck((ca==cb)==(abs(a[0])==abs(b[0]) and a[1]==b[1]))
    if ca==cb:counts['even_cadence_alias_persists_cross_sensor']+=1
 examples['colored_swap']={'world_A':['3/4','1','1/4','1'],'world_B':['1/4','1','3/4','1'],'same_observed_covariance_lags_0_16':list(map(fr,csequence(F(3,4),F(1),F(1,4),F(1),lags))),'cross_sensor_lag1':['3/4','1/4']}
 out={'assertions':checks,'white_cases':len(cases),'colored_worlds':len(worlds),'distinct_observed_covariances':len(groups),'distinct_even_covariances':len(even_groups),'counts':dict(counts),'examples':examples,'rows':cases,'scope':'exact conditional covariance in stationary AR(1); full distribution equivalence only for Gaussian components; not a physical CSD or TLog law'}
 return out
if __name__=='__main__':
 d=run();p=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'ar_identifiability.json';p.write_text(json.dumps(d,indent=2,sort_keys=True)+'\n');print(json.dumps({k:v for k,v in d.items() if k!='rows'},sort_keys=True))
