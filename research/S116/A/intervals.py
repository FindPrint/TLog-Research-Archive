import gzip,json,math,itertools
from pathlib import Path
import numpy as np
from scipy.stats import norm
H=Path(__file__).resolve().parent
def main():
 rows=json.loads(gzip.decompress((H/'measurements.json.gz').read_bytes()))
 out={'groups':32,'confidence_nominal_per_case':.99,'bounds_conditional_on_model':True,'counts':{},'checks':0}
 z=float(norm.ppf(.9975))
 for n in (128,256,512):
  t=1+np.arange(n)*.125;x=np.log(t);den=float(np.sum((x-x.mean())**2));hq=z*math.sqrt(2)*.04/math.sqrt(den);hs=z*.04/math.sqrt(den)
  for view in ('Dhat','differential_bias'):
   c=dict(cases=0,q_cover=0,D_cover=0,invalid_s=0,moment_decisions=0,wrong_moment_decisions=0,marginal_abstain=0,marginal_count=0,wrong_naive4_p1=0)
   for r,arm in itertools.product((x for x in rows if x['split']==1),('PHYS','FILTER','TRANSPORT','SHAM')):
    d=r['scales'][str(n)]['dimension'][arm];q=d[view]/d['a_est'];s=1/d['a_est'];qt=r['D']/r['alpha'];Q=(q-hq,q+hq);S=(s-hs,s+hs)
    c['cases']+=1;c['q_cover']+=int(Q[0]<=qt<=Q[1])
    if S[0]>0:
     lim=[v/w for v,w in itertools.product(Q,S)];c['D_cover']+=int(min(lim)<=r['D']<=max(lim))
    else:c['invalid_s']+=1
    for p in (0,1,2):
     truth=int(np.sign(qt-(p+1)));est=-1 if Q[1]<p+1 else 1 if Q[0]>p+1 else 0
     c['moment_decisions']+=int(est!=0);c['wrong_moment_decisions']+=int(est!=0 and est!=truth)
     c['marginal_count']+=int(truth==0);c['marginal_abstain']+=int(truth==0 and est==0)
     if p==1:c['wrong_naive4_p1']+=int(np.sign(r['D']-4)!=truth)
     out['checks']+=1
   out['counts'][str(n)+':'+view]=c
 raw=json.dumps(out,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n';(H/'intervals.json').write_text(raw);print(raw)
if __name__=='__main__':main()
