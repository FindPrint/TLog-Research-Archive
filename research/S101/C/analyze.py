"""S101-C preregistered two-size fixed comparison and chain-level support audit."""
import csv, json, argparse, hashlib, math
from pathlib import Path
import numpy as np

SIZES={2:(12,20),3:(8,12),4:(6,9),5:(5,7)}
MODELS=['log_half','constant','power_half','power_minus_quarter','ising_critical_fixed','R2','R3','R4','R5']
OBS=('direct_L2','fluct_L2','ratio')
def read(path):
    with path.open() as f:return list(csv.DictReader(f))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def v(row,key):return float(row[key])
def finite_or_none(x):return float(x) if np.isfinite(x) else None
def stats(z,f,D,L,beta,h):
    # z/f are means by independent whole chains, dimensions: m, m², S(k)
    m2,sk=z.mean(axis=0)[1:]
    chi=beta*L**D*m2
    xi=math.sqrt(L**D*m2/sk-1)/(2*L*math.sin(math.pi/L)) if sk>0 and L**D*m2>sk else math.nan
    X=f.mean(axis=0)[0]/h
    return np.array([X/L**2,chi/L**2,X/chi,xi]) if chi>0 and h>0 else np.full(4,np.nan)
def logfactor(name,D,L0,L):
    ell=math.log(L/L0)
    loglog=math.log(math.log(L)/math.log(L0))
    if name=='constant':return 0.
    if name=='log_half':return .5*loglog
    if name=='power_half':return .5*ell
    if name=='power_minus_quarter':return -.25*ell
    if name=='ising_critical_fixed':
        return {2:-.25*ell,3:-.036*ell,4:.5*loglog,5:.5*ell}[D]
    R=int(name[1:])
    return .5*loglog if D==R else max(D-R,0)*ell/2
def interval(x):
    y=np.asarray(x,float);good=np.isfinite(y);n=int(good.sum())
    return {'n_valid':n,'ci95':np.quantile(y[good],[.025,.975]).tolist() if n>=160 else None}
def analytic():
    witnesses=[]
    for a,b in [(6.,9.),(12.,18.),(64.,96.),(1024.,1536.)]:
        p=.5
        slope=p*math.log(math.log(b)/math.log(a))/math.log(b/a)
        mid=math.sqrt(a*b)
        def F(L):return p*math.log(math.log(L)/math.log(a))
        assert abs(F(b)-slope*math.log(b/a))<1e-15
        witnesses.append(dict(L0=a,L1=b,slope=slope,abs_log_difference_mid=abs(F(mid)-slope*math.log(mid/a))))
    # Equal standardized shape, finite field selected by zero-field scale;
    # tilting symmetric +/-sigma yields X/chi=tanh(c)/c exactly.
    c=.8;ratios=[]
    for sig in (.01,.03,.1,.2,.5):
        for N in (144,1296,100000):
            beta=.2;h=c/(beta*N*sig);chi=beta*N*sig**2
            resp=sig*math.tanh(beta*N*h*sig)/h
            assert abs(resp/chi-math.tanh(c)/c)<1e-14
            ratios.append(dict(sigma=sig,N=N,h=h,ratio=resp/chi))
    # unmeasured state factor can produce same endpoints and all intermediates:
    # y=L^q A(state(L)), A=e^t, t=p ln(ln L/ln L0)-q ln(L/L0).
    q=.25; L0=6.; power_state=[]
    for L in (6.,7.,8.,9.,12.,18.):
        t=.5*math.log(math.log(L)/math.log(L0))-q*math.log(L/L0)
        observed=math.exp(t)*(L/L0)**q
        reference=math.sqrt(math.log(L)/math.log(L0))
        assert abs(observed-reference)<1e-14
        power_state.append(dict(L=L,unobserved_state=t,apparent_log=reference,power_with_state=observed))
    return dict(two_point_interpolation=witnesses,field_normalization=ratios,gaussian_ratio=1.,rademacher_ratio=math.tanh(c)/c,
        confounded_crossover=power_state,
        limitations=['Two positive points identify neither log vs power nor plateau; fitted slope would consume HELD.',
        'The state factor is a constructive non-identifiability witness, not measured Ising state.',
        'Standardized fixed shape and finite standardized field can force a locally constant q without a logarithmic law.'])
