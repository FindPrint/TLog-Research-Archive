"""Controlled response and exact sensor/physics alias for critical slowing down."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,collections,math,sys,warnings
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H/'../root'));import duel as d
sys.path.insert(0,str(H/'../slowing'));import slow_duel as sd
s=d.s;N=(128,256,512);ARMS=('PHYS','PHYS_EQUALVAR','NOISE','DRIFT','SHAM','FILTER')
def ar(phi,sigma,z):
 x=np.zeros_like(z)
 for i in range(1,len(z)):x[i]=phi*x[i-1]+sigma*z[i]
 return x[-512:]
def measurements(v):
 # Same complete 29-field engine as S114.
 with warnings.catch_warnings():
  warnings.simplefilter('ignore');r=s.core.s57_qualified_battery(v,backend='f3',order='ordered_time',dt=1,clock_provenance='known synthetic unit clock')
 out={}
 for k,f in r['fields'].items():
  out[k]={'v':s.value({'value':f['value'],'status':f['status'],'support':f.get('support_qualification')}),'status':f['status'],'class':s.REG[k]['h8_class']}
 for k,val in {'range':float(np.ptp(v)),'variance':float(np.var(v)),'rms':float(np.sqrt(np.mean(v*v)))}.items():out['C1:'+k]={'v':val,'status':'AVAILABLE','class':'C1'}
 for k,val in sd.metrics(v,1.).items():
  if k.startswith('raw:'):out['C4:'+k]={'v':val,'status':'AVAILABLE' if val is not None else 'REFUSED','class':'C4'}
 assert set(s.FIELDS)<=set(out)
 return out
def work(t):
 split,i=t;g=np.random.default_rng(1140400+split*100000+i)
 z0=g.normal(size=1024);z1=g.normal(size=1024);a=ar(.45,1,z0)
 b=ar(.90,1,z1);arms={'PHYS':b,'PHYS_EQUALVAR':ar(.90,math.sqrt((1-.90**2)/(1-.45**2)),z1),'NOISE':ar(.45,math.sqrt((1-.45**2)/(1-.90**2)),z1),'DRIFT':ar(.45,1,z1)+np.linspace(-4,4,512),'SHAM':ar(.45,1,z1),'FILTER':ar(.90,1,z1)}
 assert np.array_equal(arms['PHYS'],arms['FILTER'])
 out={'split':split,'i':i,'raw_alias_exact':True,'scales':{},'batteries':0}
 for n in N:
  base=measurements(a[-n:]);out['batteries']+=1
  final={};delta={}
  for arm,v in arms.items():
   if arm=='FILTER':final[arm]=final['PHYS']
   else:final[arm]=measurements(v[-n:]);out['batteries']+=1
   f={}
   for k,b in base.items():
    v0=b['v'];v1=final[arm][k]['v']
    if s.num(v0) and s.num(v1):f[k]=float(v1-v0)
    elif isinstance(v0,str) and isinstance(v1,str):f[k]=int(v0!=v1)
    else:f[k]=None
   delta[arm]=f
  assert final['PHYS']==final['FILTER'] and delta['PHYS']==delta['FILTER']
  out['scales'][str(n)]={'class':{k:v['class'] for k,v in base.items()},'deltas':delta,'status':{k:{f:v['status'] for f,v in a.items()} for k,a in final.items()}}
 return out
def main():
 p=argparse.ArgumentParser();p.add_argument('--jobs',type=int,default=5);p.add_argument('--suffix',default='');o=p.parse_args()
 tasks=[(split,i) for split,count in [(0,24),(1,32)] for i in range(count)]
 with ProcessPoolExecutor(max_workers=o.jobs) as ex:
  rows=[]
  for j,r in enumerate(ex.map(work,tasks)):
   rows.append(r)
   if j%8==0:print(j+1,len(tasks),flush=True)
 s.dump(H/('measurements'+o.suffix+'.json.gz'),rows)
 dev=[r for r in rows if r['split']==0];held=[r for r in rows if r['split']==1]
 result={'worlds_dev':len(dev),'worlds_held':len(held),'scales':list(N),'batteries':sum(r['batteries'] for r in rows),'raw_alias_pairs':len(rows)*3,'physical_recovery_independent':{'PHYS_pre_phi':.45,'PHYS_post_phi':.90,'PHYS_pre_lambda':-math.log(.45),'PHYS_post_lambda':-math.log(.90),'PHYS_pre_tau':-1/math.log(.45),'PHYS_post_tau':-1/math.log(.90),'FILTER_latent_R1_pre':0,'FILTER_latent_R1_post':0,'equal_observation_classification_error_minimum':.5},'fields':[],'checks':0}
 def ck(v):assert bool(v);result['checks']+=1
 for n in N:
  n=str(n);keys=dev[0]['scales'][n]['class']
  for k,cl in keys.items():
   phys=[r['scales'][n]['deltas']['PHYS'][k] for r in dev];sham=[r['scales'][n]['deltas']['SHAM'][k] for r in dev];ph=[v for v in phys if s.num(v)];sh=[v for v in sham if s.num(v)]
   direction=None;th=None
   if min(len(ph),len(sh))>=18:
    med=float(np.median(ph));floor=32*math.ulp(max(abs(med),max(map(abs,ph)),1e-300))
    if abs(med)>floor:
     direction=int(np.sign(med));th=max(0.,float(np.quantile(direction*np.array(sh),.95)))
   counts={};available={}
   for arm in ARMS:
    vv=[r['scales'][n]['deltas'][arm][k] for r in held]
    available[arm]=sum(s.num(v) for v in vv);counts[arm]=sum(s.num(v) and direction is not None and direction*v>th for v in vv)
   ck(counts['PHYS']==counts['FILTER']);ck(available['PHYS']==available['FILTER'])
   good=direction is not None and counts['PHYS']>=24 and counts['PHYS_EQUALVAR']>=24 and max(counts[x] for x in ('NOISE','DRIFT','SHAM'))<=3
   result['fields'].append({'scale':int(n),'field':k,'class':cl,'direction':direction,'threshold':th,'dev_P_available':len(ph),'dev_SHAM_available':len(sh),'held_available':available,'hits':counts,'passes_excluding_exact_alias':bool(good)})
 for r in rows:
  ck(r['raw_alias_exact'])
  for n in N:ck(r['scales'][str(n)]['deltas']['PHYS']==r['scales'][str(n)]['deltas']['FILTER'])
 cnt=collections.Counter(x['class'] for x in result['fields'] if x['passes_excluding_exact_alias'])
 result['pass_counts_excluding_alias']=dict(cnt);result['pass_with_alias']=0;result['new_physical_discovery']=False
 s.dump(H/('results'+o.suffix+'.json'),result);print({k:v for k,v in result.items() if k!='fields'},flush=True)
if __name__=='__main__':main()
