"""S134-A structural and prospective multireference simultaneous signs."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import json,hashlib,argparse,math,itertools,collections
from pathlib import Path
from fractions import Fraction as F
import numpy as np
from scipy.stats import norm,chi2
from scipy.optimize import linprog
SEED=1349185;ALPHA=.05
PROTO='a16c618c650616ee586603d5d84f110b6a73834d3d22320e46f9fb2aa185d4c9'
A=np.array([[1.,0.,0.]]*10+[[1.,-2.,1.],[1.,-2.,0.]])
OFF=np.array([-float(r) for r in range(1,11)]+[0.,0.])
S=np.diag([.1,.08,.12])@np.array([[1,.6,-.2],[.6,1,.3],[-.2,.3,1.]])@np.diag([.1,.08,.12])
L=np.linalg.cholesky(S);SD=np.sqrt(np.einsum('ij,jk,ik->i',A,S,A))
SPLITS=('nominal','near','physical_marginal','broad','hidden_beta','hidden_D','heavy_tail','correlated_gain')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False,default=lambda o:o.item() if isinstance(o,np.generic) else (_ for _ in ()).throw(TypeError(type(o))))+'\n')
def sgn(x):return int(x>0)-int(x<0)
def exact_grid():
 rng=np.random.default_rng(np.random.SeedSequence([SEED,1]));rows=[];bad=0;ns=0
 for i in range(400):
  dl=F(int(rng.integers(2,18)),2);du=min(F(10),dl+F(int(rng.integers(1,7)),2));tl=F(int(rng.integers(1,7)),2);tu=tl+F(int(rng.integers(1,7)),2)
  corners=[(d*t,t) for d,t in itertools.product((dl,du),(tl,tu))]
  marg=[(min(x-r*t for x,t in corners),max(x-r*t for x,t in corners)) for r in range(1,11)]
  cut=sorted({dl,du}|{F(r) for r in range(1,11) if dl<=r<=du});ds=cut+[(a+b)/2 for a,b in zip(cut,cut[1:])]
  profiles={tuple(sgn(d-r) for r in range(1,11)) for d in ds}
  patterns=set()
  for p in itertools.product((-1,1),repeat=10):
   lo=max([dl]+[F(r) for r,z in enumerate(p,1) if z==1]);hi=min([du]+[F(r) for r,z in enumerate(p,1) if z==-1])
   if lo<hi:patterns.add(p)
   ns+=1
  assert patterns=={p for p in profiles if 0 not in p}
  for _ in range(32):
   d=dl+(du-dl)*F(int(rng.integers(0,1001)),1000);t=tl+(tu-tl)*F(int(rng.integers(0,1001)),1000);V=[t*(d-r) for r in range(1,11)]
   assert all(a<=v<=b for v,(a,b) in zip(V,marg));assert tuple(sgn(z) for z in V) in profiles
   assert V[0]-V[1]==t and V[0]+t==d*t
  # Mixed extrema from each coordinate; check common t recovered from first two.
  mixed=[a if j%2 else b for j,(a,b) in enumerate(marg)];tt=mixed[0]-mixed[1];xx=mixed[0]+tt
  valid=tl<=tt<=tu and dl*tt<=xx<=du*tt and all(v==xx-r*tt for r,v in enumerate(mixed,1));bad+=int(not valid)
  rows.append({'i':i,'D':[str(dl),str(du)],'t':[str(tl),str(tu)],'marginals':[[str(a),str(b)] for a,b in marg],'profiles':[list(v) for v in sorted(profiles)],'mixed':[str(v) for v in mixed],'mixed_feasible':valid})
 return {'rows':rows,'binary_patterns_tested':ns,'mixed_incompatible':bad}
def det(a):
 return a[0][0]*(a[1][1]*a[2][2]-a[1][2]*a[2][1])-a[0][1]*(a[1][0]*a[2][2]-a[1][2]*a[2][0])+a[0][2]*(a[1][0]*a[2][1]-a[1][1]*a[2][0])
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def vertices(M,b):
 out=set()
 for ids in itertools.combinations(range(len(M)),3):
  aa=[M[i] for i in ids];bb=[b[i] for i in ids];dd=det(aa)
  if not dd:continue
  x=tuple(det([[bb[i] if k==j else aa[i][k] for k in range(3)] for i in range(3)])/dd for j in range(3))
  if all(dot(v,x)<=q for v,q in zip(M,b)):out.add(x)
 return sorted(out)
def polytests():
 rng=np.random.default_rng(np.random.SeedSequence([SEED,2]));rows=[];dirs=[(1,1,0),(1,0,1),(0,1,-1)]
 for i in range(120):
  center=(F(int(rng.integers(4,19)),2),F(int(rng.integers(4,17)),4),F(int(rng.integers(-1,5)),4));rad=[F(int(rng.integers(1,5)),10) for _ in range(3)]
  M=[];bb=[]
  for j in range(3):
   u=tuple(F(int(k==j)) for k in range(3));M.extend((u,tuple(-x for x in u)));bb.extend((center[j]+rad[j],-center[j]+rad[j]))
  for v in dirs:
   v=tuple(map(F,v));z=dot(v,center);r=F(int(rng.integers(1,5)),10)
   M.extend((v,tuple(-x for x in v)));bb.extend((z+r,-z+r))
  vv=vertices(M,bb);assert vv
  bounds=[]
  vect=[tuple(map(F,a)) for a in A]+[(F(0),F(0),F(1))]
  oo=list(map(F,OFF))+[F(0)]
  for v,o in zip(vect,oo):
   vals=[dot(v,x)+o for x in vv];lo=min(vals);hi=max(vals);bounds.append([str(lo),str(hi)])
   lp=linprog(np.array(v,float),A_ub=np.array(M,float),b_ub=np.array(bb,float),bounds=[(None,None)]*3,method='highs')
   hp=linprog(-np.array(v,float),A_ub=np.array(M,float),b_ub=np.array(bb,float),bounds=[(None,None)]*3,method='highs')
   assert lp.success and hp.success and abs(float(lo)-(lp.fun+float(o)))<1e-8 and abs(float(hi)-(-hp.fun+float(o)))<1e-8
  rows.append({'i':i,'center':list(map(str,center)),'radius':list(map(str,rad)),'M':[[str(x) for x in v] for v in M],'b':list(map(str,bb)),'vertices':[[str(x) for x in v] for v in vv],'bounds':bounds,'signs':[1 if F(l)>0 else -1 if F(h)<0 else None for l,h in bounds[:12]]})
 return rows
def groups():
 cal=[]
 for i in range(199):
  rng=np.random.default_rng(np.random.SeedSequence([SEED,3,i]));e=L@rng.normal(size=3);score=float(np.max(abs(A@e)/SD));cal.append({'i':i,'err':e.tolist(),'score':score})
 rank=math.ceil(200*.95);crit=sorted(x['score'] for x in cal)[rank-1]
 rows=[]
 for s,sp in enumerate(SPLITS):
  for i in range(512):
   rng=np.random.default_rng(np.random.SeedSequence([SEED,4,s,i]));a=float(rng.uniform(1.2,4.5));be=float(rng.uniform(-.4,.9))
   if sp in ('nominal','near','hidden_beta','hidden_D','heavy_tail','correlated_gain'):
    D=float(1+i%10)
    if sp=='near':D=float(np.clip(D+(.05 if i%2 else -.05),1,10))
   elif sp=='physical_marginal':D=2*a-be if i%2 else 2*a
   else:D=float(rng.uniform(1.,10.))
   if D<1 or D>10:raise AssertionError(D)
   theta=np.array([D,a,be]);n=np.random.default_rng(np.random.SeedSequence([SEED,5,s,i//3 if sp=='correlated_gain' else i]))
   e=L@n.normal(size=3)
   if sp=='hidden_beta':e[2]+=.25
   if sp=='hidden_D':e[0]+=.25
   if sp=='heavy_tail':e/=math.sqrt(float(n.chisquare(3))) # normalized t3 variance=1
   if sp=='correlated_gain':e+=.15
   rows.append({'sp':sp,'i':i,'theta':theta.tolist(),'observed':(theta+e).tolist()})
 return {'CAL':cal,'rank':rank,'maxT_critical':crit,'groups':rows}
def declarations(y,h):
 return [int(v>u)-int(v<-u) if abs(v)>u else 0 for v,u in zip(y,h)] # zero means abstain
def holm(y):
 # directional composite null p-values; + branch then - branch.
 p=np.r_[norm.sf(y/SD),norm.cdf(y/SD)];ix=np.argsort(p,kind='stable');rej=[]
 for k,i in enumerate(ix):
  if p[i]<=ALPHA/(len(p)-k):rej.append(int(i))
  else:break
 z=np.zeros(12,int)
 for i in rej:
  if i<12:z[i]=1
  else:z[i-12]=-1
 return z.tolist()
def stats(g):
 crit=g['maxT_critical'];thr={'pointwise':norm.ppf(1-ALPHA/2),'Bonferroni':norm.ppf(1-ALPHA/24),'ellipsoid':math.sqrt(chi2.ppf(.95,3)),'maxT':crit}
 summary={};rr=[]
 for r in g['groups']:
  theta=np.array(r['theta']);obs=np.array(r['observed']);y0=A@theta+OFF;y=A@obs+OFF;true=np.sign(np.where(abs(y0)<1e-12,0,y0)).astype(int)
  out={}
  for k,z in thr.items():
   h=z*SD;d=declarations(y,h)
   out[k]={'declared':d,'covered':bool(np.all(abs(y-y0)<=h)),'wrong':bool(np.any((np.array(d)!=0)&(np.array(d)!=true))),'n_correct':int(np.sum((np.array(d)!=0)&(np.array(d)==true))),'n_declared':sum(x!=0 for x in d)}
  d=holm(y);out['Holm_directional']={'declared':d,'covered':None,'wrong':bool(np.any((np.array(d)!=0)&(np.array(d)!=true))),'n_correct':int(np.sum((np.array(d)!=0)&(np.array(d)==true))),'n_declared':sum(x!=0 for x in d)}
  rr.append({'sp':r['sp'],'i':r['i'],'methods':out,'true_delta':y0.tolist(),'observed_delta':y.tolist()})
 for sp in SPLITS:
  rows=[r for r in rr if r['sp']==sp];o={}
  for k in (*thr,'Holm_directional'):
   vals=[r['methods'][k] for r in rows];o[k]={'n':len(vals),'simultaneous_covered':sum(v['covered'] for v in vals) if k in thr else None,'families_wrong':sum(v['wrong'] for v in vals),'correct_signs':sum(v['n_correct'] for v in vals),'declared_signs':sum(v['n_declared'] for v in vals)}
  summary[sp]=o
 return {'thresholds':thr,'rows':rr,'summary':summary}
def selection(g):
 r=[r for r in g['groups'] if r['sp']=='nominal'];close=positive=0
 for x in r:
  d=x['observed'][0];rr=min(range(1,11),key=lambda j:abs(d-j));close+=int(abs(d-rr)<.5);positive+=int(d>1)
 rng=np.random.default_rng(np.random.SeedSequence([SEED,6]));Z=rng.normal(size=(2000,8));crit=norm.ppf(.975);bon=norm.ppf(1-.025/8)
 return {'nearest_ref_apparent_close':close,'lowest_ref_positive':positive,'n_grid':len(r),'selection_sensors_iid_any_positive':int(np.sum(np.max(Z,axis=1)>crit)),'Bonferroni_positive':int(np.sum(np.max(Z,axis=1)>bon)),'perfect_dependence_positive':int(np.sum(Z[:,0]>crit)),'n_sensors_groups':2000,'iid_probability_exact':1-.975**8,'single_probability':.025}
def typed():
 return [
 {'quantity':'declared_geometry_D','type':'physical_dimension','support':'specified','verdict':'CONDITIONAL_COMPARISON_ALLOWED'},
 {'quantity':'Takens_embedding_m','type':'embedding_parameter','support':'integer','verdict':'INCOMPATIBLE_PHYSICAL_D'},
 {'quantity':'graph_ideal_D','type':'curve_graph_dimension','support':'[1,2] for this defined graph','verdict':'FIXED_SIGN_BELOW_R4_NOT_TEST_OF_PHYSICS'},
 {'quantity':'normalized_entropy','type':'entropy','support':'[0,1]','verdict':'INCOMPATIBLE_PHYSICAL_D'},
 {'quantity':'SpectralRegime','type':'categorical','support':'labels','verdict':'INCOMPATIBLE_NUMERIC_TENSION'},
 {'quantity':'D_dynamic_vs_D_static','type':'two_distinct_estimands','support':'not qualified common geometry','verdict':'NO_SHARED_REFERENCE_ASSERTION'},
 {'quantity':'b_equals_one','type':'trivial_scale','support':'ln b=0','verdict':'NONINFORMATIVE_ZERO'},
 {'quantity':'t_uncertain_contains_zero','type':'unknown_scale_orientation','support':'includes zero','verdict':'NO_STRICT_SIGN'}
 ]
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args();assert sha(Path(__file__).parent/'PROTOCOL_FR.md')==PROTO
 gg=groups();dump(a.output,{'protocol_sha':PROTO,'grid':exact_grid(),'polytope':polytests(),'probability':gg,'scores':stats(gg),'selection':selection(gg),'typed_contract_examples':typed(),'A_rank':int(np.linalg.matrix_rank(A)),'R_grid_rank':1})
if __name__=='__main__':main()
