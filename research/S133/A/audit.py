"""Independent localization and extremal dyadic ratio check (adaptive quadrature)."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,json,hashlib,math,itertools,collections
from pathlib import Path
import numpy as np
from scipy.integrate import quad
C=collections.Counter()
def ck(x,k):assert x,k;C[k]+=1
def eq(x,y,k):ck(x==y,k)
def close(a,b,k,tol=1e-9):ck(np.allclose(a,b,rtol=1e-9,atol=tol),k)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def K(q,T,r):
 # Shift coordinate, remove common exponential: independent of Gaussian quadrature.
 if r==0:return ((2*T)**(q+1)-T**(q+1))/(q+1)
 if q==0:return math.exp(-r*T)*(-math.expm1(-r*T))/r
 return math.exp(-r*T)*quad(lambda u:(T+u)**q*math.exp(-r*u),0,T,epsabs=1e-12,epsrel=1e-11,limit=200)[0]
def ks(q,T,r):return np.asarray([K(q,T,x) for x in r])
def main():
 p=argparse.ArgumentParser();p.add_argument('--results',required=True);p.add_argument('--output',required=True);a=p.parse_args();J=json.loads(Path(a.results).read_text())
 eq(len(J['coupled']),24,'coupled_groups');eq(len(J['bands']),288,'bands');eq(len(J['aliases']),180,'aliases');eq(len(J['spatial']),24,'spatial_groups')
 e=.15;eta=.1
 for g in J['coupled']:
  r=np.array(g['rates']);z=np.array(g['observed_rates']);m=np.array(g['mass']);w=np.array(g['weighted_mass']);bad=np.abs(np.log(z/r))>e+1e-12
  close(m[bad].sum(),g['alpha_true'],'actual_alpha');close(m.sum(),1.,'probability');close(w.sum(),1.,'probability')
  alpha=g['alpha_declared'];cnt=collections.Counter()
  def test(k,v,l,h):
   cnt[k]+=1
   if not l-1e-10<=v<=h+1e-10:cnt[k+'_viol']+=1
  for t in np.geomspace(2**-8,2**8,41):
   for a0,b0 in ((r,z),(z,r)):
    ph=float(m@np.exp(-t*b0));test('P',ph,max(0,float(m@np.exp(-t*a0*math.exp(e)))-alpha),min(1,float(m@np.exp(-t*a0/math.exp(e)))+alpha))
    ff=float(m[b0<=t].sum());test('CDF',ff,max(0,float(m[a0<=t/math.exp(e)].sum())-alpha),min(1,float(m[a0<=t*math.exp(e)].sum())+alpha))
   p=float(m@np.exp(-t*z));p2=float(w@np.exp(-t*z));f=float(m[z<=t].sum());f2=float(w[z<=t].sum());d=math.tanh(eta/2)
   test('weights_P',p2,max(0,p-d),min(1,p+d));test('weights_CDF',f2,max(0,f-d),min(1,f+d));test('weights_P_multiplier',p2,p*math.exp(-2*eta),p*math.exp(2*eta))
  for q,T in itertools.product((0,.5,1,2),(1,2,4,8,32)):
   A=((2*T)**(q+1)-T**(q+1))/(q+1)
   for a0,b0 in ((r,z),(z,r)):
    v=float(m@ks(q,T,b0));l=max(0,math.exp(-(q+1)*e)*float(m@ks(q,T*math.exp(e),a0))-alpha*A);h=min(A,math.exp((q+1)*e)*float(m@ks(q,T/math.exp(e),a0))+alpha*A)
    test('shell',v,l,h)
  eq(dict(cnt),g['counts'],'sandwich_counts')
 maxerr=0.;interior=0;cert=collections.Counter()
 for g in J['bands']:
  l,h,m,rl,rh=map(np.asarray,(g['l'],g['h'],g['mass'],g['rmin'],g['rmax']));q,T=g['q'],g['T']
  ck(np.all(rl>=l-1e-12) and np.all(rl<=h+1e-12) and np.all(rh>=l) and np.all(rh<=h),'witness_support')
  a0,b0=ks(q,T,l),ks(q,T,h);a1,b1=ks(q,2*T,l),ks(q,2*T,h)
  simple=[float(m@b1/(m@a0)),float(m@a1/(m@b0))];mono=[max(simple[0],float(min(b1/b0))),min(simple[1],float(max(a1/a0)))]
  close(simple,g['simple'],'simple');close(mono,g['mono'],'monotone')
  low=float(m@ks(q,2*T,rl)/(m@ks(q,T,rl)));high=float(m@ks(q,2*T,rh)/(m@ks(q,T,rh)))
  close([low,high],g['sharp'],'sharp_witness')
  maxerr=max(maxerr,abs(low-g['sharp'][0]),abs(high-g['sharp'][1]))
  # For the lower root, derivative sign must certify coordinate-wise global minimum.
  for aa,bb,x in zip(l,h,rl):
   d=K(q+1,2*T,x)/K(q+1,T,x)
   if x<=aa+1e-9:ck(low>=d-1e-8,'left_min')
   elif x>=bb-1e-9:ck(low<=d+1e-8,'right_min')
   else:close(low,d,'interior_min',tol=1e-8);interior+=1
  # At upper root every endpoint functional <= selected endpoint maximum; all intermediate points no greater.
  vals=np.maximum(a1-high*a0,b1-high*b0);close(float(m@vals),0.,'max_root',tol=1e-9)
  for n in ('simple','mono','sharp'):
   lo,hi=g[n];cert[n]+=int(lo>1 or hi<1)
  ck(all(g['checks'].values()),'numeric_opt_checks')
 # At support including zero, ratio at r=0=2^(q+1), and decreases strictly for r>0.
 for q in (0,.5,1,2):
  close(K(q,2,0)/K(q,1,0),2**(q+1),'zero_rate')
  ck(K(q,2,.01)/K(q,1,.01)<2**(q+1),'zero_monotonic')
 for r in J['aliases']:
  L,d=r['L'],r['delta']
  if r['kind']=='small_s':
   l=L/16;v=lambda x:quad(lambda t:math.exp(r['s']*t),0,x)[0]
   d1=math.log(v(l)/l);d2=math.log(v(L)/L)
   dif=max(abs(d1),abs(d2))
  else:d1=-r['kappa'];d2=-r['kappa']*math.exp(L);dif=abs(d2)
  close(dif,r['max_log_diff'],'alias_diff')
  eq(dif<=2*d+1e-14,r['fixed_overlap'],'alias_overlap')
  eq(abs(d2-d1)<=4*d+1e-14,r['free_overlap'],'alias_free_overlap')
 # spatial regeneration including positional errors; independent construction, same RNG and check triangular bounds.
 rng=np.random.default_rng(np.random.SeedSequence([1331891,3]))
 for g in J['spatial']:
  D=g['D'];i=g['i'];x=rng.normal(size=(32,D));y=x+rng.normal(size=(32,D));ep=g['eps_pos'];delta=g['delta_disp']
  def n():
   z=rng.normal(size=(32,D));return z/np.linalg.norm(z,axis=1)[:,None]*ep*rng.uniform(size=(32,1))
  a0=n();b0=n()
  if i>=12:a0[:4]*=10;b0[4:8]*=10
  t=np.linalg.norm(y-x,axis=1);o=np.linalg.norm(y+b0-x-a0,axis=1);bad=np.linalg.norm(b0-a0,axis=1)>delta
  close(t,g['true_distance'],'spatial_true');close(o,g['observed_distance'],'spatial_observed');close(np.mean(bad),g['true_alpha'],'spatial_bad')
  ck(np.all(np.abs(t-o)[~bad]<=delta+1e-12),'spatial_triangle')
  for z in g['outcomes']:
   r=z['r'];v=float(np.mean(t<=r));l=float(np.mean(o<=r-delta));h=float(np.mean(o<=r+delta))
   close([v,l,h],[z['true'],z['lo'],z['hi']],'spatial_sandwich');eq(l<=v<=h,z['pass'],'spatial_pass')
   ck(max(0,l-g['true_alpha'])-1e-12<=v<=min(1,h+g['true_alpha'])+1e-12,'spatial_repaired')
 # Deterministic witness: true displacement 0 and opposite position errors ±eps.
 ep=.1;true=0.;obs=2*ep
 ck(not obs<=ep and obs<=2*ep,'factor_two_witness')
 # Independent transport/geometry/excitation interval identity, and observational alias (same D+beta).
 a_lo,a_hi=1.9,2.1;D_lo,D_hi=3.9,4.1;b_lo,b_hi=-.1,.1;q=1
 ss=[q+1-(d+b)/aa for d,b,aa in itertools.product((D_lo,D_hi),(b_lo,b_hi),(a_lo,a_hi))]
 interval=[min(ss),max(ss)]
 ck(interval[0]<0<interval[1],'transport_abstention')
 eq((4.+0.)/2.,(3.+1.)/2.,'D_beta_alias')
 out={'checks':dict(C),'total':sum(C.values()),'sharp_max_independent_error':maxerr,'interior_band_min_count':interior,'certified_finite_sign':dict(cert),'independent_transport_s_interval':interval,'source_sha':sha(a.results)}
 Path(a.output).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(out)
if __name__=='__main__':main()
