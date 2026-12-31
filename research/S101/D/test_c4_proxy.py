"""Independent exact-rational oracle and H8 public route parity controls."""
from fractions import Fraction
import argparse, copy, hashlib, importlib.util, json, math, os, pathlib, subprocess, sys, tempfile
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
import numpy as np
P=pathlib.Path(__file__).resolve().parent; a=argparse.ArgumentParser();a.add_argument('--parent',type=pathlib.Path,default=P.parents[1]/'s95/D/TLog_V3_4_2_Universel_Candidate.py');a.add_argument('--candidate',type=pathlib.Path,default=P/'TLog_V3_4_3_Universel_Candidate_S101.py');a.add_argument('--out',type=pathlib.Path,default=P/'REGRESSION.json');args=a.parse_args()
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
old,new=load(args.parent,'v342'),load(args.candidate,'v343')
assert hashlib.sha256(args.parent.read_bytes()).hexdigest()=='950df6e54188440b213aac04422df65b5bbff35cf59f1bbec550a01aa42e0b06'
checks={}; observed=[]
def check(key,ok):
 assert bool(ok),key;checks[key]=True

def req(x,q,backend,proxies=True):
 n=len(x);return dict(schema='tlog-h8-v1',values=list(map(float,x)),axis=list(range(n)),axis_kind='time',axis_unit='s',value_unit='V',order='ordered',windows=[{'name':'macro','start':0,'stop':n}],backend=backend,source='S101 software fixture',expected_step=1,clock_provenance='fixture',cutoff=n,resolution=q,proxies=proxies)
def raw(m,r):return m.h8_analyze(r)['windows'][0]['representations']['raw']
def c4(v):return v['classes']['C4']
def nover(v):
 if isinstance(v,dict):return {k:nover(x) for k,x in v.items() if k not in ('candidate','version')}
 if isinstance(v,list):return [nover(x) for x in v]
 return v

def exact_corr(x):
 x=[Fraction.from_float(float(v)) for v in x]; a=x[:-1];b=x[1:];n=len(a);mx=sum(a)/n;my=sum(b)/n;cov=sum((u-mx)*(v-my) for u,v in zip(a,b));s1=sum((u-mx)**2 for u in a);s2=sum((v-my)**2 for v in b)
 return (0. if cov==0 else math.copysign(math.sqrt(float(cov**2/s1/s2)),cov)) if s1 and s2 else None

