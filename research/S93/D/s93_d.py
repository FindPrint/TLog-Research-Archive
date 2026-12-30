from pathlib import Path
import importlib.util, sys, math, json, hashlib
import numpy as np
ROOT=Path(__file__).resolve().parent
MONO=ROOT.parent/'TLog_V3_4_0_Universel_Candidate.py'
SHA='e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e'
assert hashlib.sha256(MONO.read_bytes()).hexdigest()==SHA
spec=importlib.util.spec_from_file_location('s93_native',MONO)
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
checks=0
maxerr={}
def same(name,a,b,tol=2e-10):
    global checks
    e=float(np.max(np.abs(np.asarray(a)-np.asarray(b))))
    maxerr[name]=max(maxerr.get(name,0),e)
    assert e<tol,(name,e)
    checks+=1
def sums(s,h):
    return [float(np.sum(s*h)),float(np.sum(np.maximum(s,0)*h)),float(np.sum(np.minimum(s,0)*h)),float(np.sum(np.abs(s)*h))]
rng=np.random.default_rng(93004)
fails=0; nchanged=0; arbitrary_magnitude=[]
for _ in range(512):
    h=rng.uniform(.03,.8,12); ell=np.r_[0,np.cumsum(h)]
    s=rng.uniform(-2,2,12)
    q=np.exp(4*ell+np.r_[0,np.cumsum(s*h)]); ref=np.exp(4*ell)
    rr=np.exp(ell); out=m.scale_tension(rr,q,ref)
    want=sums(s,h)
    same('native_local',out['local'],s)
    same('native_cumulative',out['cumulative'],want[0])
    scaled=m.scale_tension(rr*17,q*9,ref*2)
    same('unit_change',scaled['cumulative'],want[0])
    same('split',m.scale_tension(rr[:7],q[:7],ref[:7])['cumulative']+m.scale_tension(rr[6:],q[6:],ref[6:])['cumulative'],want[0])
    same('swap_actual_reference',m.scale_tension(rr,ref,q)['cumulative'],-want[0])
    i=3
    h2=np.insert(h,i,h[i]/3);h2[i+1]=h[i]*2/3
    s2=np.insert(s,i,s[i]);ell2=np.r_[0,np.cumsum(h2)]
    rr2=np.exp(ell2); ref2=np.exp(4*ell2)
    q2=np.exp(4*ell2+np.r_[0,np.cumsum(s2*h2)])
    same('subdivide_native',m.scale_tension(rr2,q2,ref2)['cumulative'],want[0])
    same('signed_decomposition',sums(s2,h2),want)
    same('positive_plus_negative',want[1]+want[2],want[0])
    # unweighted mean over sampled intervals erroneously substitutes grid density
    approx=s.mean()*h.sum();approx2=s2.mean()*h2.sum()
    fails+=abs(approx2-approx)>1e-8
    nchanged+=abs(m.tension_formula(5,len(rr2))-m.tension_formula(5,len(rr)))>1e-8
    arbitrary_magnitude.append(abs(approx-want[0]))
ex={}
for name,s in [('constant',[0.,0.]),('opposed',[-1.,1.]),('reverse',[1.,-1.])]:
    ell=np.array([0.,1.,2.]); h=np.diff(ell);s=np.asarray(s)
    q=np.exp(4*ell+np.r_[0,np.cumsum(s*h)])
    ex[name]={'native':m.scale_tension(np.exp(ell),q,np.exp(4*ell)), 'signed':sums(s,h)}
same('identical_endpoint',ex['constant']['native']['cumulative'],ex['opposed']['native']['cumulative'])
out={'monolith_sha256':SHA,'checks':checks,'groups':512,'max_absolute_errors':maxerr,'unweighted_grid_changes':int(fails),'sample_count_formula_changes':int(nchanged),'unweighted_median_absolute_error':float(np.median(arbitrary_magnitude)),'examples':ex,'signed_order':['net','positive','negative_signed','absolute'],'scope':'analytic constructions, no scientific validation of physical reference 4'}
print(json.dumps(out,indent=2,sort_keys=True,allow_nan=False))
