"""Post-HELD numerical diagnosis only, no change to models, gates or predictions."""
import math,json,itertools
from pathlib import Path
import numpy as np
import run as r
P=Path(__file__).resolve().parent
FLUX=['E','M','S_kmin']
def labels(mode):
    f=['META:D','META:L','META:lnL','META:beta_ratio']
    for w in r.WINDOWS:
        for fl in FLUX:
            f += [f'{w}:{fl}:raw:{k}' for k in ['mean','sd','q10','q50','q90','span','diff2','acf1']]
        f += [f'{w}:CROSS:{k}' for k in ['EM','ES','MS']]
        f += [f'{w}:phys:{k}' for k in ['M2','M4','chi','U','xi','xi_over_L','log_g4','available']]
    for i,w in enumerate(r.WINDOWS):
        for fl in FLUX:
            for k in r.F:
                f += [f'{w}:{fl}:{k}:{a}' for a in (['cat_fbm','cat_fgn','cat_nonqualified','cat_missing'] if k=='SpectralRegime' else ['value','available'])]
                if i>0 and k!='SpectralRegime':
                    f += [f'{w}:{fl}:{k}:{a}' for a in ['delta','sign','delta_available']]
    if mode=='BASE_PAIR_SIGN':
        fields=[k for k in r.F if k!='SpectralRegime']
        for fl in FLUX:
            for a,b in itertools.combinations(fields,2):f += [f'{fl}:macro_micro_pair:{a}|{b}:{k}' for k in ['prod_sign','available']]
        for a,b in itertools.combinations(FLUX,2):
            for k in fields:f += [f'{a}|{b}:macro_micro_same_field:{k}:{p}' for p in ['prod_sign','available']]
    return f
dev=r.load(P/'DEV.json');held=r.load(P/'HELD.json');pre=r.load(P/'PRED.json')
out=[]
for tar in r.TARGETS:
    train=[v for v in dev if r.target(v,tar) is not None];test=[v for v in held if r.target(v,tar) is not None]
    for mode in ['BASE_SIGN','BASE_PAIR_SIGN']:
        a=np.array([r.vector(v,mode) for v in train]); b=np.array([r.vector(v,mode) for v in test]);names=labels(mode)
        assert a.shape[1]==len(names)==b.shape[1]
        fit=r.model('RIDGE').fit(a,[r.target(v,tar) for v in train])
        yp=fit.predict(b);q=np.array(pre[tar]['HELD'][mode+'|RIDGE'])
        # exact model equality, no posthoc correction
        assert np.array_equal(q,yp)
        sx=fit.named_steps['simpleimputer'];sc=fit.named_steps['standardscaler'];co=fit.named_steps['ridge'].coef_
        z=sc.transform(sx.transform(b));az=sx.transform(a);bz=sx.transform(b);con=z*co
        maxz=np.max(np.abs(z),axis=0);maxco=np.max(np.abs(con),axis=0)
        rows=[]
        for j in np.argsort(-maxco)[:12]:
            rows.append({'feature':names[j],'column':int(j),'train_min':float(np.min(az[:,j])),'train_max':float(np.max(az[:,j])),'train_sd':float(sc.scale_[j]),'held_min':float(np.min(bz[:,j])),'held_max':float(np.max(bz[:,j])),'max_abs_z':float(maxz[j]),'coef':float(co[j]),'max_abs_contribution':float(maxco[j])})
        out.append({'target':tar,'mode':mode,'max_abs_pred':float(np.max(abs(yp))),'max_abs_z':float(np.max(maxz)),'top_contributors':rows})
(P/'POSTHOC_NUMERICAL.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
for v in out:
 print(v['target'],v['mode'],'max z',v['max_abs_z'],'pred',v['max_abs_pred'],'top',v['top_contributors'][0])
