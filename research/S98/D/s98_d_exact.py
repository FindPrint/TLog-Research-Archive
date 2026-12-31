"""S98-D controls; no external code, private data or imported TLog source."""
from fractions import Fraction as Q
import json, math
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp, quad

def constant_flow(t,D,R,s,a,u0):
    k=s*(R-D)
    integral=t if k==0 else math.expm1(k*t)/k
    return u0*math.exp(k*t)/(1+a*u0*integral)

def variable_flow(t,D,R,s,a,u0):
    K=lambda t: -s*quad(lambda x:D(x)-R,0,t,epsabs=1e-12,epsrel=1e-12)[0]
    I=quad(lambda x:math.exp(K(x)),0,t,epsabs=1e-12,epsrel=1e-12)[0]
    return u0*math.exp(K(t))/(1+a*u0*I)

def check_flows():
    max_u=0.; max_identity=0.; max_var=0.; n=0
    for R in [2,4,8]:
        for D in list(range(1,11))+[R-1e-10,R+1e-10]:
            for t in [.01,.1,1,2,6]:
                s,a,u0=1.,.5,.2
                fun=lambda l,y:[s*(R-D)-a*math.exp(y[0]),math.exp(y[0])]
                ref=solve_ivp(fun,[0,t],[math.log(u0),0],method='DOP853',rtol=2e-12,atol=2e-13)
                assert ref.success
                got=constant_flow(t,D,R,s,a,u0)
                z,I=ref.y[:,-1];u=math.exp(z)
                d1=abs(got-u);d2=abs(math.log(u/u0)+s*(D-R)*t+a*I)
                assert d1<2e-9 and d2<2e-9
                max_u=max(max_u,d1);max_identity=max(max_identity,d2);n+=1
    D=lambda l:4+.8*math.sin(l)
    for t in [.01,.1,1,2,6,2*math.pi]:
        ref=solve_ivp(lambda l,y:[(4-D(l))*y[0]-.5*y[0]**2,y[0]],[0,t],[.2,0.],method='DOP853',rtol=2e-12,atol=2e-13)
        u,I=ref.y[:,-1]; pred=variable_flow(t,D,4,1,.5,.2)
        e=max(abs(u-pred),abs(math.log(u/.2)+quad(lambda l:D(l)-4,0,t)[0]+.5*I))
        assert e<2e-9;max_var=max(max_var,e)
    # Piecewise constant slope on equal log intervals: cancellation is exact.
    d1,d2=Q(3),Q(5);R=Q(4);length=Q(1)
    t1,t2=(d1-R)*length,(d2-R)*length
    assert t1+t2==0 and abs(t1)+abs(t2)==2
    assert sum((d1-R)*Q(1,i) for i in [2,2])==t1
    # Same constant d and reference; n doubles with fixed physical b.
    assert (3-4)*math.log(2*128)-(3-4)*math.log(128)==-math.log(2) or abs((3-4)*math.log(2*128)-(3-4)*math.log(128)+math.log(2))<1e-14
    return dict(constant_cases=n, max_error_solution=max_u,max_error_log_identity=max_identity,variable_cases=6,max_error_variable=max_var,compensation=dict(net=str(t1+t2),negative=str(-t1),positive=str(t2)))

def risk(q1,q2,c,r):
    # joint: both correct, only proxy1, only proxy2, neither
    p=[c,q1-c,q2-c,1-q1-q2+c]
    assert min(p)>=0 and sum(p)==1
    cov=p[0]+p[3]
    fixed=(r+Q(1,2))/2
    single=q1*r+(1-q1)*Q(1,2)
    if cov==0:return cov,None,fixed,single
    # exact sum over four categories versus formula
    err=(p[0]*r+p[3]*Q(1,2))/cov
    enum=sum(p[i]*v for i,v in [(0,r),(3,Q(1,2))])/cov
    assert err==enum
    assert p[0]+p[1]==q1 and p[0]+p[2]==q2
    return cov,err,fixed,single

def main():
    out={'flows':check_flows(), 'context_grid':{},'named_examples':{}}
    counts={'all':0,'no_coverage':0,'better_fixed':0,'equal_fixed':0,'worse_fixed':0,'better_single':0,'equal_single':0,'worse_single':0}
    for i in range(9):
        for j in range(9):
            q1,q2=Q(i,8),Q(j,8)
            for n in range(65):
                c=Q(n,64)
                if not max(Q(0),q1+q2-1)<=c<=min(q1,q2):continue
                for r in [Q(0),Q(1,4),Q(1,2),Q(3,4),Q(1)]:
                    cov,err,fixed,single=risk(q1,q2,c,r);counts['all']+=1
                    if err is None:counts['no_coverage']+=1;continue
                    for name,base in [('fixed',fixed),('single',single)]:
                        label='better' if err<base else 'worse' if err>base else 'equal'
                        counts[label+'_'+name]+=1
    for key,q1,q2,c,r in [
        ('independent',Q(3,4),Q(3,4),Q(9,16),Q(0)),
        ('shared_errors',Q(3,4),Q(3,4),Q(3,4),Q(0)),
        ('inverted_context',Q(1,4),Q(1,4),Q(1,16),Q(0)),
        ('inverted_informative_channel',Q(3,4),Q(3,4),Q(9,16),Q(1))]:
        vals=risk(q1,q2,c,r);out['named_examples'][key]=dict(zip(['coverage','risk_retained','fixed_risk_matched','single_proxy_risk_matched'],map(str,vals)))
    assert out['named_examples']['independent']['risk_retained']=='1/20'
    assert out['named_examples']['inverted_context']['risk_retained']=='9/20'
    assert out['named_examples']['shared_errors']['risk_retained']=='1/8'
    assert out['named_examples']['inverted_informative_channel']['risk_retained']=='19/20'
    out['context_grid']=counts
    print(json.dumps(out,indent=2,sort_keys=True))
if __name__=='__main__':main()
