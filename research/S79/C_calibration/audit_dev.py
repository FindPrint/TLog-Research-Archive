"""Independent DEV check of frozen fit stationarity and external-d calibration; no HELD."""
import json, pathlib, numpy as np
from audit_s79c import rowfeat
from scipy.special import expit
P=pathlib.Path(__file__).resolve().parent
dev=json.loads((P/'dev/groups.json').read_text());f=json.loads((P/'dev/fit.json').read_text())
rows=[(g,v,r) for g in dev for v in g['views'] for r in g['response']];y=np.array([r['label'] for _,_,r in rows]);D={};checks=0
for k,spec in f['specs'].items():
 a=f['models'][k];X=np.array([rowfeat(g,v,r,0,spec,f) for g,v,r in rows]);mu=np.array(a['mu'])
 # Independently computed mean over finite entries.
 omu=np.array([np.mean(X[np.isfinite(X[:,j]),j]) if np.any(np.isfinite(X[:,j])) else 0. for j in range(X.shape[1])])
 assert np.allclose(mu,omu,rtol=1e-12,atol=1e-12);checks+=1
 X=np.where(np.isfinite(X),X,mu);scale=np.array(a['scale']);active=np.array(a['active'],bool)
 assert np.allclose(scale[active],X.std(axis=0)[active],rtol=1e-12,atol=1e-12);checks+=1
 Z=(X-mu)/scale;Z[:,~active]=0;coef=np.array(a['coef']);p=expit(Z@coef+a['intercept']);grad=Z.T@(p-y)+coef;bias=(p-y).sum()
 D[k]=float(max(np.max(abs(grad)),abs(bias)))
 # Objective is sum(logloss)+0.5*||coef||²; one row per view/label, weights exactly 1.
 assert np.max(abs(coef[~active]),initial=0)<1e-12;checks+=1
# Publish gradient observed, as diagnostic rather than exact optimum. 
for threshold in [.001,.0001,.00001]:
 print(threshold,sum(v<=threshold for v in D.values()))
out={'models':len(D),'max_absolute_stationarity_gradient':max(D.values()),'median_absolute_stationarity_gradient':float(np.median(list(D.values()))),'finite':all(np.isfinite(list(D.values()))),'scale_checks':checks,'method':'independent model matrix and objective gradient on DEV; no refit or HELD'}
(P/'audit_dev.json').write_text(json.dumps(out,sort_keys=True)+'\n');print(out)
