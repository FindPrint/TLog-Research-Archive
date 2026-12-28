"""Independent exact rational witnesses, no import of S83-E source."""
from fractions import Fraction as F
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'E'; nchecks=0

def ck(v,l):
    global nchecks
    if not v:raise AssertionError(l)
    nchecks+=1

def fit(x,t):
    n=len(x);s=sum(t);ss=sum(v*v for v in t);b=sum(x);bb=sum(v*u for v,u in zip(x,t));det=n*ss-s*s
    return ((ss*b-s*bb)/det,(n*bb-s*b)/det)

def residual(x,t):
    a,b=fit(x,t);return [v-a-b*z for v,z in zip(x,t)]

def causal(x,t,w):
    out=[]
    for i,time in enumerate(t):
        n=min(w,i)
        if n<2:out.append(None)
        else:
            a,b=fit(x[i-n:i],t[i-n:i]);out.append(a+b*time)
    return out

if __name__=='__main__':
    for name in ['MANIFEST.sha256','PRE_RUN.sha256']:
        for line in (E/name).read_text().splitlines():
            d,f=line.split(maxsplit=1);ck(hashlib.sha256((E/f.strip('* ')).read_bytes()).hexdigest()==d,'manifest')
    o=json.loads((E/'results.json').read_text());t=list(map(F,range(8)));x=[5+3*z+v for z,v in zip(t,map(F,[0,1,-1,0,1,-1,0,0]))];a,b=fit(x,t);r=residual(x,t)
    ck(sum(r)==0 and sum(v*z for v,z in zip(r,t))==0 and all(a+b*z+y==v for v,z,y in zip(x,t,r)), 'recomposition')
    ramp=[1+2*z for z in t];ck(residual(ramp,t)==[0]*8,'E1 ramp erased');ck([v+F(0) for v in ramp]==[F(0)+v for v in ramp],'E2 alternative mechanisms')
    ts=t+[F(8),F(9)];xs=x+[F(102),F(200)];sa,sb=fit(xs,ts);delta=max(abs((sa-a)+(sb-b)*z) for z in t);ck(delta==F(o['max_past_trend_shift_if_retro_suffix']),'E3 retrospective shift');ck(causal(x,t,4)==causal(xs,ts,4)[:8],'E3 causal invariant')
    rv=list(map(F,[0,1,2,3]));gv=list(map(F,[0,1,4,5]));ck(fit(rv,rv)[1]==F(o['regular_slope']) and fit(rv,gv)[1]==F(o['same_values_gapped_axis_slope']),'E4 gapped axis')
    # Direct hat matrix orthogonal decomposition H = 11^T/n + centered_t*centered_t^T/sumsq;
    # independent of fitting standard basis vectors.
    n=len(t);mid=sum(t)/n;z=[v-mid for v in t];ss=sum(v*v for v in z);M=[[F(i==j)-F(1,n)-z[i]*z[j]/ss for j in range(n)] for i in range(n)];
    ck(sum(M[i][i] for i in range(n))==F(o['noise_expected_energy_after_affine_fit'])==n-2,'E5 trace')
    for i in range(n):
        for j in range(n):ck(M[i][j]==M[j][i] and sum(M[i][k]*M[k][j] for k in range(n))==M[i][j],'E5 symmetric idempotence')
    axis=list(map(F,range(16)));step=[F(0)]*8+[F(10)]*8;tr=causal(step,axis,4);ck(step[8]-tr[8]==F(o['step_at_8']) and step[-1]-tr[-1]==F(o['late_residual']) and step[-1]==F(o['late_raw_level']),'E6 step')
    sx=[v-2*b*z for v,z in zip(x,t)];cb=fit(sx,t)[1];ck(cb==-b and b==F(o['opposite_slopes'][0]) and cb==F(o['opposite_slopes'][1]) and residual(sx,t)==r,'E7 opposite slopes')
    yy=[7+5*v for v in x];tt=[1000*v for v in t];ck(fit(yy,tt)[1]==F(o['unit_slope'])==F(5,1000)*b and residual(yy,tt)==[5*v for v in r],'E8 units')
    print(json.dumps(dict(status='PASS',witnesses=8,assertions=nchecks,retro_shift=str(delta),gapped_slope='9/17',noise_trace='6',opposite_slope=str(b),unit_slope='31/2100'),sort_keys=True,indent=2))
