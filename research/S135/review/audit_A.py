"""S135 A independent linear algebra and rational clipping of exported rows."""
import sys,json,math
from fractions import Fraction as F
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.spatial.distance import pdist
x=json.loads(Path(sys.argv[1]).read_text());outp=Path(sys.argv[2]);c=Counter()
def ck(k,v):assert v,k;c[k]+=1
def arr(v):return np.asarray(v,float)
def centered(a):return a-a.mean(0)
def proj_dist(a):
 u,s,_=np.linalg.svd(centered(a),full_matrices=False)
 r=np.count_nonzero(s>max(a.shape)*np.finfo(float).eps*s[0]);return pdist(u[:,:r])*math.sqrt(len(a)),int(r)
def metric_distance(y,G):
 # Independent quadratic form on each paired row, not a Cholesky factor.
 i,j=np.triu_indices(len(y),1);d=y[i]-y[j];q=np.einsum('ij,jk,ik->i',d,G,d)
 return np.sqrt(np.maximum(q,0))
def rel(a,b):return float(np.linalg.norm(a-b)/np.linalg.norm(a))
metrics={k:[] for k in ('dist_corrected','dist_raw_change','dist_white','dist_calwhite','physical_raw_change','physical_calwhite_change','physical_whitening_alias')}
for g in x['clouds']:
 X=arr(g['X']); cal=arr(g['calibration']);D,d=g['D'],g['d'];p0=pdist(X);w0,r=proj_dist(X);ck('shape',X.shape==(128,D) and cal.shape==X.shape)
 ck('rank_base',r==d==g['rank_white_base'])
 Gcal=np.linalg.inv(np.cov(cal,rowvar=False,bias=True).reshape(D,D));c0=metric_distance(X,Gcal)
 for name,v in g['views'].items():
  A=arr(v['A']);Y=X@A.T+arr(v['shift']);B=np.linalg.solve(A,np.eye(D));GY=B.T@B;GC=B.T@Gcal@B
  w,r=proj_dist(Y);ck('rank_transported',r==d==v['rank_white'])
  ww,_=proj_dist(X@A.T)
  checks={'dist_corrected':rel(p0,metric_distance(Y,GY)),'dist_raw_change':rel(p0,pdist(Y)),'dist_white':rel(w0,w),'dist_calwhite':rel(c0,metric_distance(Y,GC)),
        'physical_raw_change':rel(p0,pdist(X@A.T)),'physical_calwhite_change':rel(c0,metric_distance(X@A.T,Gcal)),'physical_whitening_alias':rel(w0,ww)}
  for k,a in checks.items():
   ck('distance_recomputation',abs(a-v[k])<2e-10);metrics[k].append(a)
  # Covariance eigenvalues: use mapped covariance A^-1 C_y A^-T.
  Cy=centered(Y).T@centered(Y)/len(Y);Cx=centered(X).T@centered(X)/len(X)
  se=rel(np.linalg.eigvalsh(Cx),np.linalg.eigvalsh(B@Cy@B.T));ck('covariance_spectrum',se<1e-9)
for v in x['rank_cases']:
 X,Y=arr(v['X']),arr(v['Y']);s=np.linalg.svd(Y,compute_uv=False);d=v['d_true'];n,D=X.shape
 err=np.linalg.norm(centered(Y-X),ord=2)
 ck('rank_actual_op',abs(err-v['actual_op'])<1e-12)
 ck('rank_singular_value',np.max(np.abs(s-arr(v['sigma_Y'])))<1e-12)
 ck('rank_lower',np.count_nonzero(s>v['declared_op'])==v['lower'])
 ck('rank_cap',v['upper_no_cap']==min(D,n-1) and v['compatible_cap']==(v['lower']<=v['upper_cap']))
 if v['nominal']:
  ck('nominal_bound',err<=v['declared_op'] and v['lower']<=d)
# Independent Sutherland-Hodgman clipping in exact rational arithmetic.
def dot(a,p):return a[0]*p[0]+a[1]*p[1]
def clip(poly,a,b):
 result=[]
 for u,v in zip(poly,poly[1:]+poly[:1]):
  du=b-dot(a,u);dv=b-dot(a,v)
  if du>=0:result.append(u)
  if (du<0<dv) or (dv<0<du):
   t=du/(du-dv);result.append(tuple(x+t*(y-x) for x,y in zip(u,v)))
 return result
