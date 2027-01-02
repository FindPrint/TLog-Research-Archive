"""S133-A finite localization / dyadic bands theorem, numerical checks."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,itertools,math,json,collections
from pathlib import Path
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.optimize import brentq,minimize
SEED=1331891;PROTO='9c3fbcacfd2e4c42b1c7513e09a7d732d51f78cc8d0204703e152f2842992c6e'
N,W=leggauss(64);V=1.5+.5*N;W=.5*W
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False,default=lambda o:o.item() if isinstance(o,np.generic) else (_ for _ in ()).throw(TypeError(type(o))))+'\n')
def K(q,T,r):
 r=np.asarray(r,float)
 return T**(q+1)*(np.exp(-T*r[...,None]*V)@(W*V**q))
def ratio(q,T,r):
 return K(q,2*T,r)/K(q,T,r)
def I(q,T):return T**(q+1)*(2**(q+1)-1)/(q+1)
def extrema(q,T,l,h,m):
 kl,kh=K(q,T,l),K(q,T,h);al,ah=K(q,2*T,l),K(q,2*T,h)
 rlo=float(m@ah/(m@kl));rhi=float(m@al/(m@kh))
 # Independent bands: ratio convex averaging, cannot be outside component ratio envelope.
 simple=[rlo,rhi];mono=[max(rlo,float(min(ah/kh))),min(rhi,float(max(al/kl)))]
 def minfun(z):
  rr=[]
  for a,b in zip(l,h):
   d1=float(ratio(q+1,T,a));d2=float(ratio(q+1,T,b))
   rr.append(a if z>=d1 else b if z<=d2 else brentq(lambda r:float(ratio(q+1,T,r))-z,a,b,xtol=1e-12))
  rr=np.asarray(rr);return float(m@(K(q,2*T,rr)-z*K(q,T,rr))),rr
 def maxfun(z):
  x=al-z*kl;y=ah-z*kh;return float(m@np.maximum(x,y)),np.where(x>=y,l,h)
 # Padding tiny numerical tolerance, roots on mathematically valid initial bounds.
 lo=max(0,mono[0]-1e-12);hi=mono[1]+1e-12
 zl=brentq(lambda z:minfun(z)[0],lo,hi,xtol=1e-12);zh=brentq(lambda z:maxfun(z)[0],lo,hi,xtol=1e-12)
 return simple,mono,[zl,zh],minfun(zl)[1],maxfun(zh)[1]
def obsratio(q,T,m,r):return float(m@K(q,2*T,r)/(m@K(q,T,r)))
def coupled():
 rng=np.random.default_rng(np.random.SeedSequence([SEED,1]));out=[]
 for i in range(24):
  n=(4,8,16)[i%3];rate=np.exp(rng.uniform(-8*math.log(2),3*math.log(2),n));mass=np.exp(rng.uniform(-1,1,n));mass/=mass.sum()
  idx=[0,n-1];bad=np.zeros(n,bool);bad[idx]=True;eps=.15;eta=.1;true_alpha=float(mass[bad].sum());decl_alpha=true_alpha if i<12 else 0.
  dr=rng.uniform(-eps,eps,n);dr[0]=2.;dr[-1]=-2.;hat=rate*np.exp(dr)
  cal=rng.uniform(-eta,eta,n)
  if i>=12:cal[0]=math.log(20)
  wm=mass*np.exp(cal);wm/=wm.sum()
  cnt=collections.Counter();maxerr=collections.Counter()
  def test(name,v,l,h):
   cnt[name]+=1
   if not l-1e-10<=v<=h+1e-10:cnt[name+'_viol']+=1;maxerr[name]=max(maxerr[name],max(l-v,v-h))
  P=lambda t,r,w:float(w@np.exp(-t*r))
  D=lambda t,r,w:float(w[r<=t].sum())
  for t in np.geomspace(2**-8,2**8,41):
   for r,rr in ((rate,hat),(hat,rate)):
    test('P',P(t,rr,mass),max(0,P(t*math.exp(eps),r,mass)-decl_alpha),min(1,P(t*math.exp(-eps),r,mass)+decl_alpha))
    test('CDF',D(t,rr,mass),max(0,D(t*math.exp(-eps),r,mass)-decl_alpha),min(1,D(t*math.exp(eps),r,mass)+decl_alpha))
   test('weights_P',P(t,hat,wm),max(0,P(t,hat,mass)-math.tanh(eta/2)),min(1,P(t,hat,mass)+math.tanh(eta/2)))
   test('weights_CDF',D(t,hat,wm),max(0,D(t,hat,mass)-math.tanh(eta/2)),min(1,D(t,hat,mass)+math.tanh(eta/2)))
   test('weights_P_multiplier',P(t,hat,wm),P(t,hat,mass)*math.exp(-2*eta),P(t,hat,mass)*math.exp(2*eta))
  for q,T in itertools.product((0,.5,1,2),(1,2,4,8,32)):
   for r,rr in ((rate,hat),(hat,rate)):
    test('shell',float(mass@K(q,T,rr)),max(0,math.exp(-(q+1)*eps)*float(mass@K(q,T*math.exp(eps),r))-decl_alpha*I(q,T)),min(I(q,T),math.exp((q+1)*eps)*float(mass@K(q,T*math.exp(-eps),r))+decl_alpha*I(q,T)))
  out.append({'i':i,'n':n,'rates':rate.tolist(),'mass':mass.tolist(),'observed_rates':hat.tolist(),'weighted_mass':wm.tolist(),'alpha_true':true_alpha,'alpha_declared':decl_alpha,'counts':dict(cnt),'excess':dict(maxerr)})
 return out
def bandtests():
 rng=np.random.default_rng(np.random.SeedSequence([SEED,2]));out=[]
 for i in range(24):
  n=4 if i<12 else 8;r=np.exp(rng.uniform(-8*math.log(2),3*math.log(2),n));e=.05 if i%2==0 else .3
  l=r*np.exp(-e);h=r*np.exp(e);m=rng.dirichlet(np.ones(n));u=rng.uniform(size=(128,n));samples=l+(h-l)*u
  hidden=r.copy();hidden[0]*=4
  for q,T in itertools.product((0,.5,1,2),(1,4,16)):
   simple,mono,sharp,rl,rh=extrema(q,T,l,h,m)
   sample_vals=(K(q,2*T,samples)@m)/(K(q,T,samples)@m)
   corners=l+(h-l)*np.array(list(itertools.product((0,1),repeat=n)))
   cv=(K(q,2*T,corners)@m)/(K(q,T,corners)@m)
   # Independent numerical optimizer: objective direct ratio; scaled coordinates on [0,1].
   def fun(z):
    r0=l+(h-l)*z
    den=float(m@K(q,T,r0));num=float(m@K(q,2*T,r0));val=num/den
    grad=m*(-K(q+1,2*T,r0)+val*K(q+1,T,r0))/den*(h-l)
    return val,grad
   # From midpoint and all endpoints selected by best corner min (not sharp witness).
   zz=[np.full(n,.5),((corners[int(np.argmin(cv))]-l)/(h-l)),np.zeros(n),np.ones(n)]
   opt=min(float(minimize(fun,z,jac=True,bounds=[(0,1)]*n,method='L-BFGS-B',options={'ftol':1e-13,'gtol':1e-11,'maxiter':300}).fun) for z in zz)
   checks={'simple_contains':bool(simple[0]-1e-10<=sharp[0] and sharp[1]<=simple[1]+1e-10),
           'mono_contains':bool(mono[0]-1e-10<=sharp[0] and sharp[1]<=mono[1]+1e-10),
           'samples_contained':bool(min(sample_vals)>=sharp[0]-1e-9 and max(sample_vals)<=sharp[1]+1e-9),
           'max_corner':bool(abs(max(cv)-sharp[1])<1e-9),'min_optimizer':bool(abs(opt-sharp[0])<1e-7),
           'min_witness':bool(abs(obsratio(q,T,m,rl)-sharp[0])<1e-9),'max_witness':bool(abs(obsratio(q,T,m,rh)-sharp[1])<1e-9)}
   out.append({'i':i,'q':q,'T':T,'l':l.tolist(),'h':h.tolist(),'mass':m.tolist(),'simple':simple,'mono':mono,'sharp':sharp,'rmin':rl.tolist(),'rmax':rh.tolist(),'sample_range':[float(min(sample_vals)),float(max(sample_vals))],'corner_max':float(max(cv)),'numeric_min':opt,'hidden_ratio':obsratio(q,T,m,hidden),'hidden_covered':sharp[0]<=obsratio(q,T,m,hidden)<=sharp[1],'checks':checks})
 return out
def aliases():
 out=[]
 for L,d,f in itertools.product((math.log(2),math.log(4),math.log(16),math.log(64),math.log(256)),(.01,.05,.1),(.5,1.,2.,4.)):
  ll=np.linspace(L/16,L,17)
  for sign in (-1,1):
   s=sign*2*d/L*f;dif=np.log(np.expm1(s*ll)/(s*ll))
   fixed=float(max(abs(dif)))<=2*d+1e-14;free=float(np.ptp(dif))<=4*d+1e-14
   mid=(np.log(ll)+np.log(np.expm1(s*ll)/s))/2
   out.append({'kind':'small_s','L':L,'delta':d,'factor':f,'s':s,'fixed_overlap':fixed,'free_overlap':free,'guaranteed':f<=1.,'max_log_diff':float(max(abs(dif))),'midpoint_valid':bool(max(abs(mid-np.log(ll)))<=d+1e-14 and max(abs(mid-np.log(np.expm1(s*ll)/s)))<=d+1e-14)})
  t=np.geomspace(1.,math.exp(L),17);gap=2*d/t[-1]*f;dif=-gap*t
  out.append({'kind':'gap','L':L,'delta':d,'factor':f,'kappa':gap,'fixed_overlap':bool(max(abs(dif))<=2*d+1e-14),'free_overlap':bool(np.ptp(dif)<=4*d+1e-14),'guaranteed':f<=1.,'max_log_diff':float(max(abs(dif))),'midpoint_valid':bool(max(abs(dif/2))<=d+1e-14)})
 return out
def spatial():
 rng=np.random.default_rng(np.random.SeedSequence([SEED,3]));out=[]
 for i in range(24):
  D=2 if i%2==0 else 4;eps=.08;delta=2*eps
  x=rng.normal(size=(32,D));y=x+rng.normal(size=(32,D))
  def noise():
   z=rng.normal(size=(32,D));z/=np.linalg.norm(z,axis=1)[:,None];return eps*rng.uniform(size=(32,1))*z
  a=noise();b=noise()
  if i>=12:a[0:4]*=10;b[4:8]*=10
  rt=np.linalg.norm(y-x,axis=1);ro=np.linalg.norm(y+b-x-a,axis=1);bad=np.linalg.norm(b-a,axis=1)>delta
  true_alpha=float(np.mean(bad));decl=0.
  outcomes=[]
  for r in np.linspace(0,4,21):
   v=float(np.mean(rt<=r));lo=float(np.mean(ro<=r-delta))-decl;hi=float(np.mean(ro<=r+delta))+decl
   outcomes.append({'r':float(r),'true':v,'lo':lo,'hi':hi,'pass':lo-1e-12<=v<=hi+1e-12,'with_true_alpha':max(0,lo-true_alpha)-1e-12<=v<=min(1,hi+true_alpha)+1e-12})
  out.append({'i':i,'D':D,'eps_pos':eps,'delta_disp':delta,'true_distance':rt.tolist(),'observed_distance':ro.tolist(),'true_alpha':true_alpha,'declared_alpha':decl,'outcomes':outcomes})
 return out
def iid():
 # Pointwise f in [0,1], M fixed. Uniform iid vs repeated copies of a single trace point.
 rng=np.random.default_rng(np.random.SeedSequence([SEED,4]));M=5;n=128;zeta=.05;d=math.sqrt(math.log(2*M/zeta)/(2*n))
 rates=np.array([.1,.25,1,2,4]);t=np.geomspace(.25,4,M);truth=np.exp(-t[:,None]*rates).mean(1)
 out={}
 for k in ('iid','correlated'):
  ix=rng.integers(5,size=(512,n if k=='iid' else 1));p=np.exp(-t[None,:,None]*rates[ix][:,None,:]).mean(2)
  out[k]={'groups':len(p),'covered':int(np.sum(np.max(abs(p-truth),axis=1)<=d)),'delta':d}
 return out
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args();assert sha(Path(__file__).parent/'PROTOCOL_S133_A_FR.md')==PROTO
 cc=coupled();bb=bandtests();aa=aliases();ss=spatial();ii=iid()
 g1=all(not any(k.endswith('_viol') and v>0 for k,v in r['counts'].items()) for r in cc[:12])
 g2=all(all(r['checks'].values()) for r in bb)
 g3=all(r['fixed_overlap'] and r['midpoint_valid'] for r in aa if r['guaranteed'])
 gsp=all(r['pass'] for s in ss[:12] for r in s['outcomes']) and all(r['with_true_alpha'] for s in ss for r in s['outcomes'])
 dump(a.output,{'protocol_sha':PROTO,'coupled':cc,'bands':bb,'aliases':aa,'spatial':ss,'iid':ii,'gates':{'G1':g1,'G2':g2,'G3':g3,'spatial':gsp,'G4':'DESCRIPTIVE'}});print(g1,g2,g3,gsp)
if __name__=='__main__':main()
