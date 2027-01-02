"""Independent Brier/confusion/alias and matched Gaussian likelihood recalculation."""
import json,hashlib,math
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.integrate import quad
from scipy.linalg import toeplitz
from scipy.special import logsumexp
P=Path(__file__).resolve().parent.parent.parent/'B';pub=P/'public';priv=P/'private'
r=json.loads((priv/'measurements.json').read_text());m=json.loads((priv/'models.json').read_text());z=np.load(priv/'raw.npz',allow_pickle=False);N=0
def ck(x):
 global N
 assert x
 N+=1
def near(a,b,rtol=1e-9,atol=1e-11):ck(np.allclose(a,b,rtol=rtol,atol=atol))
ck(len(r)==242 and len(set(z['group']))==226)
for i,x in enumerate(r):
 ck(x['record']==i and x['group']==z['group'][i]);ck(x['label']==(0 if x['D']<2*x['a'] else 2 if x['D']>2*x['a'] else 1))
 for n,v in x['views'].items():ck(len(v['fields'])==29)
alias=np.where(z['split']=='ALIAS')[0]
for i,j in zip(alias[::2],alias[1::2]):ck(np.array_equal(z['observed'][i],z['observed'][j]))
def score(res,sp):
 ids=[i for i,x in enumerate(r) if x['split']==sp];p=np.array(res['probabilities']);ck(len(ids)==len(p));near(p.sum(1),1)
 q=np.array([r[i]['qualified'] for i in ids]);y=np.array([r[i]['label'] for i in ids])[q];p=p[q];loss=np.sum((p-np.eye(3)[y])**2,axis=1)/3
 near(np.mean(loss),res['Brier']);cm=Counter(zip(y,np.argmax(p,axis=1)));ck([[cm[a,b] for b in range(3)] for a in range(3)]==res['confusion'])
 if sp=='ALIAS':
  near(p[::2],p[1::2],rtol=0,atol=0)
for model,by in m['models'].items():
 for typ,sub in by.items():
  for sp,v in sub.items():score(v,sp)
for sp,v in m['physics'].items():score(v,sp)
# Alternate covariance: independent quadrature of density over lambda on (0,1).
# True candidate grid defined on DEV only. No held ratio used for candidate likelihood.
ratios={j:sorted(set(x['ratio'] for x in r if x['split']=='DEV' and x['label']==j)) for j in range(3)}
held=np.where(z['split']=='HELD')[0]
idx=[i for i in held if z['label'][i]==1]+[held[0],held[-1]]
cov={}
for j in ratios:
 for a in ratios[j]:
  k=(a,1.0)
  vals=[quad(lambda x: a*x**(a-1)*math.exp(-t*x),0,1,epsabs=1e-11,epsrel=1e-11,limit=200)[0] for t in range(128)]
  vals[0]=1.;C=toeplitz(vals);sg,det=np.linalg.slogdet(C);ck(sg==1);cov[k]=(C,det)
for i in idx:
 x=z['observed'][i];ls=[]
 for j in ratios:
  ll=[]
  for a in ratios[j]:
   C,d=cov[a,1.0];ll.append(-.5*(x@np.linalg.solve(C,x)+d))
  ls.append(logsumexp(ll)-math.log(len(ll)))
 prob=np.exp(ls-logsumexp(ls));observed=m['physics']['HELD']['probabilities'][np.where(held==i)[0][0]];near(prob,observed,rtol=2e-8,atol=2e-9)
print(json.dumps({'assertions':N,'physics_refits_selected':len(idx),'covariance_quadrature_points':len(cov)*128,'scope':'Independent scoring and Gaussian likelihood with integrated covariance, no physical data.'},indent=2))
