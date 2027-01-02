"""Finite synthetic graph spectral return, moments and exact geometrical mass."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,json,math
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.integrate import quad
from scipy.special import gamma
P=Path(__file__).parent;CHECKS=Counter()
DEV=(1,2,4,8,16);CAL=(32,64);HELD=(128,256,512)
G_SIZES=(65,129,257)
F_SIZES={1.:(2**14,2**17,2**20),.5:(2**14,2**17,2**20),.25:(2**17,2**23,2**26),.2:(2**17,2**25,2**29)}
GRAPHS={'LINE':(1,0),'GRID2':(2,0),'COMB':(0,1),'COMB2':(0,2),'COMB2_LINE':(1,2),'COMB3':(0,3),'GRID4':(4,0)}
GL={n:np.polynomial.legendre.leggauss(n) for n in (32,64)}
def ck(name,ok):
 if not bool(ok):raise AssertionError(name)
 CHECKS[name]+=1
def dump(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def ring(N):
 k=np.arange(N//2+1);lam=4*np.sin(np.pi*k/N)**2
 w=np.full(len(k),2/N);w[0]=1/N
 if N%2==0:w[-1]=1/N
 return lam,w
def weights_check(lam,w,volume):
 ck('nonnegative_weights',np.min(w)>=-1e-15)
 ck('mass_at_zero',abs(w.sum()-1)<2e-13)
 ck('spectral_nonnegative',lam.min()>-1e-12)
 ck('zero_mode',np.isclose(w[lam<1e-12].sum(),1/volume,rtol=1e-9,atol=1e-13))
def comb(N):
 # Fourier x and even cosine subspace along vertical ring.
 lam,w=ring(N);u=np.sqrt(w);ls=[];ws=[]
 for k,w0 in zip(lam,w):
  ev,V=np.linalg.eigh(np.diag(lam)+k*np.outer(u,u));ev=np.maximum(ev,0.)
  amp=(u@V)**2
  ck('block_norm',abs(amp.sum()-1)<1e-12)
  ls.append(ev);ws.append(w0*amp)
 l=np.concatenate(ls);x=np.concatenate(ws);weights_check(l,x,N*N);return l,x
def rp(spec,t):
 lam,w=spec
 t=np.atleast_1d(t);return np.exp(-t[:,None]*lam[None,:])@w
def g_stats(N,ts):
 line=ring(N);weights_check(*line,N);cc=comb(N);out={}
 for name,(a,b) in GRAPHS.items():
  vol=N**(a+2*b);DH=a+2*b;DS=a+1.5*b
  def fun(t):
   t=np.atleast_1d(t);v=np.ones_like(t,dtype=float)
   if a:v*=rp(line,t)**a
   if b:v*=rp(cc,t)**b
   return v
  vals={}
  for T in ts:
   p=float(fun([T])[0]);band={}
   for k in (0,1,2):
    ints=[]
    for n,(u,w) in GL.items():
     t=T*(1.5+.5*u);ints.append(float(T/2*np.sum(w*np.power(t,k)*fun(t))))
    ck('G_quadrature',np.isclose(ints[0],ints[1],rtol=1e-8,atol=1e-20))
    band[str(k)]=ints[-1]
   vals[str(T)]={'p':p,'bands':band}
  for a0,b0 in zip(sorted(ts),sorted(ts)[1:]):ck('G_return_decreases',vals[str(a0)]['p']>=vals[str(b0)]['p']*(1-1e-12))
  ck('G_stationary_floor',all(v['p']>=(1-1e-9)/vol for v in vals.values()))
  out[name]={'DH':DH,'DS':DS,'volume':vol,'vals':vals}
 return out
def integral_terms(r,k):
 # Integral_{1}^{2} u^k exp(-r u)du; Taylor stable at r<.1 and recurrence otherwise.
 r=np.asarray(r);v=np.zeros_like(r);small=r<.1;z=r[small];term=np.ones(len(z));s=np.zeros(len(z))
 for j in range(18):
  s+=term*(2**(k+j+1)-1)/(k+j+1)
  term*=-z/(j+1)
 v[small]=s
 w=r[~small];e=np.exp(-w);e2=np.exp(-2*w);b=e*(-np.expm1(-w))/w
 for j in range(1,k+1):b=(e-2**j*e2+j*b)/w
 v[~small]=b
 return v
def f_stat(N,alpha,T):
 # Symmetric ring; omit modes only when exp(-lambda*T)<=exp(-70).
 rcut=(70/T)**(1/(2*alpha))/2
 maxidx=N//2 if rcut>=1 else min(N//2,int(N*np.arcsin(rcut)/np.pi)+1)
 pp=0.;band=np.zeros(3)
 for start in range(0,maxidx+1,200000):
  i=np.arange(start,min(maxidx+1,start+200000),dtype=np.int64)
  L=(2*np.sin(np.pi*i/N))**(2*alpha);w=np.full(len(i),2/N)
  w[i==0]=1/N
  if N%2==0:w[i==N//2]=1/N
  r=L*T;pp+=float(np.sum(w*np.exp(-r)))
  for k in range(3):band[k]+=T**(k+1)*float(np.sum(w*integral_terms(r,k)))
 # Independently verify band terms at 33 evenly spaced representative indices.
 i=np.linspace(0,maxidx,33).astype(np.int64);r=(2*np.sin(np.pi*i/N))**(2*alpha)*T
 for k in range(3):
  p=integral_terms(r,k)
  for nn,(u,w) in GL.items():
   t=1.5+.5*u;ref=.5*np.sum(w[None,:]*np.power(t,k)[None,:]*np.exp(-r[:,None]*t),axis=1)
   ck('F_term_quadrature',np.allclose(p,ref,rtol=1e-8,atol=1e-35))
 ck('F_floor',pp>=(1-1e-12)/N)
 if maxidx<N//2:
  rnext=(2*np.sin(np.pi*(maxidx+1)/N))**(2*alpha)*T
  ck('F_omission_bound',rnext>=70-1e-8)
 return {'p':pp,'bands':{str(k):float(band[k]) for k in range(3)},'terms':maxidx+1}
def infinite_f(alpha,T):
 # Change variable r=T*(2 sin(k/2))^(2alpha), independent quadrature on infinite lattice.
 beta=1/(2*alpha);upper=min(70,T*4**alpha)
 def integrand(r):
  if r==0 and beta<1:return 0.
  zz=(r/T)**(2*beta)/4
  return math.exp(-r)*r**(beta-1)/math.sqrt(max(0,1-zz))
 val,err=quad(integrand,0,upper,epsabs=2e-12,epsrel=2e-12,limit=300)
 return beta*T**(-beta)*val/math.pi,err
def f_stats(alpha,N,ts):
 vals={str(T):f_stat(N,alpha,T) for T in ts}
 for a,b in zip(sorted(ts),sorted(ts)[1:]):ck('F_return_decreases',vals[str(a)]['p']>=vals[str(b)]['p']*(1-1e-12))
 return {'DH':1,'DS':1/alpha,'volume':N,'vals':vals}
def mass_counts():
 # Direct finite shells from integer lattice and comb at origin; same diamond root ball.
 shells=[1]+[4*r for r in range(1,65)]
 direct=[sum(abs(x)+abs(y)<=r for x in range(-r,r+1) for y in range(-r,r+1)) for r in (1,2,4,8,16,32,64)]
 for r,v in zip((1,2,4,8,16,32,64),direct):ck('root_ball_direct',v==1+2*r*(r+1))
 line=np.array([1]+[2]*64,dtype=object);base=np.array(shells,dtype=object);out={}
 for name,(a,b) in GRAPHS.items():
  v=np.array([1],dtype=object)
  for u in [line]*a+[base]*b:v=np.convolve(v,u)[:65]
  out[name]={str(k):int(sum(v[:k+1])) for k in (1,2,4,8,16,32,64)}
 return out
def main():
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);arg=p.parse_args()
 assert hashlib.sha256((P/'PROTOCOL_S129_B_FR.md').read_bytes()).hexdigest()==(P/'GEL_PROTOCOL.sha256').read_text().split()[0]
 res={}
 # Need next two endpoints for each score. CAL includes reserved times only for guard (no fit).
 tsby=[sorted(set(DEV)|{2*t for t in DEV}|{4*t for t in DEV}),sorted(set(CAL+HELD)|{2*t for t in CAL+HELD}|{4*t for t in CAL+HELD}),sorted(set(HELD)|{2*t for t in HELD}|{4*t for t in HELD})]
 for tag,N,ts in zip(('DEV','CAL','HELD'),G_SIZES,tsby):
  print('G',tag,N,flush=True);out=g_stats(N,ts)
  for name,v in out.items():res.setdefault(name,{})[tag]=v
 for alpha,sizes in F_SIZES.items():
  name=f'F_ALPHA_{alpha:g}'
  for tag,N,ts in zip(('DEV','CAL','HELD'),sizes,tsby):
   print(name,tag,N,flush=True);res.setdefault(name,{})[tag]=f_stats(alpha,N,ts)
 rows=[]
 for name,dct in res.items():
  dev=dct['DEV'];cal=dct['CAL'];he=dct['HELD'];dh=he['DH'];ds=he['DS']
  # Fit free log slope to DEV A1 (at T=1..16), no use of reserved scales.
  xx=np.log2(np.array(DEV));yy=np.log2([dev['vals'][str(t)]['bands']['1'] for t in DEV]);free=float(np.polyfit(xx,yy,1)[0])
  for T in HELD:
   p0=[];A=[]
   for t in (T,2*T,4*T):
    x=he['vals'][str(t)]['p'];y=cal['vals'][str(t)]['p'];p0.append(abs(y/x-1))
   for t in (T,2*T):
    x=he['vals'][str(t)]['bands']['1'];y=cal['vals'][str(t)]['bands']['1'];A.append(abs(y/x-1))
   pmin=he['vals'][str(4*T)]['p']*he['volume'];inferr=[]
   if name.startswith('F_'):
    alpha=float(name.split('_')[-1])
    for t in (T,2*T,4*T):
     v,e=infinite_f(alpha,t);x=he['vals'][str(t)]['p'];inferr.append(abs(x/v-1))
   valid=max(p0+A+[0.]+inferr)<=.05 and pmin>=20
   de=-2*math.log2(he['vals'][str(2*T)]['p']/he['vals'][str(T)]['p'])
   ratios={str(k):math.log2(he['vals'][str(2*T)]['bands'][str(k)]/he['vals'][str(T)]['bands'][str(k)]) for k in range(3)}
   pred={'spectral':2-ds/2,'mass':2-dh/2,'free_DEV':free,'constant':0.}
   errors={k:abs(v-ratios['1']) for k,v in pred.items()}
   sign=('marginal' if abs(ratios['1'])<=.125 else ('positive' if ratios['1']>0 else 'negative'))
   target='marginal' if ds==4 else ('positive' if ds<4 else 'negative')
   rows.append({'name':name,'DH':dh,'DS':ds,'T':T,'qualified':bool(valid),'status':'QUALIFIED_FINITE_GUARD' if valid else 'NON_QUALIFIED_FINITE_SIZE','p_delta_cal_rel':p0,'A_delta_cal_rel':A,'p_times_volume_at_4T':pmin,'infinite_return_relative_error':inferr,'estimated_spectral_dimension':de,'band_log2_ratios':ratios,'predictions':pred,'errors':errors,'dimension_within_tol':abs(de-ds)<=.25,'moment_slope_within_tol':abs(ratios['1']-pred['spectral'])<=.125,'sign':sign,'expected_sign':target,'sign_matches':sign==target})
 q=[r for r in rows if r['qualified']];d=[r for r in q if r['DH']!=r['DS']]
 summary={'groups_total':len(rows),'groups_qualified':len(q),'distinct_graph_laws_qualified':len(set(r['name'] for r in d)),'spectral_beats_mass_count':sum(r['errors']['spectral']<r['errors']['mass'] for r in d),'spectral_mass_different_qualified':len(d),'sign_correct_qualified':sum(r['sign_matches'] for r in q),'dimension_tol_qualified':sum(r['dimension_within_tol'] for r in q),'slope_tol_qualified':sum(r['moment_slope_within_tol'] for r in q),'mean_abs_error':{k:float(np.mean([r['errors'][k] for r in q])) if q else None for k in ('spectral','mass','free_DEV','constant')}}
 dump(arg.out,{'scope':'synthetic finite graph Laplacian return, conditional moment; no physical or empirical 29 estimation','protocol_sha256':hashlib.sha256((P/'PROTOCOL_S129_B_FR.md').read_bytes()).hexdigest(),'mass_counts':mass_counts(),'spectra_returns':res,'held':rows,'summary':summary,'checks':dict(CHECKS)})
 print(summary,flush=True)
if __name__=='__main__':main()
