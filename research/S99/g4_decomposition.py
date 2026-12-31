"""Post-hoc algebraic decomposition of S99-A aggregate: no new fit or held gate."""
import sys,csv,json,math
from pathlib import Path
a=list(csv.DictReader(open(sys.argv[1],newline='')))
def comp(x):
 return math.log(3*float(x['binder'])),-int(x['D'])*math.log(float(x['xi_over_L']))
rows=[]
for D in range(2,6):
 for regime in ['hot','critical','cold']:
  g=sorted([x for x in a if int(x['D'])==D and x['regime']==regime],key=lambda x:int(x['L']))
  x,y=g[0],g[-1]
  if any(z['qualified']!='1' or float(z['binder'])<=0 or float(z['xi_over_L'])<=0 for z in (x,y)):
   rows.append(dict(D=D,regime=regime,status='NON_ESTIMABLE_ENDPOINT'));continue
  l0=comp(x);l1=comp(y)
  e0=abs(sum(l0)-math.log(float(x['g4'])));e1=abs(sum(l1)-math.log(float(y['g4'])))
  assert max(e0,e1)<1e-12
  bu=l1[0]-l0[0];xi=l1[1]-l0[1]
  delta=math.log(float(y['g4'])/float(x['g4']))
  assert abs(bu+xi-delta)<1e-12
  rows.append(dict(D=D,regime=regime,status='DESCRIPTIVE_EXACT_IDENTITY',L0=int(x['L']),L1=int(y['L']),g4_0=float(x['g4']),g4_1=float(y['g4']),binder_log_change=bu,xi_over_L_contribution=xi,g4_log_change=delta))
print(json.dumps(dict(scope='post-hoc algebra only; D enters g4 explicitly; not a new gate or independent data',rows=rows),indent=2,sort_keys=True))
