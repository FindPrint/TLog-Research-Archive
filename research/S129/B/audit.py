"""Independent geometry, finite direct graph heat kernel, fractional return, and guard arithmetic."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,json,collections,hashlib,math
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix,diags
from scipy.sparse.linalg import expm_multiply
from scipy.integrate import quad
from scipy.special import gamma
C=collections.Counter()
def ck(k,v):
 if not bool(v):raise AssertionError(k)
 C[k]+=1
def direct_graph(N,comb,T):
 # No Fourier/cosine decomposition: sparse adjacency graph from actual edge list.
 ii=[];jj=[]
 for x in range(N):
  for y in range(N):
   i=x*N+y
   for xx,yy in ((x,(y+1)%N),(x,(y-1)%N)):
    ii.append(i);jj.append(xx*N+yy)
   if not comb or y==0:
    ii.extend((i,i));jj.extend((((x+1)%N)*N+y,((x-1)%N)*N+y))
 A=coo_matrix((np.ones(len(ii)),(ii,jj)),shape=(N*N,N*N)).tocsr()
 L=diags(np.asarray(A.sum(axis=1)).ravel())-A
 e=np.zeros(N*N);e[0]=1
 v=expm_multiply(-T*L,e)
 ck('direct_heat_probability',np.isclose(v.sum(),1,rtol=1e-11) and v.min()>-1e-14)
 return float(v[0])
def finite_F(N,a,T):
 # Independent direct Fourier sum in sin-angle with different cutoff, guaranteed negligible omitted tail.
 cutoff=50
 kmax=N//2 if (cutoff/T)**(1/(2*a))/2>=1 else min(N//2,int(N*np.arcsin((cutoff/T)**(1/(2*a))/2)/np.pi)+2)
 p=0.
 for start in range(0,kmax+1,100000):
  k=np.arange(start,min(kmax+1,start+100000));z=2*np.sin(np.pi*k/N);weights=np.full(len(k),2.)
  weights[k==0]=1.
  if N%2==0:weights[k==N//2]=1.
  p+=np.sum(weights*np.exp(-T*z**(2*a)))/N
 return float(p)
def infF_linear(a,T):
 # k=u T^{-beta}, independent variable from main integral r=T*symbol.
 beta=1/(2*a);u_max=min(np.pi*T**beta,100**beta)
 def f(u):return math.exp(-T*(2*math.sin(.5*u/T**beta))**(2*a))
 v,e=quad(f,0,u_max,epsabs=1e-11,epsrel=1e-11,limit=500)
 return v/(np.pi*T**beta)
def main():
 p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=json.loads(a.input.read_text());D=r['spectra_returns']
 ck('held_rows',len(r['held'])==33)
 pchecks=[]
 for N,tag,T in [(65,'DEV',1),(65,'DEV',16),(129,'CAL',32),(257,'HELD',128)]:
  for cb,name in [(False,'GRID2'),(True,'COMB')]:
   val=direct_graph(N,cb,T);expected=D[name][tag]['vals'][str(T)]['p']
   ck('sparse_direct_agreement',np.isclose(val,expected,rtol=1e-10,atol=1e-13))
   pchecks.append({'graph':name,'N':N,'T':T,'direct':val,'spectral':expected,'relative_error':abs(val/expected-1)})
 fchecks=[]
 for name in D:
  if not name.startswith('F_'):continue
  alpha=float(name.split('_')[-1]);he=D[name]['HELD'];N=he['volume']
  for T in (128,256,512):
   expect=he['vals'][str(T)]['p'];calc=finite_F(N,alpha,T);ck('F_independent_fourier',np.isclose(calc,expect,rtol=1e-11,atol=1e-18))
   v=infF_linear(alpha,T);fchecks.append({'alpha':alpha,'N':N,'T':T,'return_direct':calc,'return_infinite_independent':v,'relative_finite_diff':abs(calc/v-1)})
  # Constant of asymptotic from independent k linear scaling.
  const=gamma(1/(2*alpha))/(2*np.pi*alpha);T=1024
  v=infF_linear(alpha,T);ck('F_infinite_asymptotic',abs(v*T**(1/(2*alpha))/const-1)<.01)
 # Root-centered graph masses: convolution check by exact composition enumeration.
 graph={'LINE':(1,0),'GRID2':(2,0),'COMB':(0,1),'COMB2':(0,2),'COMB2_LINE':(1,2),'COMB3':(0,3),'GRID4':(4,0)}
 for name,(a0,b0) in graph.items():
  dims=[1]*a0+[2]*b0
  for rs,val in r['mass_counts'][name].items():
   R=int(rs);dp=[0]*(R+1);dp[0]=1
   for dim in dims:
    tmp=[0]*(R+1)
    for n in range(R+1):
     for d in range(n+1):
      w=1 if d==0 else (2 if dim==1 else 4*d)
      tmp[n]+=dp[n-d]*w
    dp=tmp
   ck('mass_exact_independent',sum(dp)==val)
 # At matching N and scale GRID2 = LINE²; Cartesian products factor exactly.
 for tag in ('DEV','CAL','HELD'):
  for key in D['LINE'][tag]['vals']:
   p0=D['LINE'][tag]['vals'][key]['p'];p1=D['COMB'][tag]['vals'][key]['p']
   for name,(a0,b0) in graph.items():
    ck('product_return_factorization',np.isclose(D[name][tag]['vals'][key]['p'],p0**a0*p1**b0,rtol=1e-13,atol=1e-18))
 # Recompute guard and estimand ratios from outputs, not underlying study code.
 for row in r['held']:
  name=row['name'];he=D[name]['HELD'];ca=D[name]['CAL'];T=row['T'];h=lambda t:he['vals'][str(t)];c=lambda t:ca['vals'][str(t)]
  pr=[abs(c(t)['p']/h(t)['p']-1) for t in (T,2*T,4*T)]
  aa=[abs(c(t)['bands']['1']/h(t)['bands']['1']-1) for t in (T,2*T)]
  floor=h(4*T)['p']*he['volume'];errs=[]
  if name.startswith('F_'):
   alpha=float(name.split('_')[-1]);errs=[abs(h(t)['p']/infF_linear(alpha,t)-1) for t in (T,2*T,4*T)]
   ck('infinite_guard_independent',np.allclose(errs,row['infinite_return_relative_error'],rtol=1e-6,atol=1e-10))
  ok=max(pr+aa+errs+[0])<=.05 and floor>=20
  ck('guard_exact',ok==row['qualified'] and np.allclose(pr,row['p_delta_cal_rel']) and np.allclose(aa,row['A_delta_cal_rel']))
  ck('spectral_slope',np.isclose(row['estimated_spectral_dimension'],-2*math.log2(h(2*T)['p']/h(T)['p'])))
  for k in range(3):ck('band_ratio',np.isclose(row['band_log2_ratios'][str(k)],math.log2(h(2*T)['bands'][str(k)]/h(T)['bands'][str(k)])))
  ck('predictions',row['predictions']['spectral']==2-row['DS']/2 and row['predictions']['mass']==2-row['DH']/2 and row['predictions']['constant']==0)
  for k,v in row['predictions'].items():ck('errors',np.isclose(abs(v-row['band_log2_ratios']['1']),row['errors'][k]))
 q=[v for v in r['held'] if v['qualified']];d=[v for v in q if v['DH']!=v['DS']]
 s=r['summary'];ck('summary_counts',len(q)==s['groups_qualified'] and len(d)==s['spectral_mass_different_qualified'] and sum(x['errors']['spectral']<x['errors']['mass'] for x in d)==s['spectral_beats_mass_count'])
 for k,v in s['mean_abs_error'].items():ck('summary_errors',np.isclose(np.mean([x['errors'][k] for x in q]),v))
 out={'checks':dict(C),'assertions':sum(C.values()),'all_passed':True,'sparse_direct_returns':pchecks,'fractional_direct_returns':fchecks,'scope':'independent sparse graph Laplacian, direct Fourier and different infinite quadrature, exact mass convolution and reserved guard arithmetic; synthetic only'}
 a.output.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(out['assertions'])
if __name__=='__main__':main()
