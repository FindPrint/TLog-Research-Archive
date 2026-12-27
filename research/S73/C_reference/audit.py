"""Independent arithmetic and acquisition label audit; never refit thresholds."""
import hashlib, math, json, csv, itertools
from pathlib import Path
from fractions import Fraction as Q
import numpy as np
P=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run():
    checks={}
    # first-order exact: potential at coexistence and derivative/equilibrium curvature
    n=0
    for b in [Q(1,2),Q(1),Q(2),Q(3)]:
        a=-3*b*b/16; q=3*b/4
        assert -a*q/2-b*q*q/4+q*q*q/6==0
        assert a+b*q-q*q==0
        assert -a-3*b*q+5*q*q>0
        assert -a>0
        assert b*b+4*(-b*b/4)==0
        n+=5
    checks['sextic_rational']=n
    # ODE exact algebra: at positive equilibrium x^(2p)=a/b; V''=2pa
    n=0
    for p,a,b in itertools.product(range(1,4),[Q(1,3),Q(2),Q(7,4)],[Q(2),Q(1,2)]):
        q=a/b
        assert a-b*q==0 and -a+(2*p+1)*b*q==2*p*a
        n+=2
    checks['continuous_rational']=n
    for split,base,N in [('DEV',731000,24),('HELD',732000,48)]:
        folder=P/split; f=json.loads((folder/'FITS.json').read_text()); b=json.loads((folder/'BATTERIES.json').read_text()); results=json.loads((folder/'RESULTS.json').read_text()); model=json.loads((P/'DEV/MODEL.json').read_text())
        assert sorted(set(z['seed'] for z in f))==list(range(base,base+N))
        assert len(f)==3*N and len(b)==24*N
        for i in range(N):
            rr=[z for z in f if z['seed']==base+i]
            assert len({z['alias_sha'] for z in rr})==1 and sorted(z['condition'] for z in rr)==[-1,0,1]
            assert len({z['p'] for z in rr})==1 and rr[0]['p']==i//(N//3)+1 
            assert {np.sign(z['a']) for z in rr}=={-1,0,1}
            ss=[z for z in b if z['seed']==base+i]
            assert len(ss)==24 and all(len(z['fields'])==29 for z in ss)
        for key in ['red','complementary','direct']:
            err=sum(np.sign(z[key])!=z['condition'] for z in f if z['condition'])
            assert abs(err/(2*N)-results['acquisition']['BER'][key])<1e-12
        # per route held sign threshold and choice freeze
        for k,ds in model.items():
            route,field=k.split('_',1)
            r=[z for z in b if z['route']==route and z['observation']=='calibrated' and z['n']==128 and z['duration']==8 and z['condition']!=0]
            assert len(r)==2*N
            for name,z in ds.items():
                err=sum(z0['fields'][field] is None or np.sign(z0['fields'][field]-z['threshold'])*z['orientation']!=z0['condition'] for z0 in r)
                assert err==results['reference'][k][name]['errors'],(split,k,name,err)
        n=0
        for z in csv.DictReader((folder/'SCALE.csv').open()):
            d,r,vbase,vscale,df,nf,rf,N0=map(float,[z[k] for k in ('d','r','T_base','T_scaled','d_factor','n_factor','r_factor','n')])
            assert abs(vbase-(d-r)*math.log(N0))<1e-12 and abs(vscale-(d*df-r*rf)*math.log(N0*nf))<1e-12
            n+=2
        checks[split]={'groups':N,'batteries':len(b),'field_objects':len(b)*29,'fit_labels':len(f),'reference_scores':16,'arithmetic_checks':n}
    (P/'AUDIT.json').write_text(json.dumps(checks,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':run()
