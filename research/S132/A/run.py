"""S132-A explicit Gaussian engineering scaling and separate flow witnesses."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,math,json,itertools,hashlib
from pathlib import Path
from fractions import Fraction as F
import numpy as np
from scipy.integrate import solve_ivp
SEED=1328519;EPS=.02;B=np.array([1.,2.,4.,8.]);X=np.log(B)
PROTO='73aa4dccba4c35cce90d4ed68fa5288a1840693265ea78e3f1c504a00f20d456'
SPLITS=('DEV','HELD_ISO','HELD_ANISO','HIDDEN_FIELD','DECLARED_FIELD','HIDDEN_DERIVATIVE','DECLARED_DERIVATIVE','HIDDEN_RESPONSE_GAIN')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False,default=lambda o:o.item() if isinstance(o,np.generic) else (_ for _ in ()).throw(TypeError(type(o))))+'\n')
def atlas():
 rows=[]
 for kind,D,p,a,m in [('ISO',D,p,a,0) for D,p,a in itertools.product(range(1,11),(3,4,5,6,8,10),map(F,('1','3/2','2','5/2','4')))]+[('ANISO',D,p,F(2),m) for D in range(1,11) for p in (3,4,5,6,8,10) for m in range(D+1)]:
  d=F(D)-F(m,2) if kind=='ANISO' else F(D)
  w=F(p-2,2);R=p*a/(p-2);field=(d-a)/2;y=d-p*field
  for h in (0,1,2):
   yy=y-h;Rh=R-F(h)/w;assert yy==w*(Rh-d)
   rows.append({'kind':kind,'D':D,'p':p,'a':str(a),'m':m,'D_eff':str(d),'w':str(w),'R':str(Rh),'h':h,'y':str(yy),'tension_sign':int(yy<0)-int(yy>0),
                'IR_variance_diverges':d<=a,'fixed4_sign':int(d>4)-int(d<4)})
  if kind=='ANISO':
   # change a* ->4 at b' with log b'=log b/2; signs unchanged.
   assert (2*d-p*(2*d-2*a)/2)==2*y
 # Simple isotropic RG vs return identities, not anisotropic heat integral (separate F).
 ret=[]
 for p,q,a,be in itertools.product((3,4,5,6,8,10),(0,1,2),map(F,('1','3/2','2','5/2','4')),(F(0),F(1,2))):
  R=p*a/(p-2);Rq=(q+1)*a-be
  ret.append({'p':p,'q':q,'a':str(a),'beta':str(be),'R_RG':str(R),'R_return':str(Rq),'coincide':R==Rq})
 co=[]
 for D in range(1,11):
  a=F(2);yy={str(p):str(F(D)-p*(D-a)/2) for p in (2,4,6,8,10)}
  assert yy['2']=='2'
  co.append({'D':D,'y':yy})
 return {'rows':rows,'isotropic_return_comparison':ret,'multi_interaction':co}
def flows():
 rows=[]
 for y,c,g0 in itertools.product((-1.,0.,1.),(-.4,0.,.4),(.1,.4)):
  # u=1/g obeys u'=-y u+c. Finite pole only when denominator reaches zero.
  def exact(t):
   den=1/g0+c*t if y==0 else c/y+(1/g0-c/y)*math.exp(-y*t)
   return None if den<=0 else 1/den
  for t in (0.,.5,1.,2.,4.,8.):
   z=exact(t);num=None;err=None
   if z is not None:
    if t==0:num=g0
    else:
     r=solve_ivp(lambda L,u:[y*u[0]-c*u[0]**2],(0,t),[g0],rtol=2e-10,atol=1e-12,method='DOP853')
     assert r.success;num=float(r.y[0,-1])
    err=abs(num-z)/max(abs(z),1e-12);assert err<1e-7
   rows.append({'y':y,'c':c,'g0':g0,'ell':t,'g':z,'numerical':num,'relative_error':err,'status':'POLE_OR_BEYOND_REFUSE' if z is None else 'FINITE'})
 return rows
def specs():
 for sp in SPLITS:
  for D in range(1,11):
   if sp=='DEV':variants=[(p,a,0) for p,a in itertools.product((4,6),(1.5,2.,3.))]
   elif sp=='HELD_ANISO':variants=[(p,2.,m) for p,m in itertools.product((4,6,8),sorted({0,D//2,D}))]
   else:variants=[(p,a,0) for p,a in itertools.product((3,5,8,10),(1.25,2.5,4.))]
   for j,(p,a,m) in enumerate(variants):
    for rep in range(2):yield sp,D,j,p,a,m,rep
def group(spec):
 sp,D,j,p,a,m,rep=spec
 rng=np.random.default_rng(np.random.SeedSequence([SEED,SPLITS.index(sp),D,j,rep]))
 axes=[4.]*m+[2.]*(D-m) if sp=='HELD_ANISO' else [a]*D
 d=sum(a/x for x in axes);delta=(d-a)/2
 eta=.4 if sp in ('HIDDEN_FIELD','DECLARED_FIELD') else 0.
 h=1. if sp in ('HIDDEN_DERIVATIVE','DECLARED_DERIVATIVE') else 0.
 delta+=eta/2;gains=.35 if sp=='HIDDEN_RESPONSE_GAIN' else 0.
 amps=rng.uniform(-1,1,3);base=rng.uniform(.5,1.5,16)
 vol=np.prod(np.asarray([B**(a/v) for v in axes]),axis=0)
 # Separate controlled rescaled operator integral from the expression for y.
 sampled=base[:,None]*B[None,:]**(-delta)
 response=np.log(vol*np.mean(sampled**p,axis=0)*B**(-h))
 def measure(y):
  z=np.repeat(y,2)+rng.uniform(-EPS,EPS,2*len(B))
  return {'x':np.repeat(X,2).tolist(),'y':z.tolist(),'epsilon':EPS}
 return {'id':f'{sp}|{D}|{j}|{rep}','split':sp,'p':p,'declared_h':h if sp=='DECLARED_DERIVATIVE' else 0.,'declared_anomaly':sp=='DECLARED_FIELD',
         'G':measure(amps[0]+np.log(vol)),'K':measure(amps[1]+a*X),'F':measure(amps[2]-delta*X),'Y':measure(response+gains*X),
         'truth':{'D':D,'axes':axes,'a_ref':a,'D_eff':d,'delta':delta,'h':h,'eta_shift':eta,'gain':gains,'y':d-p*delta-h,'Y_response':response.tolist()}}
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args();assert sha(Path(__file__).parent/'PROTOCOL_S132_A_FR.md')==PROTO
 groups=[group(s) for s in specs()]
 dump(a.output,{'protocol_sha':PROTO,'atlas':atlas(),'flows':flows(),'groups':groups,'readings':len(groups)*32})
if __name__=='__main__':main()
