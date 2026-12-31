import json,math,hashlib,collections
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
def read(p):return json.loads((P/p).read_text())
def key(r):return f'D{r["D"]}_L{r["L"]}_P{r["pair"]}'
def valid(a):
    return all(a.get(z) is not None and math.isfinite(a[z]) for z in ('U','xi_over_L','log_g4')) and a['U']>0 and a['xi_over_L']>0
def exact(a,b,D):
    # log_g4(a)-log_g4(b), contributions.
    u=math.log(a['U']/b['U']);x=-D*math.log(a['xi_over_L']/b['xi_over_L']);g=a['log_g4']-b['log_g4']
    assert abs(g-u-x)<1e-10
    return {'delta_ln_g4':g,'contribution_Binder':u,'contribution_xi':x,'residual':g-u-x,
            'opposing':u*x<0,'xi_absolute_larger':abs(x)>abs(u)}
held=read('HELD.json');cal=read('CAL.json');c0={ (r['D'],r['pair']):r for r in cal}
direct=[];scales=[]
for r in held:
    a=r['windows'][-1]['coupling'];b=r['target']
    if valid(a) and valid(b) and all(v=='AVAILABLE' for v in b['target_status'].values()):
        direct.append({'key':key(r),'D':r['D'],**exact(a,b,r['D'])})
    q=c0[(r['D'],r['pair'])]['target']
    if valid(q) and valid(b) and all(v=='AVAILABLE' for v in q['target_status'].values()) and all(v=='AVAILABLE' for v in b['target_status'].values()):
        scales.append({'key':key(r),'D':r['D'],'L0':c0[(r['D'],r['pair'])]['L'],'L1':r['L'],**exact(b,q,r['D'])})
p=read('PRED.json');d=read('RESULTS.json')
rows=[]
for mod in ['BASE','BASE_29']:
    for kind in ['RIDGE','ET']:
        vals={}
        for tar in ['U','xi_over_L','log_g4']:
            ids=d[tar]['sets']['HELD']['ids'];q=p[tar]['HELD'][mod+'|'+kind]
            vals[tar]=dict(zip(ids,q))
        ids=set.intersection(*(set(v) for v in vals.values()))
        for k in sorted(ids):
            D=int(k.split('_')[0][1:]);u,x,g=(vals[t][k] for t in ['U','xi_over_L','log_g4'])
            rows.append({'id':k,'D':D,'mode':mod,'model':kind,'pred_U':u,'pred_xi_over_L':x,'pred_log_g4':g,'coherence':g-(math.log(3*u)-D*math.log(x)) if u>0 and x>0 else None})
out={'direct_macro_vs_independent_target':direct,'scale_CAL_to_HELD_target':scales,'prediction_relation_residuals':rows,'not_a_statistical_test':True}
(P/'IDENTITY_RESULTS.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print('identity direct=',len(direct),'size=',len(scales),'predictions=',len(rows))
