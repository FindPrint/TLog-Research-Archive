import sys, json, math
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from analyze import read,sha,stats,interval
NAMES=('constant','log_fixed','power_plus','power_minus','power_fit','log_fit','plateau1','plateau2','plateau_log','bernoulli','reciprocal_signed')
Ls=(6,7,9,12)
def models(y0,yc,L):
    x=math.log(7/6);t=math.log(L/6);w=math.log(math.log(7)/math.log(6));z=math.log(math.log(L)/math.log(6));ratio=yc/y0
    out={
      'constant':(y0,False),'log_fixed':(y0*math.exp(.5*z),False),'power_plus':(y0*math.exp(.5*t),False),'power_minus':(y0*math.exp(-.25*t),False)}
    for n,a,b in [('power_fit',math.log(ratio)/x,t),('log_fit',math.log(ratio)/w,z)]:
        p=float(np.clip(a,-2,2));out[n]=(y0*math.exp(p*b),p!=a)
    for n,a,b in [('plateau1',6/7,6/L),('plateau2',(6/7)**2,(6/L)**2),('plateau_log',math.log(6)/math.log(7),math.log(6)/math.log(L))]:
        v=(ratio-a)/(1-a);vv=float(np.clip(v,math.exp(-10),math.exp(10)));out[n]=(y0*(vv+(1-vv)*b),v!=vv)
    # normalized inverse y/y0 = 1/(1+c*t) ; c=A*y0, positive lower/upper c for Bernoulli.
    c=(1/ratio-1)/x
    for n,lb in [('bernoulli',0),('reciprocal_signed',-.95/math.log(12/6))]:
        cc=float(np.clip(c,lb,1e4*y0));out[n]=(y0/(1+cc*t),cc!=c)
    return out
def cell(src,L,rng):
    ag=next((r for r in read(src/'aggregate.csv') if int(r['D'])==4 and int(r['L'])==L),None)
    if ag is None:raise ValueError('missing cell')
    p=[r for r in read(src/'CONFIRM_PLAN.csv') if int(r['D'])==4 and int(r['L'])==L]
    hsh={}
    if not p:
        assert ag['qualified']=='0'
        return ag,None,None,False,hsh
    beta,h=float(ag['beta']),float(ag['h'])
    chains=[]
    for arm,H in [('ZERO',0.),('FIELD',h)]:
        rows=sorted([r for r in p if r['idx']==arm],key=lambda r:int(r['chain']))
        assert [int(r['chain']) for r in rows]==list(range(6))
        mo=[]
        for r in rows:
            assert float(r['h'])==H and float(r['beta'])==beta
            raw=src/r['raw'];hsh[r['raw']]=sha(raw)
            a=np.loadtxt(raw,delimiter=',',skiprows=1)
            assert a.shape==(int(r['n']),5) and np.isfinite(a).all()
            m=a[:,2];mo.append((m.mean(),np.mean(m*m),a[:,3].mean()))
        chains.append(np.array(mo))
    z,f=chains;y=stats(z,f,4,L,beta,h)
    assert np.allclose(y,[float(ag['response'])/L**2,float(ag['chi_fluct'])/L**2,float(ag['response_ratio']),float(ag['xi_over_L'])],rtol=1e-10,atol=1e-12,equal_nan=True)
    b=np.stack([stats(z[rng.integers(6,size=6)],f[rng.integers(6,size=6)],4,L,beta,h) for _ in range(200)])
    q=ag['qualified']=='1' and float(ag['xi_over_L_ci_lo'])>=.55-1e-14 and float(ag['xi_over_L_ci_hi'])<=.75+1e-14 and float(ag['response_ci_lo'])>0 and np.isfinite(y).all() and min(y)>0
    return ag,y,b,bool(q),hsh
def main(r0,bx):
    rng=np.random.default_rng(101314)
    c={L:cell(r0 if L in (6,9) else bx,L,rng) for L in Ls}
    out={'cells':{},'state_pair':{},'metrics':{},'primary_gate':False,'reason':'One new HELD only; old L9 observed and refused; no cross-D reference test.'}
    for L,(ag,y,b,q,hsh) in c.items():
        out['cells'][L]=dict(B=ag,qualified=q,hashes=hsh,computed=[float(t) if np.isfinite(t) else None for t in y] if y is not None else None)
    _,y0,b0,q0,_=c[6]
    for L in (7,9,12):
        _,y,b,q,_=c[L]
        if y is None or y0 is None:out['state_pair'][L]={'qualified':False};continue
        diff=float(y[3]-y0[3]);ci=interval(b[:,3]-b0[:,3])
        out['state_pair'][L]=dict(delta=diff,ci=ci,qualified=bool(q0 and q and abs(diff)<=.1 and ci['ci95'] is not None and ci['ci95'][0]<=0<=ci['ci95'][1]))
    out['qualified_new_duel']=all(out['state_pair'][L]['qualified'] for L in (7,12))
    y7,b7=c[7][1:3];y12,b12=c[12][1:3]
    if any(v is None or not np.isfinite(v).all() or min(v)<=0 for v in [y0,y7,y12]):return out
    for j,target in enumerate(('direct_L2','fluct_L2','ratio')):
        yy=y12[j];pred=models(y0[j],y7[j],12);old=models(y0[j],y7[j],9);mod={}
        draws={n:np.full(200,np.nan) for n in NAMES}
        for k in range(200):
            u,v,w=b0[k,j],b7[k,j],b12[k,j]
            if all(np.isfinite([u,v,w])) and min(u,v,w)>0:
                for n,(p,_) in models(u,v,12).items():draws[n][k]=abs(math.log(p/w))
        for n,(p,bound) in pred.items():
            e=math.log(p/yy);o=c[9][1]
            mod[n]=dict(predicted_L12=p,observed_L12=float(yy),signed_log_error=e,MAE_log=abs(e),boundary=bool(bound),gain_comp_minus_log_fixed=interval(draws[n]-draws['log_fixed']),
                        old_L9_predicted=old[n][0],old_L9_observed=float(o[j]) if o is not None and np.isfinite(o[j]) else None)
        out['metrics'][target]=mod
    return out
if __name__=='__main__':
    a=main(Path(sys.argv[1]),Path(sys.argv[2]))
    Path(sys.argv[3]).write_text(json.dumps(a,allow_nan=False,sort_keys=True,indent=2)+'\n')
