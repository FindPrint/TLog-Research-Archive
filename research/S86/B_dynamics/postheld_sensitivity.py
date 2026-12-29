"""POST-HELD exploratory D1 linslow label inconsistency; no gate recomputation.
Prespecified results are untouched. Only remove affected D1 linslow groups from
both training/reserve then fit same fixed classifiers and report Brier.
"""
from run import *
d=read(P/'DEV.json.gz');h=read(P/'HELD.json.gz');mp=read(P/'mapping.json');e=read(P/'result.json')
out={'status':'POST_HELD_EXPLORATORY_NOT_GATE','note':'D=1 np.linspace(.81,1,1)=.81; actual spectral radius contradicts slow label','removed':{},'Brier':{}}
rr=[]
for name,obj in [('DEV',d),('HELD',h)]:
 rs=rows(obj,128,'projection','slow')
 exc=[r for r in rs if r['d']==1 and r['mode']=='linslow'];assert len(exc)==3
 out['removed'][name]=[{'group':r['group'],'declared_label':r['target']['slow'],'radius':r['truth']['jac_fixed']} for r in exc]
 rr.append([r for r in rs if r not in exc])
for method in ('simple','all29','H4','H8_projection','typed','dimension_only'):
 out['Brier'][method]={'frozen':float(np.mean(e['primary']['slow'][method])),'removed':float(np.mean(brier(*rr,mp,'slow',method)[0]))}
dump(P/'postheld_sensitivity.json',out)
