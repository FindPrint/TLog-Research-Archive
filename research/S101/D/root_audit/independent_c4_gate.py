"""Independent root auditor: reachability, both engines, no changes to other classes."""
from pathlib import Path
import argparse,hashlib,importlib.util,sys,math,json,copy
import os
os.environ.update(OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1")
import numpy as np
root=Path(__file__).resolve().parents[3]
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--parent',type=Path,default=root/'s95/D/TLog_V3_4_2_Universel_Candidate.py')
ap.add_argument('--candidate',type=Path,default=root/'s101/D/TLog_V3_4_3_Universel_Candidate.py')
ap.add_argument('--out',type=Path,default=Path(__file__).resolve().parent/'INDEPENDENT_C4.json')
args=ap.parse_args()
paths=[args.parent.resolve(),args.candidate.resolve()]
def load(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
old,new=[load(p,f"audit_c4_v{i}") for i,p in enumerate(paths)]
assert hashlib.sha256(paths[0].read_bytes()).hexdigest()=="950df6e54188440b213aac04422df65b5bbff35cf59f1bbec550a01aa42e0b06"
assert old.THEORY_ORIGINAL==new.THEORY_ORIGINAL and old.THEORY_V24==new.THEORY_V24
def request(x,q,engine,windows=None,cutoff=None,proxies=True):
 n=len(x)
 return {'schema':'tlog-h8-v1','values':list(map(float,x)),'axis':list(range(n)),'axis_kind':'time','axis_unit':'s','value_unit':'a.u.','order':'ordered','windows':windows or [{'name':'macro','start':0,'stop':n}],'backend':engine,'source':'independent auditor','expected_step':1,'clock_provenance':'declared synthetic','cutoff':n if cutoff is None else cutoff,'resolution':q,'proxies':proxies}
def allraw(m,r):return [x['representations']['raw'] for x in m.h8_analyze(r)['windows']]
def clean(obj):
 if isinstance(obj,dict):return {k:clean(v) for k,v in obj.items() if k not in {'candidate','version'}}
 if isinstance(obj,list):return list(map(clean,obj))
 return obj
assertions=0;cases=[]
def ck(a):
 global assertions
 assert a
 assertions+=1
# Perturbation around a large representable centre: same exact binary values
# are used for native/F3. Distinguish true zero range and finite resolved variation.
for engine in ['native','f3']:
 for scale in [1e-50,1,1e50]:
  base=scale;ulp=math.ulp(base)
  for kind,delta,q,want in [('constant',0,None,'NON_ESTIMABLE_CONSTANT'),('numerical',ulp,None,'REFUSED_UNRESOLVED_RESOLUTION'),('declared',128*ulp,256*ulp,'REFUSED_UNRESOLVED_RESOLUTION'),('resolved',1024*ulp,512*ulp,None)]:
   x=np.tile([base,base+delta],48);a,b=allraw(old,request(x,q,engine))[0],allraw(new,request(x,q,engine))[0]
   ck(a['fields']==b['fields']);ck(a['preflight']==b['preflight'])
   for c in ('C1','C2','C3','C5','C6','C7','C8'):ck(a['classes'][c]==b['classes'][c])
   if want:
    ck(b['classes']['C4']['proxy_qualification']==want);ck(not b['classes']['C4']['proxies'])
   else:
    ck(a==b);ck(abs(b['classes']['C4']['proxies'][0]['value']+1)<1e-12)
   cases.append({'engine':engine,'scale':scale,'case':kind,'old':a['classes']['C4']['proxies'],'new':b['classes']['C4']['proxies'],'reason':b['classes']['C4'].get('proxy_qualification')})
 # The cutoff check remains independent of future suffix in the pre-existing contract.
 r=request([1.,math.nextafter(1.,2.)]*48+[0.]*32,None,engine,[{'name':'macro','start':0,'stop':96}],96)
 s=copy.deepcopy(r);s['values'][96:]=[1e200]*32
 ck(clean(new.h8_analyze(r))==clean(new.h8_analyze(s)))
 # With proxies off, unresolved request remains byte-structure equivalent apart from candidate metadata.
 r=request([1.,math.nextafter(1.,2.)]*48,None,engine,proxies=False)
 ck(clean(old.h8_analyze(r))==clean(new.h8_analyze(r)))
result={'assertions':assertions,'cases':cases,'parent_sha256':hashlib.sha256(paths[0].read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(paths[1].read_bytes()).hexdigest()}
args.out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(assertions,result['candidate_sha256'])