for j in x['joint']:
 a,b=map(F,j['center']);ra,rb=map(F,j['rad']);p=[(a-ra,b-rb),(a+ra,b-rb),(a+ra,b+rb),(a-ra,b+rb)];box=p[:]
 for m,k in zip(j['M'][4:],j['b'][4:]):
  p=clip(p,tuple(map(F,m)),F(k))
 ck('polygon_exact',set(p)=={tuple(map(F,v)) for v in j['vertices']})
 ds=range(j['d_interval'][0],j['d_interval'][1]+1);Ds=range(j['D_interval'][0],j['D_interval'][1]+1)
 pairs=[(d,D) for d in ds for D in Ds if d<=D];ck('pairs_exact',pairs==[tuple(v) for v in j['pairs']])
 def bounds(pairs,p):
  values=[tuple([F(d-r) for r in range(1,11)]+[D-2*a+b,D-2*a,2*a-b,2*a,b]) for d,D in pairs for a,b in p]
  return [[min(v),max(v)] for v in zip(*values)]
 q=bounds(pairs,p);r=bounds([(d,D) for d in ds for D in Ds],box)
 ck('projection_exact',q==[list(map(F,v)) for v in j['bounds']])
 ck('box_exact',r==[list(map(F,v)) for v in j['box_bounds']])
 ck('sign_exact',[1 if l>0 else -1 if h<0 else None for l,h in q[:12]]==j['signs'])
 ck('fractional_reference_vertices',sum((2*a-b).denominator>1 or (2*a).denominator>1 for a,b in set(p))==j['fractional_reference_vertices'])
 # For every projected linear function the joint subset lies inside the naive box.
 ck('joint_subset',all(rl<=ql<=qh<=rh for (ql,qh),(rl,rh) in zip(q,r)))
su=x['summary'];ck('counts',su['groups']==len(x['clouds'])==81 and su['rank_cases']==len(x['rank_cases'])==180 and su['joint_cases']==len(x['joint'])==120)
for tag,n in [('rank_nominal',True),('rank_hidden',False)]:
 r=[v for v in x['rank_cases'] if v['nominal']==n]
 ck('rank_summary',su[tag]=={'n':len(r),'false_lower':sum(v['lower']>v['d_true'] for v in r),'underresolved':sum(v['lower']<v['d_true'] for v in r)})
ck('joint_summary',su['joint']=={'mixed_incompatible':sum(v['d_interval'][1]>v['D_interval'][0] for v in x['joint']),'fractional_reference_vertices':sum(v['fractional_reference_vertices'] for v in x['joint']),'narrowed_projections':sum(F(q[1])-F(q[0])<F(b[1])-F(b[0]) for v in x['joint'] for q,b in zip(v['bounds'],v['box_bounds']))})
for k,v in su['estimators'].items():
 e,w,t=k.split('|');pairs=[(g['base'][w if w in ('WHITE','CALWHITE') else 'RAW'][e]['value'],g['views'][t][w][e]['value']) for g in x['clouds']]
 dif=[abs(a-b) for a,b in pairs if a is not None and b is not None]
 sg=lambda z,r:1 if z-r>1e-8 else -1 if z-r< -1e-8 else 0
 crossings=sum(any(sg(a,r)!=sg(b,r) for r in range(1,11)) for a,b in pairs if a is not None and b is not None)
 ck('estimator_summary',v=={'paired_available':len(dif),'status_toggle':sum((a is None)!=(b is None) for a,b in pairs),'profile_crossings':crossings,'median_abs_diff':float(np.median(dif)) if dif else None,'max_abs_diff':max(dif) if dif else None})
out={'assertions':sum(c.values()),'counts':dict(c),'rank_nominal':su['rank_nominal'],'rank_hidden':su['rank_hidden'],'joint':su['joint'],'metrics_max_independent':{k:max(v) for k,v in metrics.items()},'source_results_sha256':__import__('hashlib').sha256(Path(sys.argv[1]).read_bytes()).hexdigest(),'scope':'independent quadratic distances, covariance spectrum, SVD and exact rational polygon clip; estimator scores reaggregated, not independently rerun'}
outp.write_text(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n')
print(out['assertions'])
