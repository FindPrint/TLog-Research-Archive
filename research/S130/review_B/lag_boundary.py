"""Independent closed-form finite-change direction of AR(2) lag two."""
from pathlib import Path
import json,math,sys
root=Path(sys.argv[1]); out=Path(sys.argv[2])
data=json.loads((root/'public/evidence/measurements.json').read_text())
di=json.loads((root/'public/diagnostic.json').read_text())
summary=[];count=0
def ck(x):
 global count;assert x;count+=1
by={r['g']:r for r in di['analytic']}
for r in data:
 g=r['g'];w=r['w'];r1=r['r0']-.08;r2=r['r0']+.08
 c=math.cos(w);t1=r1**2;t2=r2**2
 # finite change Δrho2 = Δt [4cos²w/((1+t1)(1+t2))-1]
 v=(t2-t1)*(4*c*c/((1+t1)*(1+t2))-1)
 omega_star=math.acos(math.sqrt((1+t1)*(1+t2))/2)
 row=by[g];z=row['theory'];actual=z['UP']['rho2']-z['DOWN']['rho2']
 ck(math.isclose(v,actual,rel_tol=1e-10,abs_tol=1e-14))
 ck((w<omega_star)==(v>0));ck(row['rho2_sign']==('UP' if v>0 else 'DOWN'))
 ck(z['UP']['rho1']>z['DOWN']['rho1'])
 ck(z['UP']['tau']>z['DOWN']['tau'])
 # common input radius r fixed; finite contrasts not independent.
 summary.append(dict(g=g,split=r['split'],w=w,threshold=omega_star,direction=row['rho2_sign']))
 # exact derivative check central secant at midpoint.
 r0=r['r0'];h=1e-6
 f=lambda r:4*r*r*c*c/(1+r*r)-r*r
 deriv=2*r0*(4*c*c/(1+r0*r0)**2-1)
 ck(math.isclose((f(r0+h)-f(r0-h))/(2*h),deriv,rel_tol=1e-6,abs_tol=1e-9))
he=[r for r in summary if r['split'].startswith('HELD')]
ck(len(he)==10);ck(sum(r['direction']=='UP' for r in he)==5)
z={'assertions':count,'groups':len(summary),'held':len(he),'held_up':sum(r['direction']=='UP' for r in he),'held_down':sum(r['direction']=='DOWN' for r in he),'rows':summary}
out.write_text(json.dumps(z,indent=2)+'\n');print({k:v for k,v in z.items() if isinstance(v,int)})
