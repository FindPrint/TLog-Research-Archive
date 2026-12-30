"""Independent result accounting, descriptive fixed-coverage comparison; no refit."""
import json,math,collections,hashlib
from pathlib import Path
import numpy as np
from scipy.stats import beta
H=Path(__file__).resolve().parent
def load(s):return json.loads((H/s).read_text())
s=load('sim_held.json');r=load('real_held.json');p=load('predictions.json');z=load('results.json')
def count_fields(rows):
    out=collections.Counter();missing=collections.Counter()
    for a in rows:
        for f in a['fields'].values():
            for k,b in f.items():
                out[b['status']]+=1
                if b['status'] not in ('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY'):missing[k]+=1
    return dict(status=out,missing=missing)
assertions=0; result={}
for kind,rows in [('synthetic',s),('real',r['rows'])]:
    y=np.array([a['truth'] for a in rows]);out={}
    for key,probs in p[kind].items():
        pr=np.array(probs,float);loss=((pr-np.eye(pr.shape[1])[y])**2).sum(axis=1)/2
        err=np.argmax(pr,axis=1)!=y;conf=np.max(pr,axis=1)
        assert np.allclose(pr.sum(axis=1),1,rtol=0,atol=1e-12)
        assert abs(loss.mean()-z[kind][key]['Brier'])<1e-14
        assert err.sum()==z[kind][key]['error'];assertions+=3
        d={}
        # Fractional inclusion within confidence ties; never use truth to choose individuals.
        for f in (.6,.8,1.):
            target=f*len(rows);cut=np.sort(conf)[::-1][math.ceil(target)-1]
            w=(conf>cut).astype(float);eq=conf==cut;w[eq]=(target-w.sum())/eq.sum()
            assert abs(w.sum()-target)<1e-10 and (w>=-1e-10).all() and (w<=1+1e-10).all();assertions+=1
            d[str(f)]=float(np.dot(w,err)/target)
        if kind=='synthetic':
            th=load('sim_calibration.json')['thresholds'][key]['c7_cut'];a=pr[:,1]>th
            groups=sorted(set(q['world'] for q in rows));fails=sum(any(a[i] for i,q in enumerate(rows) if q['world']==g and q['truth']==0) for g in groups)
            assert fails==z[kind][key]['c7_false_worlds']
            assert int(np.sum(a & (y==1)))==z[kind][key]['c7_true_positives'];assertions+=2
            dif=[]
            for g in groups:
                i,j=[next(i for i,q in enumerate(rows) if q['world']==g and q['case']==c) for c in ('PHYS','SENSOR')]
                if key.startswith(('RED','COMMON_BIAS')):
                    assert np.array_equal(pr[i],pr[j]);assertions+=1
                dif.append(float(np.max(abs(pr[i]-pr[j]))))
            assert max(dif)==z[kind][key]['alias_probability_max'];assertions+=1
            d['per_family_brier']={f:float(np.mean([loss[i] for i,a in enumerate(rows) if a['family']==f])) for f in sorted(set(a['family'] for a in rows))}
        out[key]=d
    result[kind]=dict(fixed_coverage_risk=out,fields=count_fields(rows))
# exact signal/field alias, genuinely distinct latent acquisition.
for g in range(48):
    ph,se=[next(a for a in s if a['world']==g and a['case']==c) for c in ('PHYS','SENSOR')]
    for k in ('Y','R'):
        assert ph['signal'][k]==se['signal'][k] and ph['fields'][k]==se['fields'][k];assertions+=2
    assert ph['signal']['C']!=se['signal']['C'];assertions+=1
result['assertions']=assertions
result['real_support']=dict(accepted=len(r['rows']),refused=len(r['refused']),per_board=collections.Counter(a['world'] for a in r['rows']),per_gas=collections.Counter(a['gas'] for a in r['rows']),refusal_types=collections.Counter(x[1] for x in r['refused']))
(H/'audit_results.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
print(assertions)
