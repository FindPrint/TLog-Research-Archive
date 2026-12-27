import json, math, pathlib
import numpy as np
from scipy.special import ndtr
P=pathlib.Path(__file__).resolve().parent
phases=[0,math.pi/8,math.pi/4,math.pi/2,3*math.pi/4]
noise=[.1,.5,1.,2.,4.]
def position(t,rate,phase): return np.cos(rate*t+phase)
def velocity(t,rate,phase): return -(rate/3)*np.sin(rate*t+phase)
def bayes(a,b,s):
    d2=float(np.sum((a-b)**2)); d2=0. if d2 < 1e-24 else d2
    return {'d2':d2,'bayes_error':float(ndtr(-math.sqrt(d2)/(2*s)))}
rows=[]
for phi in phases:
    a=np.arange(16)*math.pi/2; b=a+math.pi/4
    x1=position(a,1,phi); x3=position(a,3,-phi)
    assert np.allclose(x1,x3,rtol=0,atol=1e-12)
    y1=position(b,1,phi); y3=position(b,3,-phi)
    v1=velocity(a,1,phi); v3=velocity(a,3,-phi)
    # each extra channel produces 16 same-scale scalar numbers, independent noise
    variants={'redundant':(np.r_[x1,x1],np.r_[x3,x3]),'interleaved':(np.r_[x1,y1],np.r_[x3,y3]),'velocity_common_scale':(np.r_[x1,v1],np.r_[x3,v3])}
    assert all(len(u)==len(v)==32 for u,v in variants.values())
    assert b.max()<8*math.pi
    for s in noise:
        cells={k:bayes(u,v,s) for k,(u,v) in variants.items()}
        assert cells['redundant']['bayes_error']==.5
        assert cells['interleaved']['d2']>1e-12 and cells['velocity_common_scale']['d2']>1e-12
        for k in ['interleaved','velocity_common_scale']:
            assert cells[k]['bayes_error']<.5
        # nonalias control: 16 physical time positions versus 16 independent repeats
        c=np.arange(16)*math.pi/4; p=position(c,1,phi); q=position(c,3,-phi)
        single=bayes(p,q,s); doubled=bayes(np.r_[p,p],np.r_[q,q],s)
        assert math.isclose(doubled['d2'],2*single['d2'],abs_tol=1e-12)
        assert doubled['bayes_error']<single['bayes_error']
        rows.append({'phase':phi,'sigma':s,'aliases':cells,'nonalias_repetition_control':{'once':single,'twice':doubled}})
result={'scope':'analytical known phase and rate hypotheses; not a physical experiment or TLog validation','budget':32,'duration':8*math.pi,'analytic_identity':'cos(3kπ/2−φ) = cos(kπ/2+φ)','noise':'independent equal variance Gaussian','rows':rows,'n_rows':len(rows)}
(P/'ROOT_ANALYTIC_RESULTS.json').write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
print('rows',len(rows),'sigma=1,phi=0',rows[2])
