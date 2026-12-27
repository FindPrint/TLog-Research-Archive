"""Analytical controls only. No experimental data/model or source engine executed."""
import math,json,itertools,hashlib,random
from fractions import Fraction as Q
from pathlib import Path
R=Path(__file__).parent
reg=json.loads((R/'H7_REGISTRY.json').read_text())
counts={};findings={}
def ck(k,x):
 assert x,k;counts[k]=counts.get(k,0)+1
# no change of numeric model when fields, weights, transformations and order are unchanged
H4=reg['native_classes'];H5=reg['H5_literal_groups'];H7=reg['H7_literal_groups']
for i,j in ((1,2),(2,3),(3,5),(4,6)):
 ck('literal_partition',H4[f'C{i}']==H5[f'H5-{i}']==H7[f'H7-{j}'])
ck('literal_partition',not H5['H5-5']and all(not H7[f'H7-{i}']for i in (1,4,7)))
keys=sum(list(H4.values()),[]);rng=random.Random(74007)
for k in range(64):
 x={n:Q(rng.randint(-100,100),17)for n in keys};weights={n:Q(rng.randint(1,25),13)for n in keys};valid={n:rng.random()>.1 for n in keys}
 def weighted(groups):
  return [[(n,x[n]*weights[n])for n in g if valid[n]]for g in groups]
 a=weighted(H4.values());b=weighted(H5.values())[:4];c=weighted([H7[f'H7-{i}']for i in (2,3,5,6)])
 ck('literal_partition',a==b==c)
 # same features => identical fixed linear score; no assertion about refitted/reweighted models
 ck('literal_partition',sum(v for g in a for n,v in g)==sum(v for g in b for n,v in g)==sum(v for g in c for n,v in g))
for n,d,r in itertools.product((1,2,8,64,128,1024),(-1.,1.,2.,3.999,4.,4.001,8.),(2.,4.,8.)):
 t=(d-r)*math.log(n)
 sg=lambda a:(a>0)-(a<0)
 ck('tlog_sign',sg(t)==(0 if n==1 else sg(d-r)))
 if n>1:
  ck('tlog_sign',sg((d-r)*math.log(2*n))==sg(t));ck('tlog_sign',math.isclose(t/math.log(n),d-r,abs_tol=1e-14))
for d0,d1,n0,n1 in itertools.product((1,3.7,6),(1.2,4,8),(8,64),(16,256)):
 a=(d1-4)*math.log(n1)-(d0-4)*math.log(n0)
 ck('tlog_decomp',math.isclose(a,(d1-d0)*math.log(n1)+(d0-4)*(math.log(n1)-math.log(n0)),abs_tol=1e-12))
# explicit algebraic boundedness and admissibility, NOT empirical proof of every estimator bound.
for n in (10,20,40,64,99,100,128,256):
 for nd in (0,n-2):
  d=math.log(n)/(math.log(n)+math.log(n/(n+.4*nd)))
  ck('bounded_petrosian',1<=d<2)
 ck('sevcik_bound',1+math.log(math.sqrt(1+(n-1)**2))/math.log(2*(n-1))<2)
 if n<100:ck('D2_native_bound',2*math.log10(n)<4)
for h in (Q(1,100),Q(1,2),Q(99,100)):ck('DFA_native_bound',Q(101,100)<=2-h<=Q(199,100)<4)
for b in (1,1.5,2,2.5,3):ck('spectral_conditional_bound',1<=(5-b)/2<=2<4)
for m in (1,2,3,4,8):
 for rank in range(1,m+1):
  ck('PCA_count_bound',rank<=m)
  if m<=4:ck('PCA_count_bound',rank-4<=0)
# circle doubling is uniformly expanding; bounded orbit, no position escape.
# rational orbit used only to illustrate boundedness; dynamical exponent derived analytically.
x=Q(1,7);orbit=[]
for k in range(40):
 orbit.append(x);x=(2*x)%1;ck('bounded_expanding',0<=x<1)
for k in (1,2,3,10,50):ck('bounded_expanding',math.isclose(math.log(2**k)/k,math.log(2),abs_tol=1e-14))
# translation: derivative identity, no exponential sensitivity, exact unbounded drift.
for k in (1,10,100,10000):
 x0=Q(1,7);e=Q(1,10**6);a=x0+k;b=x0+e+k;ck('regular_escape',a>k and b-a==e)
# identical support interval/geometric curve for different relaxation rates, time parameter differs.
for a in (Q(1,1000),Q(1,10),Q(1),Q(10)):
 # x(t)=exp(-a t), image (0,1], Lyapunov -a, decay e-fold time τ=1/a.
 ck('rate_geometry',a*(1/a)==1)
 for x in (Q(1,2),Q(1,4),Q(3,4)):
  t=-math.log(float(x))/float(a);ck('rate_geometry',math.isclose(math.exp(-float(a)*t),float(x),rel_tol=1e-14))
# same finite prefix, distinct future; demonstrates no universal confinement certificate from prefix.
for k in range(64):ck('prefix_alias',min(k,63)==k)
for k in (64,128,1024):ck('prefix_alias',min(k,63)!=k)
# same observations on finite horizon with unknown multiplicative gain, different latent paths:
for t in range(8):
 xa=Q(2)**t;xb=Q(1);g=Q(1)/xa;ck('instrument_alias',g*xa==xb)
# hidden orthogonal coordinate, exact same observed x with different latent properties.
for t in range(32):ck('hidden_axis_alias',(t%4, t)[0]==(t%4,0)[0])
# exact shared algebraic fields preserve redundancy despite semantic regrouping.
for d,b in itertools.product((Q(5,4),Q(3,2),Q(7,4)),(Q(1),Q(3,2),Q(2),Q(3))):
 H=2-d;ds=(5-b)/2;ck('algebraic_dependencies',d+H==2 and 2*ds+b==5)
findings={'literal_group_equivalence':'H5 and literal H7 merely relabel the same 29 coordinates; no numerical gain without a different feature transform, weighting, model or additional observation.',
'Tlog':'For n>1 sign equals sign(d−r); n=1 degeneracy; n/w metadata distinct from physical scale. With fixed d/n comparison sign unchanged. Native D2 available plateau d≤2 log10 n; n<100 cannot cross 4 by this rule. F3 Higuchi clip [1,2] and conditional spectral dimension [1,2] guarantee negative sign at r4 for n>1.',
'bounded_chaos':'analytic continuous circle doubling has derivative 2 and positive exponent ln2 yet bounded representatives; finite rational example not itself proof of asymptotic chaos.',
'regular_escape':'f(x)=x+1 on R has derivative 1, exponent 0, unbounded positions.',
'response_geometry':'different relaxation rates share the image of the state trajectory; response time changes with rate.',
'prefix_and_sensor_alias':'finite prefixes or identical gain-distorted observation cannot determine future escape/latent mechanism absent independent constraints.'}
out={'checks':counts,'total_assertions':sum(counts.values()),'results':findings,'scope':'exact arithmetic, elementary analytical constructions; not empirical TLog validation','registry_sha256':hashlib.sha256((R/'H7_REGISTRY.json').read_bytes()).hexdigest()}
(R/'ANALYTIC_CONTROLS.json').write_text(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2)+'\n');print(out['total_assertions'],'PASS')
