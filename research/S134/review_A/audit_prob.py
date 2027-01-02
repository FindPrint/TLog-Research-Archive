"""Independent array calculation of S134-A simultaneous coverage and directional tests."""
import json,sys,math
from pathlib import Path
from collections import defaultdict,Counter
import numpy as np
from scipy.stats import norm,chi2
from fractions import Fraction
p=Path(sys.argv[1]);x=json.loads(p.read_text());out=Path(sys.argv[2])
A=np.vstack((np.tile([1.,0,0],(10,1)),[1,-2,1],[1,-2,0]))
c=np.r_[-np.arange(1,11),0.,0.]
sd=np.diag([.10,.08,.12]);corr=np.array([[1,.6,-.2],[.6,1,.3],[-.2,.3,1]])
V=sd@corr@sd;se=np.sqrt(np.diag(A@V@A.T))
assert np.linalg.matrix_rank(A)==3 and np.linalg.matrix_rank(A[:10])==1
cal=np.array([r['err'] for r in x['probability']['CAL']])
score=np.max(np.abs(cal@A.T)/se,axis=1);cut=np.sort(score)[189]
np.testing.assert_allclose(score,[r['score'] for r in x['probability']['CAL']],rtol=1e-14,atol=1e-14)
assert abs(cut-x['probability']['maxT_critical'])<1e-14
checks=Counter(rank=2,cal_scores=len(cal),cal_cut=1)
qs={'pointwise':norm.ppf(.975),'Bonferroni':norm.ppf(1-.05/24),'ellipsoid':math.sqrt(chi2.ppf(.95,3)),'maxT':cut}
for k,v in qs.items():assert abs(v-x['scores']['thresholds'][k])<1e-12;checks['quantiles']+=1
summary=defaultdict(lambda:defaultdict(Counter))
for g,r in zip(x['probability']['groups'],x['scores']['rows']):
 assert (g['i'],g['sp'])==(r['i'],r['sp']);checks['index']+=1
 observed=A@np.array(g['observed'])+c;true=A@np.array(g['theta'])+c
 obs=np.array(r['observed_delta']);truth=np.array(r['true_delta'])
 assert np.allclose(observed,obs,atol=1e-13,rtol=0) and np.allclose(true,truth,atol=1e-13,rtol=0)
 checks['delta']+=24
 # Use exact stored true sign convention for equality at floating boundary,
 # independently flag all differences to numerical reconstruction.
 tr=np.sign(np.where(abs(truth)<1e-12,0.,truth))
 for k,q in qs.items():
  low=observed-q*se;high=observed+q*se
  pred=np.where(low>0,1,np.where(high<0,-1,0))
  cov=bool(np.all((truth>=low-1e-13)&(truth<=high+1e-13)))
  assert pred.tolist()==r['methods'][k]['declared'] and cov==r['methods'][k]['covered'];checks['interval']+=13
  d=(pred!=0);correct=(pred==tr)&d;wrong=bool(np.any(d&~correct))
  st=summary[g['sp']][k];st.update(n=1,simultaneous_covered=int(cov),families_wrong=int(wrong),correct_signs=int(correct.sum()),declared_signs=int(d.sum()))
  assert wrong==r['methods'][k]['wrong'];checks['wrong']+=1
 # Two directional composite hypotheses per contrast: + first, then −.
 pv=np.stack((norm.sf(observed/se),norm.cdf(observed/se)),axis=1).ravel()
 order=np.argsort(pv,kind='stable');ranked=pv[order]
 reject=np.zeros(24,bool)
 stop=next((i for i,v in enumerate(ranked) if v>.05/(24-i)),24)
 reject[order[:stop]]=True;rej=reject.reshape(12,2)
 pred=rej[:,0].astype(int)-rej[:,1].astype(int)
 assert pred.tolist()==r['methods']['Holm_directional']['declared'];checks['holm']+=12
 d=pred!=0;correct=(pred==tr)&d;wrong=bool(np.any(d&~correct))
 summary[g['sp']]['Holm_directional'].update(n=1, families_wrong=int(wrong),correct_signs=int(correct.sum()),declared_signs=int(d.sum()))
for sp,ss in summary.items():
 for k,v in ss.items():
  exp=x['scores']['summary'][sp][k]
  for name,value in v.items():assert value==exp[name],(sp,k,name,value,exp[name]);checks['summary']+=1
# Fraction rectangle corners, exact affine profile and monotone signs.
for row in x['grid']['rows']:
 dl,du=map(Fraction,row['D']);tl,tu=map(Fraction,row['t'])
 for j,r in enumerate(range(1,11)):
  values=[(d-r)*t for d in (dl,du) for t in (tl,tu)]
  assert [min(values),max(values)]==list(map(Fraction,row['marginals'][j]));checks['exact_margins']+=1
 vals=list(map(Fraction,row['mixed']))
 assert len({vals[i]-vals[i+1] for i in range(9)})!=1
 checks['impossible_mixed']+=1
result=dict(assertions=sum(checks.values()),checks=dict(checks),scope='independent summary and conditional simultaneous test arithmetic only')
out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(result)
