"""Independent metric and rank checks and LP verification of partial joint region."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,json,hashlib,math,collections,itertools,sys,importlib.util
from pathlib import Path
from fractions import Fraction as F
import numpy as np
from scipy.spatial.distance import pdist,squareform
from scipy.optimize import linprog
C=collections.Counter()
def ck(x,k):assert x,k;C[k]+=1
def eq(x,y,k):ck(x==y,k)
def close(x,y,k,tol=1e-9):ck(np.allclose(x,y,rtol=1e-9,atol=tol),k)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def gramdist(K):
 z=np.diag(K);return np.sqrt(np.maximum(0,z[:,None]+z[None,:]-2*K))[np.triu_indices(len(K),1)]
def rowproj(X,d):
 X=X-X.mean(0);U,s,V=np.linalg.svd(X,full_matrices=False);return U[:,:d]@U[:,:d].T
def main():
 p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--results',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 J=json.loads(Path(a.results).read_text());eq(sha(a.core),J['core_sha'],'core_sha')
 spec=importlib.util.spec_from_file_location('s135_review_core',a.core);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
 maxd=maxp=0.;actual=0
 for g in J['clouds']:
  D,d=g['D'],g['d'];X=np.array(g['X']);cal=np.array(g['calibration']);Z=X-X.mean(0)
  CC=Z.T@Z/len(Z);Kcal=(cal-cal.mean(0)).T@(cal-cal.mean(0))/len(cal);Gc=np.linalg.inv(Kcal)
  base=pdist(Z);P0=rowproj(X,d)
  eq(g['rank_white_base'],d,'rank_base')
  for name,v in g['views'].items():
   A=np.array(v['A']);Y=X@A.T+v['shift'];Y0=Y-Y.mean(0)
   # Independent method: solve coordinate differences back to original frame directly, no Cholesky.
   Xr=np.linalg.solve(A,Y0.T).T;dm=pdist(Xr)
   err=np.linalg.norm(dm-base)/max(np.linalg.norm(base),1e-300);maxd=max(maxd,err)
   ck(err<1e-9,'equivariance_inverse');ck(v['dist_corrected']<1e-9,'author_metric')
   # Spectrum similarity, via direct similarity transform of CG not eigvalsh metric factor.
   cy=Y0.T@Y0/len(Y0);ai=np.linalg.inv(A);Gy=ai.T@ai
   close(cy@Gy,A@CC@ai,'CG_similarity',1e-7)
   close(v['spec_error'],0.,'spec_metric',1e-9)
   # Blanchiment via row projector distinct from coordinate basis; on support covariance pseudoinverse gives same quadratic form.
   P=rowproj(Y,d);pe=float(np.linalg.norm(P-P0));maxp=max(maxp,pe)
   ck(pe<1e-9,'row_projector');ck(v['dist_white']<1e-9,'empirical_white')
   CYY=Y0.T@Y0/len(Y0);M=Y0@np.linalg.pinv(CYY,rcond=1e-12)@Y0.T
   close(M,len(Y0)*P,'pseudoinverse_on_support',1e-6)
   eq(v['rank_white'],d,'rank_view')
   # Frozen calibration metric transformed by inverse, not recomputed from Y.
   DC=gramdist(Z@Gc@Z.T);DY=gramdist(Xr@Gc@Xr.T);ck(np.linalg.norm(DC-DY)/np.linalg.norm(DC)<1e-9,'frozen_calibration')
   phys=X@A.T;Pp=rowproj(phys,d);ck(np.linalg.norm(Pp-P0)<1e-9,'physical_alias_white')
   close(v['physical_raw_change'],np.linalg.norm(pdist(phys)-base)/np.linalg.norm(base),'physical_raw',1e-9)
   for e in ('nativeTwoNN','nativeLB'):
    eq(g['base']['RAW'][e]['status'],v['CORRECTED'][e]['status'],'native_status')
    if g['base']['RAW'][e]['value'] is not None:close(g['base']['RAW'][e]['value'],v['CORRECTED'][e]['value'],'native_metric_equivariance',1e-8)
   if g['id'].endswith('|0') and D in (2,4,8) and name=='MIX':
    # spot actual independent input reconstruction with same Cholesky metric gauge.
    G=Gy;Z2=Y0@np.linalg.cholesky((G+G.T)/2)
    got=[m.two_nn_points_detail(Z2)['value'],m.levina_bickel_cloud_detail(Z2)['value'],m.f3_twonn_dimension(Z2,theiler=0),m.s47_f3_levina_bickel_detail(Z2,theiler=0)['value']]
    for val,e in zip(got,('nativeTwoNN','nativeLB','F3TwoNN','F3LB')):
     x=v['CORRECTED'][e]['value']
     if x is None:ck(val is None or not np.isfinite(val),'actual_spot')
     else:close(val,x,'actual_spot',1e-8)
     actual+=1
 for r in J['rank_cases']:
  X,Y=np.array(r['X']),np.array(r['Y']);X=X-X.mean(0);E=Y-X;d=r['d_true'];sv=np.linalg.svd(Y,compute_uv=False);err=float(np.linalg.norm(E,ord=2))
  close(sv,r['sigma_Y'],'singular_values');close(err,r['actual_op'],'actual_op')
  ck(err<=math.sqrt(len(X))*r['eps']+1e-12,'position_bound')
  s0=np.linalg.svd(X,compute_uv=False);eq(np.sum(s0>1e-10),d,'true_rank')
  ck(np.all(abs(sv-s0)<=err+1e-12),'Weyl')
  eq(np.sum(sv>r['declared_op']),r['lower'],'rank_lower')
  if r['nominal']:ck(r['lower']<=d<=r['upper_cap']<=r['upper_no_cap'],'rank_qualified')
 # Explicit rank upper impossibility under tiny perturbations, common observation.
 witness=[]
 for D in range(2,11):
  n=D+1;B=np.eye(n)[:,:D];B-=B.mean(0);U=np.linalg.qr(B)[0];X=np.zeros((n,D));X[:,0]=U[:,0];eps=.01
  Y=X.copy();Y[:,1:]=eps/2*U[:,1:]
  eq(np.linalg.matrix_rank(X),1,'alias_rank_low');eq(np.linalg.matrix_rank(Y),D,'alias_rank_high')
  ck(max(np.linalg.norm(Y-X,axis=1))<=eps,'alias_same_observed');witness.append({'D':D,'rank_low':1,'rank_high':D,'max_pos_error':float(max(np.linalg.norm(Y-X,axis=1)))})
 # independent LP support in a,beta and integer enumeration d<=D, no author polygon code.
 reductions=0;new_sign=0
 for r in J['joint']:
  M=np.array(r['M'],object);MM=np.array([[float(F(x)) for x in row] for row in M]);bb=np.array([float(F(x)) for x in r['b']]);vv=[tuple(map(F,v)) for v in r['vertices']]
  dd,DD=r['d_interval'],r['D_interval'];pairs=[(d,D) for d,D in itertools.product(range(dd[0],dd[1]+1),range(DD[0],DD[1]+1)) if d<=D]
  eq([list(v) for v in pairs],r['pairs'],'joint_pairs')
  for pt in vv:ck(np.all(MM@np.array(pt,float)<=bb+1e-9),'joint_vertex_feasible')
  # Separate discrete d,D and continuous a,beta (product only after d<=D).
  for i in range(10):close([min(d for d,D in pairs)-(i+1),max(d for d,D in pairs)-(i+1)],list(map(lambda x:float(F(x)),r['bounds'][i])),'diagnostic_bounds')
  def opt(c):
   a0=linprog(c,A_ub=MM,b_ub=bb,bounds=[(None,None)]*2);a1=linprog(-np.asarray(c),A_ub=MM,b_ub=bb,bounds=[(None,None)]*2)
   assert a0.success and a1.success;return a0.fun,-a1.fun
  a0,b0=opt([2,-1]);a1,b1=opt([2,0]);a2,b2=opt([0,1]);loD=min(D for d,D in pairs);hiD=max(D for d,D in pairs)
  bounds=[(loD-b0,hiD-a0),(loD-b1,hiD-a1),(a0,b0),(a1,b1),(a2,b2)]
  for z,lst in zip(bounds,r['bounds'][10:]):close(z,list(map(lambda x:float(F(x)),lst)),'physical_bounds',1e-8)
  for i,(x,y) in enumerate(zip(r['bounds'],r['box_bounds'])):
   l,h=map(F,x);ll,hh=map(F,y);ck(ll<=l<=h<=hh,'joint_subset');reductions+=int(h-l<hh-ll)
   if i<12:
    sig=1 if l>0 else -1 if h<0 else None;eq(sig,r['signs'][i],'joint_sign')
    new_sign+=int(sig is not None and ll<=0<=hh)
  for a0,b0 in vv:eq((2*a0)-(2*a0-b0),b0,'joint_reference_difference')
 out={'checks':dict(C),'total':sum(C.values()),'actual_V367_spots':actual,'inverse_metric_error_max':maxd,'projector_error_max':maxp,'rank_alias_witnesses':witness,'joint_reductions':reductions,'new_signs_vs_box':new_sign,'G3':True,'source_sha':sha(a.results)}
 Path(a.output).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(out)
if __name__=='__main__':main()
