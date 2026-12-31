"""Check CX and R1 outputs independently."""
import json,math,sys
from pathlib import Path
a=json.loads(Path(sys.argv[1]).read_text());b=json.loads(Path(sys.argv[2]).read_text());n=0
def check(x):
    global n
    assert x
    n+=1
def near(x,y):check(math.isclose(x,y,abs_tol=1e-12,rel_tol=1e-10))
check(not a['primary_gate'] and not b['primary_gate'])
check(a['qualified_new_duel']==all(a['state_pair'][str(i)]['qualified'] for i in (7,12)))
for target,models in a['metrics'].items():
    for m in models.values():
        near(math.log(m['predicted_L12']/m['observed_L12']),m['signed_log_error'])
        near(abs(m['signed_log_error']),m['MAE_log'])
for j,(target,out) in enumerate(b['targets'].items()):
    y6=a['cells']['6']['computed'][j];y9=a['cells']['9']['computed'][j]
    for L,q in out['fits'].items():
        t=int(L);yt=a['cells'][L]['computed'][j]
        for name,p in q['predictions'].items():
            if name=='power':y=y6*(t/6)**(math.log(y9/y6)/math.log(9/6))
            else:y=y6*(math.log(t)/math.log(6))**(math.log(y9/y6)/math.log(math.log(9)/math.log(6)))
            near(y,p['pred']);near(yt,p['observed']);near(math.log(y/yt),p['error_log']);near(abs(math.log(y/yt)),p['MAE_log'])
        check(q['status']=='NON_ESTIMABLE_MATCH_DESCRIPTIVE')
    for trip in out['triplets'].values():
        for m in ('power','logpower'):
            if m in trip:
                check(trip[m]['feasible']==(trip[m]['lower']<=trip[m]['upper']))
print(json.dumps({'all_pass':True,'checks':n}))