def analysis(src):
    mp=read(src/'MATCH_PLAN.csv');p=read(src/'CONFIRM_PLAN.csv');a=read(src/'aggregate.csv')
    assert len(mp)==len(a)==8
    assert len({r['seed'] for r in p})==len(p)
    assert len({r['raw'] for r in p})==len(p)
    assert {(int(x['D']),int(x['L'])) for x in mp}=={(d,L) for d,ls in SIZES.items() for L in ls}
    rng=np.random.default_rng(101313)
    cells={}; raw_hashes={}; checks=0
    for D,ls in SIZES.items():
        for i,L in enumerate(ls):
            sel=lambda r:int(r['D'])==D and int(r['L'])==L
            m=next(r for r in mp if sel(r));ag=next(r for r in a if sel(r))
            assert m['split']==ag['split']==('DEV' if i==0 else 'HELD')
            cell=dict(D=D,L=L,split=ag['split'],B=ag)
            if m['qualified_pilot']!='1':
                assert not [x for x in p if sel(x)] and ag['qualified']=='0'
                cells[D,L]=(cell,None,None);continue
            beta,h=float(m['beta']),float(m['h'])
            assert beta>0 and h>0
            assert abs(beta*L**D*h*math.sqrt(float(m['m2_pilot']))-.8)<1e-12
            arms=[]
            for arm,expected_h in [('ZERO',0.),('FIELD',h)]:
                rows=sorted([r for r in p if sel(r) and r['idx']==arm],key=lambda r:int(r['chain']))
                assert [int(r['chain']) for r in rows]==list(range(6))
                moments=[]
                for r in rows:
                    assert float(r['h'])==expected_h and float(r['beta'])==beta
                    path=src/r['raw'];raw_hashes[r['raw']]=sha(path)
                    x=np.loadtxt(path,delimiter=',',skiprows=1)
                    assert x.shape==(int(r['n']),5) and np.isfinite(x).all()
                    assert np.array_equal(x[:,0],np.arange(len(x)))
                    m0=x[:,2];assert np.max(abs(m0))<=1
                    moments.append((m0.mean(),np.mean(m0*m0),x[:,3].mean()));checks+=5
                arms.append(np.array(moments))
            z,f=arms; s=stats(z,f,D,L,beta,h)
            reported=[v(ag,'response')/L**2,v(ag,'chi_fluct')/L**2,v(ag,'response_ratio'),v(ag,'xi_over_L')]
            assert np.allclose(s,reported,atol=1e-11,rtol=1e-10,equal_nan=True)
            checks+=4
            boot=np.stack([stats(z[rng.integers(6,size=6)],f[rng.integers(6,size=6)],D,L,beta,h) for _ in range(200)])
            qual=(ag['qualified']=='1' and v(ag,'xi_over_L_ci_lo')>=.55-1e-14 and v(ag,'xi_over_L_ci_hi')<=.75+1e-14 and v(ag,'response_ci_lo')>0 and np.isfinite(s).all() and min(s)>0)
            # Additional reproducibility and resolution verification; never recover rejected B cells.
            cell.update(C_qualified=bool(qual),computed=dict(zip((*OBS,'xi_over_L'),map(finite_or_none,s))),boot={k:interval(boot[:,j]) for j,k in enumerate((*OBS,'xi_over_L'))})
            cells[D,L]=(cell,s,boot)
    comparisons=[]; cross={k:{'abs_errors':[],'boot':[]} for k in MODELS}
    for D,(L0,L) in SIZES.items():
        c0,s0,b0=cells[D,L0];c1,s1,b1=cells[D,L]
        row=dict(D=D,L0=L0,L=L,status='NON_ESTIMABLE_B_SUPPORT',comparisons={},qualified=False)
        if s0 is not None and s1 is not None and np.isfinite(s0).all() and np.isfinite(s1).all() and min(s0)>0 and min(s1)>0:
            diff=s1[3]-s0[3];diffci=interval(b1[:,3]-b0[:,3])
            state_ok=abs(diff)<=.10 and diffci['ci95'] is not None and diffci['ci95'][0]<=0<=diffci['ci95'][1]
            qualified=bool(c0['C_qualified'] and c1['C_qualified'] and state_ok)
            row.update(status='DESCRIPTIVE_FIXED_NO_CAL' if qualified else 'NON_ESTIMABLE_MATCH_OR_SUPPORT_FIXED_DIAGNOSTIC_ONLY',qualified=qualified,
                       state_delta=float(diff),state_delta_boot=diffci)
            for j,k in enumerate(OBS):
                observed=math.log(s1[j]/s0[j]);bb0=b0[:,j];bb1=b1[:,j]
                good=(bb0>0)&(bb1>0)&np.isfinite(bb0)&np.isfinite(bb1);bd=np.full(200,np.nan);bd[good]=np.log(bb1[good]/bb0[good])
                base=abs(logfactor('log_half',D,L0,L)-bd)
                scores={}
                for name in MODELS:
                    target=logfactor(name,D,L0,L);err=target-observed
                    errboot=abs(target-bd)
                    sc=dict(log_factor=target,prediction=float(s0[j]*math.exp(target)),signed_error=err,MAE_log=abs(err),gain_vs_log_half=abs(err)-abs(logfactor('log_half',D,L0,L)-observed),gain_boot=interval(errboot-base))
                    scores[name]=sc
                    if j==0 and qualified:cross[name]['abs_errors'].append(abs(err));cross[name]['boot'].append(errboot)
                row['comparisons'][k]=dict(log_change=observed,log_change_boot=interval(bd),models=scores)
        comparisons.append(row)
    n=sum(x['qualified'] for x in comparisons)
    crossres={}
    for name,item in cross.items():
        errors=item['abs_errors']
        crossres[name]={'n_dimensions':len(errors),'MAE_log':float(np.mean(errors)) if errors else None}
        if errors:
            boot=np.mean(item['boot'],axis=0);base=np.mean(cross['R4']['boot'],axis=0)
            crossres[name]['gain_vs_R4_boot']=interval(boot-base)
    return dict(source_hashes={x:sha(src/x) for x in ('MATCH_PLAN.csv','CONFIRM_PLAN.csv','aggregate.csv')},raw_hashes=raw_hashes,
                independent_chain_assertions=checks,analytic=analytic(),cells=[x[0] for x in cells.values()],pairs=comparisons,
                cross_D=crossres,n_qualified_pairs=n,all_cross_D_support=n==4,gate_D4=False,gate_R4=False,
                gate_reason='No CAL and only one HELD size per D; no parameter fitting, no discriminating logarithmic or reference confirmation. Fixed predictions are diagnostics only.')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path,nargs='?');p.add_argument('output',type=Path);p.add_argument('--analytic',action='store_true');a=p.parse_args()
    result=analytic() if a.analytic else analysis(a.source)
    a.output.write_text(json.dumps(result,allow_nan=False,indent=2,sort_keys=True)+'\n')
