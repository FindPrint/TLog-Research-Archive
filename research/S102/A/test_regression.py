"""S102-A deterministic held tests, independent common-denominator integer oracle."""
import hashlib, json, pathlib, sys, importlib.util, math, subprocess, os, ast
os.environ.update(OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
import numpy as np
P=pathlib.Path(__file__).resolve().parent
def load(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);return m
old=load(P.parents[1]/'s101/D/TLog_V3_4_3_Universel_Candidate.py','v343')
new=load(P/'TLog_V3_4_4_Universel_Candidate.py','v344')
assert hashlib.sha256(pathlib.Path(old.__file__).read_bytes()).hexdigest()=="569e51d33e28fc16a5fd1c01fe1a895af774a276dd42ec894aa7952ddb3e9e1b"
rng=np.random.default_rng(102043)
checks={};results=[]
def check(k,b):
 assert b,k
 checks[k]=True
def oracle(obs,tr,te):
 n=len(tr);exceed=0
 for held in te:
  tol=32*math.ulp(max(map(abs,[obs,held,*tr])))
  ratios=[float(x).as_integer_ratio() for x in [*tr,obs,held,tol]]
  den=max(q for p,q in ratios); ints=[p*(den//q) for p,q in ratios]; s=sum(ints[:n])
  exceed+=abs(n*ints[n+1]-s)+n*ints[n+2]>=abs(n*ints[n]-s)
 return (1+exceed)/(len(te)+1)
for i in range(64):
 offsets=rng.integers(0,33,8);offsets[0]=0;offsets[1]=32
 held=rng.integers(-32,65,8)
 for e in (-800,-400,0,400,800):
  unit=math.ldexp(1.,e); ulp=math.ulp(unit)
  tr=[unit+int(k)*ulp for k in offsets]; te=[unit+int(k)*ulp for k in held]
  for near in (True,False):
   obs=unit+int(rng.integers(-32,65))*ulp if near else 1.01*unit
   c, zz,z=new.s46_loupe_calibration(obs,tr,te,True); a,_,_=old.s46_loupe_calibration(obs,tr,te,True)
   k=f'{i}/{e}/{near}'
   check(k+'/refusal',c['status']=='NULL_DISPERSION_BELOW_NUMERICAL_RESOLUTION' and z is None and zz is None)
   check(k+'/rank',c['p_raw']==oracle(obs,tr,te))
   check(k+'/bound',1/(len(te)+1)<=c['p_raw']<=1)
   for label,t0,t1,inf in [('missing_train',[None,*tr],te,True),('missing_test',tr,[None,*te],True),('no_inference',tr,te,False)]:
    b,h,z=new.s46_loupe_calibration(obs,t0,t1,inf);check(k+'/'+label,b['p_raw'] is None and z is None and h is None)
   results.append({'i':i,'exp':e,'near':near,'observed':obs,'old_z':a['z'],'old_p':a['p_raw'],'new_p':c['p_raw']})
  tr=(rng.normal(size=8)*unit).tolist();te=(rng.normal(size=8)*unit).tolist();obs=float(rng.normal()*unit)
  check(f'ordinary/{i}/{e}',new.s46_loupe_calibration(obs,tr,te,True)==old.s46_loupe_calibration(obs,tr,te,True))
  for value in (unit,0.):
   check(f'constant/{i}/{e}/{value}',new.s46_loupe_calibration(unit,[value]*8,[value]*8,True)==old.s46_loupe_calibration(unit,[value]*8,[value]*8,True))
# Explicit consumers: use controlled battery, not evidence that real surrogate generates these values.
classes=new.V25_BATTERY_CLASSES;names=new.V25_BATTERY_NAMES;classes={c:tuple(v) for c,v in classes.items()}
x=np.random.default_rng(105).normal(size=48)
typed={k:new.typed_field_contract(k) for k in names}
# Derive the actual view typed registry from source via returned default route fixture.
def test_view(m, focal="Higuchi"):
 count=0
 def batt(x,resolution=None):
  nonlocal count
  a={k:1.+(count%4)*.1 for k in names}; a['SpectralRegime']='unknown'
  a[focal]=1.01 if count==0 else (float(np.nextafter(1.,2.)) if count%2 else 1.)
  count+=1
  return a
 core={'estimator_battery':batt,'_anchor_from_battery':m._anchor_from_battery}
 # explicit types for anchors in view function (caller normally constructs them)
 ts=dict(typed)
 for k in m.S46_LOUPE_ANCHORS:ts[k]=dict(typed['Higuchi'])
 return m.s46_loupe_view(x,{'status':'ok','n_finite':48},names,ts,classes,48,None,None,core,'permutation',8,True,102,(4.,),(),{k:1 for k in names},False,False)
u,_,_=test_view(old);v,tests,pairs=test_view(new)
a=u['fields']['Higuchi']['calibration'];b=v['fields']['Higuchi']['calibration']
check('view/old_amp',abs(a['z'])>1e12)
check('view/rank',b['z'] is None and b['p_raw']==.2)
check('view/29',v['field_count']==29 and u['field_count']==29)
for j,p in enumerate(v['oriented_contrasts']):
 if 'Higuchi' in (p['from'],p['to']):check(f'view/pair/{j}',p['signed_difference_z_from_minus_to'] is None and p['p_raw'] is None)
check('view/ablation','Higuchi' not in v['ablation']['full']['support'])
check('view/holm',new.s46_loupe_holm(tests,.05)['n_testable']>0 and b['p_adjusted'] is not None)
# Extend the controlled support-propagation witness to each of the 28 numeric
# registry fields; categorical SpectralRegime remains nonnumeric.
for focal in names:
 if focal == 'SpectralRegime':
  check('allfields/categorical',v['fields'][focal]['calibration']['p_raw'] is None);continue
 a,_,_=test_view(old,focal);b,ts,_=test_view(new,focal)
 f0=a['fields'][focal]['calibration'];f1=b['fields'][focal]['calibration']
 check('allfields/'+focal+'/old_amp',abs(f0['z'])>1e12)
 check('allfields/'+focal+'/rank',f1['z'] is None and f1['p_raw']==.2)
 for j,pair in enumerate(b['oriented_contrasts']):
  if focal in (pair['from'],pair['to']):check('allfields/'+focal+'/pair/'+str(j),pair['signed_difference_z_from_minus_to'] is None and pair['p_raw'] is None)
 check('allfields/'+focal+'/ablation',focal not in b['ablation']['full']['support'])
# An exact matched power-of-two rescaling, including tied raw-distance rank.
for i in range(64):
 tr=[1.,float(np.nextafter(1.,2.))]*4
 te=[1.+int(k)*math.ulp(1.) for k in rng.integers(-32,65,8)]
 obs=1.+int(rng.integers(-32,65))*math.ulp(1.)
 ref=new.s46_loupe_calibration(obs,tr,te,True)[0]
 for e in (-800,-400,400,800):
  factor=math.ldexp(1.,e)
  c,_,_=new.s46_loupe_calibration(obs*factor,[x*factor for x in tr],[x*factor for x in te],True)
  check(f'matched_scale/{i}/{e}',c['p_raw']==ref['p_raw'] and c['status']==ref['status'])
# AST audit: no changes unrelated to the targeted calibration, provenance and test.
def funcs(m):
 t=ast.parse(pathlib.Path(m.__file__).read_text());return {n.name:ast.dump(n,include_attributes=False) for n in t.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
a,b=funcs(old),funcs(new);changed=sorted(k for k in a if a[k]!=b[k])
check('AST/changed',changed==['s46_extension_selftest','s46_loupe_calibration','v25_manifest'])
check('AST/same_names',a.keys()==b.keys())
check('registry',old.V25_BATTERY_NAMES==new.V25_BATTERY_NAMES and old.V25_BATTERY_CLASSES==new.V25_BATTERY_CLASSES)
check('theory',old.THEORY_ORIGINAL==new.THEORY_ORIGINAL and old.THEORY_V24==new.THEORY_V24)
(P/'REGRESSION.json').write_text(json.dumps(dict(passed=len(checks),total=len(checks),checks=checks,observed=results,changed=changed,old_function_count=len(a)),sort_keys=True,indent=2)+'\n')
print('PASS',len(checks))
