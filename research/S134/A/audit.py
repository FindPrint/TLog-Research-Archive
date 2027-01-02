"""Independent S134-A checks: rational geometry, LP, normal-tail directional decisions."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import math,json,hashlib,collections,itertools,argparse
from fractions import Fraction as F
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from scipy.special import ndtri
C=collections.Counter()
def ck(x,k):assert x,k;C[k]+=1
def eq(x,y,k):ck(x==y,k)
def close(x,y,k,atol=1e-10):ck(np.allclose(x,y,rtol=1e-10,atol=atol),k)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def sgn(x):return int(x>0)-int(x<0)
def main():
 p=argparse.ArgumentParser();p.add_argument('--results',required=True);p.add_argument('--output',required=True);a=p.parse_args();j=json.loads(Path(a.results).read_text())
 # Affine direct geometry: extrema by independent product interval sign cases.
 eq(len(j['grid']['rows']),400,'grid')
 for g in j['grid']['rows']:
  dl,du=map(F,g['D']);tl,tu=map(F,g['t'])
  for i,iv in enumerate(g['marginals'],1):
   z=[(dl-i)*tl,(dl-i)*tu,(du-i)*tl,(du-i)*tu]
   eq([min(z),max(z)],list(map(F,iv)),'grid_margins')
  # Enumerate profile support by sign crossing at each r or between consecutive r, intersect interval.
  expected=set()
  for k in range(11):
   low=F(k) if k else -F(1);high=F(k+1) if k<10 else F(11)
   if max(dl,low)<min(du,high):expected.add(tuple([1]*k+[-1]*(10-k)))
  for r in range(1,11):
   if dl<=r<=du:expected.add(tuple([1]*(r-1)+[0]+[-1]*(10-r)))
  eq(expected,set(map(tuple,g['profiles'])),'grid_profile')
  v=list(map(F,g['mixed']));t=v[0]-v[-1];t/=9;x=v[0]+t
  valid=tl<=t<=tu and t*dl<=x<=t*du and all(y==x-(i+1)*t for i,y in enumerate(v))
  eq(valid,g['mixed_feasible'],'grid_mixed')
 eq(j['grid']['binary_patterns_tested'],409600,'grid_binary_count')
 A=np.array([[1.,0.,0.]]*10+[[1.,-2.,1.],[1.,-2.,0.]])
 off=np.r_[-np.arange(1.,11.),0.,0.];C0=np.array([[1.,.6,-.2],[.6,1.,.3],[-.2,.3,1.]])
 S0=np.outer([.1,.08,.12],[.1,.08,.12])*C0
 sd=np.array([math.sqrt(v@S0@v) for v in A])
 eq(np.linalg.matrix_rank(A),j['A_rank'],'rank')
 eq(np.linalg.matrix_rank(A@S0@A.T,tol=1e-10),3,'covariance_rank')
 eq(np.linalg.matrix_rank(A[:10]),1,'grid_rank')
 # Polytope vertex support and independent LP implementation with exact rational checks.
 reductions=0;added=0;width_box=[];width_poly=[]
 for g in j['polytope']:
  M0=[list(map(F,row)) for row in g['M']];b0=list(map(F,g['b']));vv=[list(map(F,row)) for row in g['vertices']]
  for v in vv:ck(all(sum(c*x for c,x in zip(a0,v))<=b for a0,b in zip(M0,b0)),'vertex_feasible')
  M=np.array(M0,float);b=np.array(b0,float)
  cen=list(map(F,g['center']));rad=list(map(F,g['radius']));corners=list(itertools.product(*[(a0-b,a0+b) for a0,b in zip(cen,rad)]))
  for k,(v,o,z) in enumerate(zip(np.vstack([A,[0,0,1]]),np.r_[off,0.],g['bounds'])):
   lo,hi=map(F,z);vf=list(map(F,v));of=F(o);vals=[sum(c*x for c,x in zip(vf,t))+of for t in vv];eq((lo,hi),(min(vals),max(vals)),'vertex_projection')
   lp=linprog(v,A_ub=M,b_ub=b,bounds=[(None,None)]*3,method='highs-ds');hp=linprog(-v,A_ub=M,b_ub=b,bounds=[(None,None)]*3,method='highs-ds');ck(lp.success and hp.success,'LP_status');close([lo,hi],[lp.fun+o,-hp.fun+o],'LP_bounds',1e-8)
   vv0=[sum(c*x for c,x in zip(vf,t))+of for t in corners];bl,bh=min(vv0),max(vv0);ck(bl<=lo<=hi<=bh,'joint_subset')
   width_box.append(float(bh-bl));width_poly.append(float(hi-lo));reductions+=int(hi-lo<bh-bl)
   s=1 if lo>0 else -1 if hi<0 else None
   if k<12:
    eq(s,g['signs'][k],'poly_sign');added+=int(s is not None and bl<=0<=bh)
 # CAL independent score and thresholds.
 prob=j['probability'];cal=[]
 for c in prob['CAL']:
  s=max(abs(float(v@np.array(c['err'])))/ss for v,ss in zip(A,sd));close(s,c['score'],'CAL_score');cal.append(s)
 eq(prob['rank'],math.ceil(.95*(len(cal)+1)),'CAL_rank');critical=sorted(cal)[prob['rank']-1];close(critical,prob['maxT_critical'],'CAL_critical')
 thr=j['scores']['thresholds'];close(thr['pointwise'],ndtri(.975),'q_pointwise');close(thr['Bonferroni'],ndtri(1-.05/24),'q_bon');close(thr['maxT'],critical,'q_maxT')
 # Independent per-row recomputation including normal-tail p-values, no author function.
 rows={(r['sp'],r['i']):r for r in j['scores']['rows']};cnt=collections.defaultdict(collections.Counter);wrong_monotone=0
 for g in prob['groups']:
  r=rows[g['sp'],g['i']];truth=A@np.array(g['theta'])+off;y=A@np.array(g['observed'])+off
  close(truth,r['true_delta'],'true_delta');close(y,r['observed_delta'],'observed_delta')
  ss=np.sign(np.where(abs(truth)<1e-12,0,truth)).astype(int)
  pvals=[.5*math.erfc(t/v/math.sqrt(2)) for t,v in zip(y,sd)]+[.5*math.erfc(-t/v/math.sqrt(2)) for t,v in zip(y,sd)]
  order=sorted(range(24),key=lambda z:(pvals[z],z));hol=[0]*12
  for k,ii in enumerate(order):
   if pvals[ii]>.05/(24-k):break
   hol[ii%12]=1 if ii<12 else -1
  for m,x in r['methods'].items():
   if m=='Holm_directional':dec=hol;cover=None
   else:
    h=thr[m]*sd;dec=[1 if t>v else -1 if t<-v else 0 for t,v in zip(y,h)]
    cover=bool(np.all(abs(y-truth)<=h))
   eq(dec,x['declared'],'declarations');eq(cover,x['covered'],'coverage')
   sign_nonzero=[z for z in dec[:10] if z!=0];ck(sign_nonzero==sorted(sign_nonzero,reverse=True),'grid_monotone')
   nonzero=np.array(dec)!=0;wrong=bool(np.any(nonzero&(np.array(dec)!=ss)));good=int(np.sum(nonzero&(np.array(dec)==ss)))
   eq(wrong,x['wrong'],'false_family');eq(good,x['n_correct'],'correct_signs');eq(sum(nonzero),x['n_declared'],'declared_signs')
   c=cnt[g['sp'],m];c['n']+=1;c['wrong']+=int(wrong);c['good']+=good;c['declared']+=sum(nonzero);c['covered']+=0 if cover is None else int(cover)
 for sp,tab in j['scores']['summary'].items():
  for m,x in tab.items():
   c=cnt[sp,m];eq(c['n'],x['n'],'summary_n');eq(c['wrong'],x['families_wrong'],'summary_wrong');eq(c['good'],x['correct_signs'],'summary_good');eq(c['declared'],x['declared_signs'],'summary_declared')
   if m!='Holm_directional':eq(c['covered'],x['simultaneous_covered'],'summary_cover')
 # Selection: independent chance calculation under all eight nulls, not eight distinct r for one D.
 eq(j['selection']['iid_probability_exact'],1-(1-.025)**8,'selection_probability')
 out={'checks':dict(C),'total':sum(C.values()),'polytope_projection_reductions':reductions,'polytope_projections_total':len(width_box),'polytope_width_box_mean':float(np.mean(width_box)),'polytope_width_joint_mean':float(np.mean(width_poly)),'polytope_new_signs':added,'source_sha':sha(a.results)}
 Path(a.output).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(out)
if __name__=='__main__':main()
