"""S135-A metric equivariance, bounded rank and joint reference region."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,json,math,itertools,hashlib,sys,importlib.util
from pathlib import Path
from fractions import Fraction as F
import numpy as np
from scipy.spatial.distance import pdist
SEED=1358619
PROTO='0c68f020975a7328f2a2f5dfc46fd74960e8e3a9e4060ca046df641e553d7c67'
CORE='37e1e3f994c8669755e35a45e5e4403d613b62eff2f39d0cc3f791f1be388e75'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False,default=lambda o:o.item() if isinstance(o,np.generic) else (_ for _ in ()).throw(TypeError(type(o))))+'\n')
def load(p):
 assert sha(p)==CORE
 spec=importlib.util.spec_from_file_location('s135_core',p);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);return m
def rotation(rng,D):
 q,r=np.linalg.qr(rng.normal(size=(D,D)));return q@np.diag(np.sign(np.diag(r)))
def centered(x):return x-x.mean(0)
def cov(x):z=centered(x);return z.T@z/len(z)
def normdiff(a,b):return float(np.linalg.norm(a-b)/max(np.linalg.norm(a),1e-300))
def metric_coords(X,G):return centered(X)@np.linalg.cholesky((G+G.T)/2)
def transport(G,A):
 ai=np.linalg.inv(A);return ai.T@G@ai
def empirical_white(X):
 z=centered(X);u,s,v=np.linalg.svd(z,full_matrices=False);r=int(np.sum(s>max(z.shape)*np.finfo(float).eps*s[0])) if len(s) else 0
 return u[:,:r]*math.sqrt(len(z)),r
def measure(m,X):
 z=m.two_nn_points_detail(X);b=m.levina_bickel_cloud_detail(X);f=m.s47_f3_levina_bickel_detail(X,theiler=0);tt=m.f3_twonn_dimension(X,theiler=0)
 clean=lambda x: float(x) if x is not None and np.isfinite(x) else None
 return {'nativeTwoNN':{'value':clean(z['value']),'status':z['status']},'nativeLB':{'value':clean(b['value']),'status':b['status']},'F3TwoNN':{'value':clean(tt),'status':'FINITE_DESCRIPTIVE' if np.isfinite(tt) else 'UNAVAILABLE'},'F3LB':{'value':clean(f['value']),'status':f['status']}}
def profile(v):
 return None if v is None else [1 if v-r>1e-8 else -1 if v-r<-1e-8 else 0 for r in range(1,11)]
def cloud(m):
 rows=[]
 for D in range(1,11):
  for d in sorted({1,(D+1)//2,D}):
   for rep in range(3):
    rng=np.random.default_rng(np.random.SeedSequence([SEED,1,D,d,rep]));n=128
    U=rotation(rng,D);X=(rng.normal(size=(n,d))*np.geomspace(.3,3,d))@U[:,:d].T
    cal=rng.normal(size=(n,D))@rotation(rng,D);Gcal=np.linalg.inv(cov(cal));I=np.eye(D)
    p0=pdist(X);white,wr=empirical_white(X);w0=pdist(white);c0=pdist(metric_coords(X,Gcal))
    tr={'ROT':rotation(rng,D),'SCALE':np.diag(np.geomspace(.3,3,D)),'MIX':rotation(rng,D)@np.diag(np.geomspace(.1,10,D))@rotation(rng,D)}
    # base native/F3 primitive and normalized coordinate gauges.
    base={'RAW':measure(m,X),'WHITE':measure(m,white),'CALWHITE':measure(m,metric_coords(X,Gcal))}
    views={}
    for name,A in tr.items():
     shift=rng.uniform(-2,2,D);Y=X@A.T+shift;Z=metric_coords(Y,transport(I,A));W,rank=empirical_white(Y);YC=metric_coords(Y,transport(Gcal,A));phys=X@A.T
     sy=np.linalg.eigvalsh(cov(Z));sx=np.linalg.eigvalsh(cov(X))
     q={'A':A.tolist(),'shift':shift.tolist(),'RAW':measure(m,Y),'CORRECTED':measure(m,Z),'WHITE':measure(m,W),'CALWHITE':measure(m,YC),
        'dist_raw_change':normdiff(p0,pdist(Y)),'dist_corrected':normdiff(p0,pdist(Z)),'dist_white':normdiff(w0,pdist(W)),
        'dist_calwhite':normdiff(c0,pdist(YC)),'spec_error':normdiff(sx,sy),'rank_white':rank,
        'physical_raw_change':normdiff(p0,pdist(phys)),'physical_calwhite_change':normdiff(c0,pdist(metric_coords(phys,Gcal))),'physical_whitening_alias':normdiff(w0,pdist(empirical_white(phys)[0]))}
     views[name]=q
    rows.append({'id':f'{D}|{d}|{rep}','D':D,'d':d,'X':X.tolist(),'calibration':cal.tolist(),'rank_white_base':wr,'base':base,'views':views})
 return rows
def stress(m,rows):
 out=[]
 for r in rows:
  if r['D'] not in (2,4,8) or r['D']!=r['d'] or not r['id'].endswith('|0'):continue
  X=np.array(r['X']);D=r['D'];rng=np.random.default_rng(np.random.SeedSequence([SEED,2,D]))
  for k in ('translation','condition'):
   A=np.eye(D) if k=='translation' else rotation(rng,D)@np.diag(np.geomspace(1e-4,1e4,D))@rotation(rng,D)
   shift=1e12*np.ones(D) if k=='translation' else np.zeros(D);Y=X@A.T+shift
   try:
    Z=metric_coords(Y,transport(np.eye(D),A));error=normdiff(pdist(X),pdist(Z));q=measure(m,Z);stat='FINITE_NUMERIC_ONLY'
   except (np.linalg.LinAlgError,ValueError,FloatingPointError):error=None;q=None;stat='METRIC_NUMERIC_REFUSE'
   out.append({'id':r['id'],'stress':k,'distance_error':error,'status':stat,'estimators':q})
 return out
def ranktests():
 rng=np.random.default_rng(np.random.SeedSequence([SEED,3]));out=[]
 for D in range(2,11):
  for i in range(20):
   n=32;d=1+i%D;eps=.01
   U=np.linalg.qr(centered(rng.normal(size=(n,D))))[0];V=rotation(rng,D);sv=np.geomspace(1.,.001,d);X=(U[:,:d]*sv)@V[:,:d].T
   E=rng.normal(size=(n,D));E/=np.linalg.norm(E,axis=1)[:,None];E*=eps*rng.uniform(size=(n,1));Y=centered(X+E)
   actual=float(np.linalg.norm(centered(E),ord=2));bound=math.sqrt(n)*eps;decl=bound if i<10 else bound/100
   s=np.linalg.svd(Y,compute_uv=False);lower=int(np.sum(s>decl));cap=d # externally declared simulated structural cap (separate from rank observation)
   out.append({'D':D,'i':i,'d_true':d,'X':X.tolist(),'Y':Y.tolist(),'eps':eps,'declared_op':decl,'actual_op':actual,'sigma_Y':s.tolist(),'lower':lower,'upper_no_cap':min(D,n-1),'upper_cap':cap,'compatible_cap':lower<=cap,'nominal':i<10})
 return out
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def polygon(M,b):
 out=set()
 for i,j in itertools.combinations(range(len(M)),2):
  a,c=M[i],M[j];t=b[i];z=b[j];det=a[0]*c[1]-a[1]*c[0]
  if not det:continue
  p=((t*c[1]-a[1]*z)/det,(a[0]*z-t*c[0])/det)
  if all(dot(v,p)<=q for v,q in zip(M,b)):out.add(p)
 return sorted(out)
def joint():
 rng=np.random.default_rng(np.random.SeedSequence([SEED,4]));out=[]
 for i in range(120):
  D=int(rng.integers(2,10));d=int(rng.integers(1,D+1));Di=(max(1,D-1),min(10,D+1));di=(max(1,d-1),min(10,d+2))
  center=(F(int(rng.integers(5,15)),4),F(int(rng.integers(-1,5)),4));rad=[F(int(rng.integers(1,5)),10) for _ in range(2)]
  aa,bb=center;M=[(F(1),F(0)),(F(-1),F(0)),(F(0),F(1)),(F(0),F(-1))]
  b=[aa+rad[0],-aa+rad[0],bb+rad[1],-bb+rad[1]]
  for v in ((F(1),F(1)),(F(1),F(-1))):
   c=dot(v,center);e=F(int(rng.integers(1,5)),10);M.extend((v,tuple(-x for x in v)));b.extend((c+e,-c+e))
  vv=polygon(M,b);assert vv and all(a>0 for a,_ in vv)
  pairs=[(dd,DD) for dd,DD in itertools.product(range(di[0],di[1]+1),range(Di[0],Di[1]+1)) if dd<=DD]
  points=[(dd,DD,a,be) for dd,DD in pairs for a,be in vv]
  # Contrasts are separate estimands: rank diagnostic d−r, physical D−R.
  functions=[lambda p,r=r:F(p[0]-r) for r in range(1,11)]+[lambda p:F(p[1])-2*p[2]+p[3],lambda p:F(p[1])-2*p[2],lambda p:2*p[2]-p[3],lambda p:2*p[2],lambda p:p[3]]
  boxpts=[(dd,DD,a,be) for dd,DD in itertools.product(range(di[0],di[1]+1),range(Di[0],Di[1]+1)) for a,be in itertools.product((aa-rad[0],aa+rad[0]),(bb-rad[1],bb+rad[1]))]
  bounds=[];box=[]
  for fun in functions:
   z=[fun(p) for p in points];q=[fun(p) for p in boxpts];bounds.append([str(min(z)),str(max(z))]);box.append([str(min(q)),str(max(q))])
  mixed_invalid=di[1]>Di[0]
  out.append({'i':i,'d_interval':di,'D_interval':Di,'center':list(map(str,center)),'rad':list(map(str,rad)),'M':[[str(x) for x in v] for v in M],'b':list(map(str,b)),'vertices':[[str(x) for x in z] for z in vv],'pairs':pairs,'bounds':bounds,'box_bounds':box,'mixed_d_D_incompatible':mixed_invalid,'signs':[1 if F(l)>0 else -1 if F(h)<0 else None for l,h in bounds[:12]],'fractional_reference_vertices':sum((2*a-be).denominator>1 or (2*a).denominator>1 for a,be in vv)})
 return out
def summarize(c,r,j,stress):
 est={}
 for e in ('nativeTwoNN','nativeLB','F3TwoNN','F3LB'):
  for view in ('RAW','CORRECTED','WHITE','CALWHITE'):
   for tr in ('ROT','SCALE','MIX'):
    valid=changed=sw=0;difs=[]
    for g in c:
     b=g['base']['WHITE' if view=='WHITE' else 'CALWHITE' if view=='CALWHITE' else 'RAW'][e];z=g['views'][tr][view][e];u,v=b['value'],z['value']
     if (u is None)!=(v is None):sw+=1
     if u is not None and v is not None:
      valid+=1;difs.append(abs(v-u));changed+=int(profile(u)!=profile(v))
    est[f'{e}|{view}|{tr}']={'paired_available':valid,'status_toggle':sw,'profile_crossings':changed,'median_abs_diff':float(np.median(difs)) if difs else None,'max_abs_diff':max(difs) if difs else None}
 metrics={x:max(g['views'][tr][x] for g in c for tr in ('ROT','SCALE','MIX')) for x in ('dist_raw_change','dist_corrected','dist_white','dist_calwhite','spec_error','physical_raw_change','physical_calwhite_change','physical_whitening_alias')}
 nom=[z for z in r if z['nominal']];hidden=[z for z in r if not z['nominal']]
 return {'groups':len(c),'rank_cases':len(r),'joint_cases':len(j),'estimators':est,'metrics_max':metrics,'rank_nominal':{'n':len(nom),'false_lower':sum(z['lower']>z['d_true'] for z in nom),'underresolved':sum(z['lower']<z['d_true'] for z in nom)},'rank_hidden':{'n':len(hidden),'false_lower':sum(z['lower']>z['d_true'] for z in hidden),'underresolved':sum(z['lower']<z['d_true'] for z in hidden)},'joint':{'mixed_incompatible':sum(x['mixed_d_D_incompatible'] for x in j),'fractional_reference_vertices':sum(x['fractional_reference_vertices'] for x in j),'narrowed_projections':sum(F(q[1])-F(q[0])<F(b[1])-F(b[0]) for x in j for q,b in zip(x['bounds'],x['box_bounds']))},'stress':stress}
def main():
 p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--output',required=True);a=p.parse_args();assert sha(Path(__file__).parent/'PROTOCOL_FR.md')==PROTO;M=load(a.core)
 c=cloud(M);r=ranktests();j=joint();s=stress(M,c);su=summarize(c,r,j,s)
 dump(a.output,{'protocol_sha':PROTO,'core_sha':CORE,'clouds':c,'rank_cases':r,'joint':j,'summary':su,'gates':{'G1':all(su['metrics_max'][k]<1e-9 for k in ('dist_corrected','dist_white','dist_calwhite','spec_error','physical_whitening_alias')) and su['metrics_max']['physical_raw_change']>.1,'G2':su['rank_nominal']['false_lower']==0,'G3':'EXACT_REGION_AUDIT_REQUIRED','G4':'DESCRIPTIVE'}})
if __name__=='__main__':main()
