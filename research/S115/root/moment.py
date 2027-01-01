"""Conditional cutoff return integral, no real-data claim."""
import math,itertools,json
from pathlib import Path
from scipy.integrate import quad
from scipy.special import gammaln,gammaincc,exp1
H=Path(__file__).resolve().parent;rows=[];checks=0;maxrel=0
for D,a,p in itertools.product(range(1,11),(.5,1.,1.5,2.),(0,1,2)):
 B=p+1-D/a;seq=[]
 for k in range(1,8):
  r=10.**-k;Y=math.log(100/r)
  # Work in log-domain y with integral normalized by maximum log-integrand.
  ym=max(0.,math.log(B/r)) if B>0 else 0.
  s=B*ym-r*math.exp(ym)
  z=quad(lambda y:math.exp(B*y-r*math.exp(y)-s),0,Y,epsabs=1e-11,epsrel=1e-11,limit=300)[0]
  L=math.log(z)+s
  assert math.isfinite(L);checks+=1
  if B>0:
   exact=-B*math.log(r)+float(gammaln(B))+math.log(float(gammaincc(B,r)))
   err=abs(math.expm1(L-exact));assert err<1e-8;checks+=1;maxrel=max(maxrel,err)
  elif B==0:
   exact=math.log(float(exp1(r)));err=abs(math.expm1(L-exact));assert err<1e-8;checks+=1;maxrel=max(maxrel,err)
  else:assert math.exp(L)<=-1/B+1e-12;checks+=1
  if seq:assert L>=seq[-1]['logI']-1e-12;checks+=1
  seq.append({'r':r,'logI':L})
 recent_slope=(seq[-1]['logI']-seq[-2]['logI'])/math.log(10)
 if B>0:err=abs(recent_slope-B)
 elif B==0:err=abs(math.exp(seq[-1]['logI'])+math.log(seq[-1]['r'])+0.5772156649015329)
 else:err=abs(math.exp(seq[-1]['logI'])-(-1/B))/(-1/B)
 rows.append({'D':D,'alpha':a,'p':p,'critical_D':a*(p+1),'B':B,'regime':'power' if B>0 else 'log' if B==0 else 'finite','recent_log_slope':recent_slope,'asymptotic_error_at_r_1e_7':err,'sequence':seq})
out={'checks':checks,'cells':len(rows)*7,'max_quadrature_relative_error':maxrel,'marginal_cases':[{'D':r['D'],'alpha':r['alpha'],'p':r['p'],'last_I':math.exp(r['sequence'][-1]['logI']),'log_asymp_error':r['asymptotic_error_at_r_1e_7']} for r in rows if r['regime']=='log'],'rows':rows}
(H/'moment_results.json').write_text(json.dumps(out,allow_nan=False,sort_keys=True,separators=(',',':'))+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='rows'},indent=2))