fixtures={
 'constant_zero':([0.]*96,None,'NON_ESTIMABLE_CONSTANT'),
 'constant_offset':([1.]*96,1e-3,'NON_ESTIMABLE_CONSTANT'),
 'binary64_floor':([1.,np.nextafter(1.,2.)]*48,None,'REFUSED_UNRESOLVED_RESOLUTION'),
 'declared_floor':([1.,1.0000000001]*48,1e-8,'REFUSED_UNRESOLVED_RESOLUTION'),
 'equal_declared_floor':([1.,1.+2**-20]*48,2**-20,'REFUSED_UNRESOLVED_RESOLUTION'),
 'resolved_small_absolute':([1e-100,2e-100]*48,None,None),
 'resolved_above_declared':([1.,1.+2**-20]*48,2**-21,None),
 'resolved_corr_zero':([0.,1.,0.,-1.,0.]*20,None,None),
 'ordinary_positive':(np.arange(96),None,None),
 'ordinary_negative':([1.,2.]*48,None,None),
 'ordinary_noise':(np.random.default_rng(2026101).normal(size=96),None,None),
 'range_nonrepresentable':([-1e308,1e308]*48,None,'REFUSED_NUMERIC_RANGE'),
}
for b in ('native','f3'):
 for name,(x,q,want) in fixtures.items():
  r=req(x,q,b); u,v=raw(old,r),raw(new,r); key=f'{b}/{name}';p=c4(v)['proxies'];before=c4(u)['proxies'];check(key+'/29_unchanged',u['fields']==v['fields']);check(key+'/C1_unchanged',u['classes']['C1']==v['classes']['C1']);check(key+'/C8_unchanged',u['classes']['C8']==v['classes']['C8']);check(key+'/no_class_mean',not any(k=='aggregate' for k in v['classes']));check(key+'/preflight_unchanged',u['preflight']==v['preflight'])
  if want:
   check(key+'/abstention',not p);check(key+'/reason',c4(v)['proxy_qualification']==want)
   if want=='REFUSED_UNRESOLVED_RESOLUTION':check(key+'/original_defect',len(before)==1 and before[0]['value']==-1.)
  else:
   check(key+'/oracle',len(p)==1 and math.isclose(p[0]['value'],exact_corr(x),rel_tol=0,abs_tol=5e-14));check(key+'/unchanged_resolved',u==v)
  observed.append(dict(case=key,base_status=u['preflight']['status'],base_C4=before,candidate_C4=p,reason=c4(v).get('proxy_qualification'),C1=v['classes']['C1']['proxies']))
 # With proxies disabled all outputs unchanged, no extra proxy status.
 r=req(fixtures['binary64_floor'][0],None,b,False);check(b+'/disabled_exact',nover(old.h8_analyze(r))==nover(new.h8_analyze(r)))
 # Public H8 joint request reuses the exact frozen S95 fixture: old/new outputs
 # except version metadata must be identical on regular, resolved observations.
 for mode in ('ordered_joint','ordered_joint_refused_member'):
  n=96;rng=np.random.default_rng(121); names=['a','y','c','z']; vals=[rng.normal(size=n).tolist() for _ in names]
  if mode.endswith('refused_member'):vals[3]=list(map(float,fixtures['binary64_floor'][0]))
  joint=dict(schema='tlog-h8-multiflux-v1',axis=list(range(n)),axis_kind='time',axis_unit='s',axis_provenance='fixture clock',expected_step=1,group='software',order='ordered',backend=b,cutoff=n,roles={'axis':'a','target':'y','controls':['c'],'fluxes':['z']},profile_pairs=[{'from_role':'a','from_field':'Higuchi','to_role':'z','to_field':'MaxLyapunov'}],windows=[{'name':'micro','start':48,'stop':n},{'name':'macro','start':0,'stop':n}],members=[dict(name=k,values=x,axis=list(range(n)),axis_unit='s',axis_provenance='fixture clock',source='fixture',group='software',value_unit='V',available_at_exclusive=list(range(1,n+1)),proxies=True) for k,x in zip(names,vals)])
  u=old.h8_analyze(joint);v=new.h8_analyze(joint);check(b+'/'+mode+'/joint_status_same',u['status']==v['status']=='AVAILABLE_JOINT_DESCRIPTIVE_ONLY');
  for key in ('signed_profiles','orientation_profiles','all_role_sign_vectors','explicit_cross_field_profiles','alias_indicators','joint_support'):check(b+'/'+mode+'/'+key,u[key]==v[key])
  if mode.endswith('refused_member'):
   for w in v['role_reports']['z']['analysis']['windows']:check(b+'/'+mode+'/'+w['name'],not c4(w['representations']['raw'])['proxies'])
  else:check(b+'/'+mode+'/complete_parity',nover(u)==nover(v))
# Actual CLI JSON, not private function surrogate.
with tempfile.TemporaryDirectory() as tmp:
 p=pathlib.Path(tmp)/'input.json';p.write_text(json.dumps(req(fixtures['binary64_floor'][0],None,'native')))
 for cmd in ('--h8','--analyze'):
  out=subprocess.check_output([sys.executable,str(args.candidate),cmd,'--input',str(p)],timeout=120); v=json.loads(out,parse_constant=lambda s:(_ for _ in ()).throw(ValueError(s)));check('CLI/'+cmd,not c4(v['windows'][0]['representations']['raw'])['proxies'])
check('integrated_H8',new.h8_selftest()['all_passed'])
check('original_theory_registry',old.V25_BATTERY_CLASSES==new.V25_BATTERY_CLASSES and old.THEORY_ORIGINAL==new.THEORY_ORIGINAL and old.THEORY_V24==new.THEORY_V24)
args.out.write_text(json.dumps(dict(passed=len(checks),total=len(checks),checks=checks,observed=observed),indent=2,sort_keys=True)+'\n');print('PASS',len(checks))
