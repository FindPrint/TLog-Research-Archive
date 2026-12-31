import json,math,collections,sys
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
d=json.load(open('viscosity.json')); groups=collections.defaultdict(dict)
for ds in d['PureOrMixtureData']:
    cid=ds['Component'][0]['RegNum']['nOrgNum']
    method=ds['Property'][0]['Property-MethodID']['PropertyGroup']['TransportProp']['eMethodName']
    method='wire' if method=='Vibrating wire viscometry' else 'sphere'
    for r in ds['NumValues']:
        T,P=[v['nVarValue'] for v in r['VariableValue']]
        Y=r['PropertyValue'][0]['nPropValue']
        groups[cid,T].setdefault(method,[]).append((P,Y))
out=[];errors=[]
for key,q in sorted(groups.items()):
    if len(q.get('wire',[]))<5 or not q.get('sphere'):continue
    X,Y=map(np.array,zip(*sorted(q['wire'])))
    H,Z=map(np.array,zip(*sorted(q['sphere'])))
    H,Z=H[(H>=X[0])&(H<=X[-1])],Z[(H>=X[0])&(H<=X[-1])]
    t=np.log(X/X[0])/math.log(X[-1]/X[0]);s=np.log(H/X[0])/math.log(X[-1]/X[0]); y=np.log(Y/Y[0])
    def pred(b,x):return -np.log((1-x)*np.exp(b[0])+x*np.exp(b[1]))
    r=least_squares(lambda b:pred(b,t)-y,[-y[0],-y[-1]],bounds=(-40,40),xtol=1e-12,ftol=1e-12,gtol=1e-12)
    assert r.success
    E=np.abs(pred(r.x,s)-np.log(Z/Y[0])); errors.extend(E.tolist());out.append({'compound':key[0],'T_K':key[1],'n':len(E),'mae':float(np.mean(E))})
assert len(errors)==87
Path(sys.argv[1] if len(sys.argv)>1 else 'LOGFIT_SENSITIVITY.json').write_text(json.dumps({'post_primary':True,'groups':out,'n':len(errors),'point_weighted_mae':float(np.mean(errors))},indent=2,sort_keys=True)+'\n')
