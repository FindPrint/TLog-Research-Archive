"""Independent high precision oracle for decoded scale-path arithmetic."""
from decimal import Decimal as D, localcontext
from pathlib import Path
import importlib.util, sys, math, random, json, hashlib
import numpy as np
p=Path(sys.argv[1]).resolve()
spec=importlib.util.spec_from_file_location('monolith_under_test',p)
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
rng=random.Random(104413)
report={'observation_contract':{'order':'ordered','axis_kind':'time','expected_step':1.,'axis_unit':'s'},'cutoff_exclusive':128,'windows':[]}
for label,a in [('micro',96),('meso',64),('macro',0)]:
    n=128-a
    report['windows'].append({'name':label,'source_window':[a,128],
       'support':{'status':'DECLARED_NUMERICAL_SUPPORT','regular':True,'increasing':True,'n_finite':n,'duration':n-1,'max_gap':1},
       'representations':{'raw':{'n_used_external':n,'source_slice':[a,128],'status':'AVAILABLE_DESCRIPTIVE'}}})
base={'schema':'tlog-h8-scale-v1','scale_relation':'independent_declared','scale_unit':'m','quantity_unit':'V','reference_unit':'V','scale_definition':'synthetic numerical','quantity':'q','provenance':'synthetic','reference_provenance':'synthetic'}
def close(a,n):
    for _ in range(n):a=math.nextafter(a,math.inf)
    return a
def check(a,b,counts):
    if b==0:assert a==0
    else:
        err=abs((D.from_float(float(a))-b)/b)
        counts['max_relative_error']=max(counts['max_relative_error'],float(err))
        assert err < D('2e-12'),(a,b,err)
    counts['assertions']+=1
def fl(rng,exp):return math.ldexp(1+rng.random(),exp)
counts={'assertions':0,'max_relative_error':0.,'cases':0,'refused':0,'signed_segments':0}
with localcontext() as ctx:
    # 160 digits resolve rational cancellations up to binary64-product scale.
    ctx.prec=160
    for i in range(1024):
        b0=fl(rng,rng.randrange(-950,940)); b1=close(b0,1+i%16);b2=close(b1,1+(i//16)%16)
        q0=fl(rng,rng.randrange(-1000,1000)); r0=fl(rng,rng.randrange(-1000,1000))
        if i%4==0:q=[q0,close(q0,1),close(q0,2)];r=[r0,r0,r0]
        elif i%4==1:q=[q0,q0,q0];r=[r0,close(r0,1),close(r0,3)]
        elif i%4==2:q=[q0,close(q0,2),q0];r=[r0,r0,r0]
        else:q=[q0,q0*2,q0];r=[r0,r0*2,r0]
        d=dict(base,points=[{'window':name,'b':bv,'observed':x,'reference':y,'available_at_exclusive':128}
            for name,bv,x,y in zip(('micro','meso','macro'),(b0,b1,b2),q,r)])
        o=m._h8_scale_contract(d,report)
        if not o['status'].startswith('AVAILABLE'):
            counts['refused']+=1
            assert o['reasons'];continue
        widths=[(D.from_float(y)/D.from_float(x)).ln() for x,y in zip((b0,b1),(b1,b2))]
        ratios=[D.from_float(x)/D.from_float(y) for x,y in zip(q,r)]
        changes=[(y/x).ln() for x,y in zip(ratios,ratios[1:])]
        for val,ex in zip(o['log_ratio_at_points'],ratios):check(val,ex.ln(),counts)
        for seg,wd,ch in zip(o['segments'],widths,changes):
            check(seg['delta_log_b'],wd,counts);check(seg['delta_log_ratio'],ch,counts); check(seg['local_log_slope'],ch/wd,counts)
            assert seg['sign']==('positive' if ch>0 else 'negative' if ch<0 else 'zero');counts['signed_segments']+=1
        check(o['net'],(ratios[-1]/ratios[0]).ln(),counts)
        check(o['positive_mass'],sum(max(ch,D(0)) for ch in changes),counts)
        check(o['negative_mass'],sum(min(ch,D(0)) for ch in changes),counts)
        check(o['absolute_variation'],sum(abs(ch) for ch in changes),counts)
        counts['cases']+=1
# Scalar precision, non-representable integer values and exact integer powers.
for k in range(54,1024,17):
    n=2**k
    assert m._v33_real(n,'test')==float(n); counts['assertions']+=1
    try:m._v33_real(n+1,'test')
    except ValueError:counts['assertions']+=1
    else:raise AssertionError('lossy scalar accepted')
out={'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),**counts}
print(json.dumps(out,sort_keys=True))
