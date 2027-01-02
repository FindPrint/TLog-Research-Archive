"""Independent ideal-continuum calculation; not physical data or learned score."""
import argparse,json,math
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.special import gamma
from generate import DIMS,TRAIN_A,TRANSFER_A,p_return,label

def main():
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);a=p.parse_args()
 checks=0;rows=[];forced=0;maxerr=0
 # Independent quadrature after u=t*k^a avoids finite-domain tiny-tail loss.
 def P(r,t):
  # Integrate using v=u**r to remove the singularity at 0.
  # r*u^(r-1)du=dv, with exp(−v^(1/r)); truncate at u=100.
  upper=min(t,100.)
  val=quad(lambda y:math.exp(-y**(1/r)),0.,min(1.,upper)**r,epsabs=1e-11,epsrel=1e-11,limit=250)[0]
  if upper>1:
   val+=quad(lambda u:r*u**(r-1)*math.exp(-u),1.,upper,epsabs=1e-11,epsrel=1e-11,limit=250)[0]
  return val/t**r
 def band(r,T):
  # Integrate in dimensionless t/T; numerical scaling retains finite resolution.
  return T**(2-r)*quad(lambda s:s**(1-r)*gamma(r+1)*float(p_return(r,np.array(T*s)))/(gamma(r+1)/(T*s)**r),1,2,epsabs=1e-11,epsrel=1e-11)[0]
 for kind,aa in [('nominal',TRAIN_A),('new_transport',TRANSFER_A)]:
  for D in DIMS:
   for transport in aa:
    r=D/transport;sign=label(D,transport);fixed=label(D,2.)
    forced+=int(sign!=fixed)
    entry={'context':kind,'D':D,'a':transport,'r':r,'reference_D':2*transport,'spectral_d':2*r,'true_label':sign,'forced4_label':fixed,'bands':[]}
    for T in (16,256,4096):
     values=[]
     for tt in (T,2*T,4*T):
      y=float(p_return(r,np.array(tt)));ref=P(r,tt);rel=abs(y-ref)/y
      assert rel<2e-8,(r,tt,rel);checks+=1;maxerr=max(maxerr,rel);values.append(y)
     b0,b1=band(r,T),band(r,2*T);slope=math.log(b1/b0,2)
     if T==4096:
      assert abs(slope-(2-r))<1e-9,(r,slope);checks+=1
     entry['bands'].append({'T':T,'P':values,'band_moment1':[b0,b1],'slope_log2':slope,'asymptotic_slope':2-r,'TLog_like_delta':-2*math.log(b1/b0)})
    rows.append(entry)
 out={'scope':'ideal continuum Lebesgue density and positive relaxation spectrum; finite realization cannot prove divergence; no physical data','rows':rows,'forced4_wrong':forced,'total_cells':len(rows),'assertions':checks,'max_independent_return_relative_error':maxerr}
 a.output.write_text(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+'\n')
if __name__=='__main__':main()
