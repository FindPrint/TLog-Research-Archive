# Verify DEV logistic/Ridge parameters against gradient stationarity and CV score inventories.
import json,numpy as np
from scipy.special import expit
from pathlib import Path
P=Path(__file__).resolve().parent
d=json.loads((P/'DEV.json').read_text()); f=json.loads((P/'FIT.json').read_text()); y=np.array([r['target'] for r in d])
def obs(r,w,c,e):
 s=r['windows'][w]['sensors'][str(c)];v=s['rich'].copy()
 if e:
  for name,a in sorted(s['f3']['fields'].items()):
   k=a['value']
   if name=='SpectralRegime':
    v += [k=='powerlaw_fbm',k=='nonqualified_spectrum',k is None];continue
   good=isinstance(k,(int,float)) and np.isfinite(k) and (name!='LevinaBickel' or a.get('qualification')=='AVAILABLE_DESCRIPTIVE')
   v += [k if good else np.nan,not good]
 return v
def prep(X,m):
 X=np.asarray(X,float);X=np.where(np.isfinite(X),X,m['med'])
 return (X-m['mu'])/m['sd']*m['active']
gmax=0.;rmax=0.;checks=0
for name,entry in f['models'].items():
 w,e=name.split('_'); e=int(e)
 for c in (2,3,4):
  a=entry['pairs'][str(c)]; X=prep([obs(r,w,1,e)+obs(r,w,c,e) for r in d],a);b=np.array(a['coef']);v=expit(X@b+a['bias'])-y
  g=np.r_[X.T@v+b/.1,np.sum(v)]/len(y);print(name,c,float(np.max(abs(g))),float(np.max(abs(X))),float(np.max(abs(b))));gmax=max(gmax,float(np.max(abs(g))));checks+=len(g)
  cv=np.array(entry['cv'][str(c)]['probabilities']);res=(cv-y)**2
  np.testing.assert_allclose(res,entry['cv'][str(c)]['loss'],atol=1e-15);checks+=len(v)
  alg=entry['policy'][str(c)];X=prep([obs(r,w,1,e) for r in d],alg); b=np.array(alg['coef']);t=(X@b+alg['bias'])-res
  g=np.r_[X.T@t+10*b,np.sum(t)]/len(y);rmax=max(rmax,float(np.max(abs(g))));checks+=len(g)
print('gradient',gmax,rmax)
print(json.dumps({'diagnostic_only':True,'passed':False,'gradient_logistic_max':gmax,'gradient_ridge_max':rmax,'checks':checks},sort_keys=True))
