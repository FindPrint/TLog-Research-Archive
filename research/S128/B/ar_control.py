"""Stationary AR(1) analytic opposition on new simulations; no classifier input."""
import argparse,hashlib,importlib.util,sys,warnings
from pathlib import Path
import numpy as np
from measure import CORE_SHA,clean,dump
def main():
 p=argparse.ArgumentParser();p.add_argument('core',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
 assert hashlib.sha256(a.core.read_bytes()).hexdigest()==CORE_SHA
 spec=importlib.util.spec_from_file_location('s128_ar_core',str(a.core));m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
 rng=np.random.default_rng(1280207+71);rows=[];checks=0
 for q in (.01,.09,.25):
  for phi in (.2,.45,.8,.96):
   n=2**15;x=np.empty(n);x[0]=rng.normal(0,np.sqrt(q/(1-phi**2)));e=rng.normal(0,np.sqrt(q),n)
   for t in range(1,n):x[t]=phi*x[t-1]+e[t]
   va=q/(1-phi**2);vd=2*q/(1+phi);ratio=2*(1-phi)
   assert np.isclose(vd/va,ratio,rtol=1e-14);checks+=1
   empirical=[float(np.var(x)),float(np.var(np.diff(x)))];empirical.append(empirical[1]/empirical[0])
   with warnings.catch_warnings():
    warnings.simplefilter('ignore');b=m.s57_qualified_battery(x[-128:],backend='f3',order='ordered_time',dt=1.,clock_provenance='synthetic declared dt=1; not physical sensor clock')
   assert len(b['fields'])==29 and b['physical_qualification']=='NOT_ESTABLISHED';checks+=1
   rows.append({'q':q,'phi':phi,'n':n,'theory_variance':va,'theory_increment_variance':vd,'theory_ratio':ratio,'empirical_variance':empirical[0],'empirical_increment_variance':empirical[1],'empirical_ratio':empirical[2],'rel_err_variance':abs(empirical[0]/va-1),'rel_err_increment_variance':abs(empirical[1]/vd-1),'rel_err_ratio':abs(empirical[2]/ratio-1),'F3_last128':{k:{'value':clean(v['value']),'status':v['status'],'unit':v['unit']} for k,v in b['fields'].items()}})
 for q in (.01,.09,.25):
  rr=[r for r in rows if r['q']==q]
  assert all(a['theory_variance']<b['theory_variance'] and a['theory_increment_variance']>b['theory_increment_variance'] and a['theory_ratio']>b['theory_ratio'] for a,b in zip(rr,rr[1:]));checks+=3
 dump(a.output,{'checks':checks,'groups':12,'F3_calls':12,'raw_generator_seed':1280278,'max_relative_errors':{k:max(r[k] for r in rows) for k in ('rel_err_variance','rel_err_increment_variance','rel_err_ratio')},'rows':rows,'scope':'stationary AR(1) known q,phi; theoretical variance opposed under one mechanism; sample estimates not independent causes'})
if __name__=='__main__':main()
