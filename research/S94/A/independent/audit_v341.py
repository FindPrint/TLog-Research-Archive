from pathlib import Path
import hashlib, importlib.util, sys, copy, math, json
import numpy as np
ROOT=Path(__file__).resolve().parent
OLD=ROOT.parent/'TLog_V3_4_0_Universel_Candidate.py'
NEW=ROOT.parent/'A/TLog_V3_4_1_Universel_Candidate.py'
def load(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(OLD)=='e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e'
old,new=load(OLD,'s94_old'),load(NEW,'s94_new')
fixture=json.loads((ROOT.parent/'A/example_request.json').read_text())
rng=np.random.default_rng(94006);cases=[];checks=0
def check(v):
 global checks
 assert v
 checks+=1
for i in range(8):
 # Independent signals and distinct scale ranges, never field-average.
 q=copy.deepcopy(fixture)
 x=rng.normal(size=128) if i%2==0 else np.sin(np.arange(128)*.17)+rng.normal(scale=.05,size=128)
 q['values']=x.tolist();q['source']='root independent software fixture '+str(i)
 a=[1,2,4] if i<4 else [2**-10,2**2,2**20]
 p=[2.,8.,.5] if i%2==0 else [8.,.5,2.]
 for j,e in enumerate(q['scale_contract']['points']):e.update(b=a[j],observed=p[j],reference=4.)
 n=copy.deepcopy(q);n.pop('scale_contract')
 orig=old.h8_analyze(n);new_legacy=new.h8_analyze(n);full=new.h8_analyze(q);path=full.pop('scale_contract')
 orig.pop('candidate',None);new_legacy.pop('candidate',None);full.pop('candidate',None)
 check(orig==new_legacy==full)
 check(path['status']=='AVAILABLE_DECLARED_SCALE_PATH_NOT_PHYSICAL')
 check([e['sign'] for e in path['segments']]==['positive','negative'] if i%2==0 else ['negative','positive'])
 check(abs(path['net']-math.log(p[-1]/p[0]))<2e-14)
 check(all(abs(e['delta_log_b']-math.log(a[j+1]/a[j]))<1e-13 for j,e in enumerate(path['segments'])))
 check(all(not v for k,v in path['C8'].items() if isinstance(v,bool)))
 check(path['C7']['p_value'] is None and not path['C7']['historical_window_field_nulls_apply'])
 check(len(path['segments'])==2 and path['class_aggregation']=='NONE')
 cases.append({'id':i,'net':path['net'],'signs':[e['sign'] for e in path['segments']]})
# Equal-ratio ties despite differing numerator+denominator magnitudes and exact ratios.
r=copy.deepcopy(fixture)
for j,e in enumerate(r['scale_contract']['points']): e.update(observed=float(2**(j*80)),reference=float(2**(j*80-1)))
t=new.h8_analyze(r)['scale_contract']
check(t['status']=='AVAILABLE_DECLARED_SCALE_PATH_NOT_PHYSICAL')
check(t['net']==0 and t['positive_mass']==0 and t['negative_mass']==0)
# Compare physical span against observation counts for non-unit cadence, exact timestamps as strings.
r=copy.deepcopy(fixture);r['axis']=[str(10**19+2*i) for i in range(128)];r['expected_step']=2
r['scale_contract'].update(scale_relation='observed_axis_span',scale_unit=r['axis_unit'])
for e,n in zip(r['scale_contract']['points'],[64,96,128]):e['b']=2*(n-1)
t=new.h8_analyze(r)['scale_contract'];check(t['status']=='AVAILABLE_DECLARED_SCALE_PATH_NOT_PHYSICAL');check([v['observed_axis_span'] for v in t['observation_support']]==[126.,190.,254.])
r['scale_contract']['points'][0]['b']=128
t=new.h8_analyze(r)['scale_contract'];check(t['status']=='REFUSED' and t['net'] is None)
print(json.dumps({'candidate_sha256':sha(NEW),'parent_sha256':sha(OLD),'assertions':checks,'cases':cases,'scope':'independent root H8 API parity and scale-contract numerical invariance. No scientific certification.'},sort_keys=True,indent=2,allow_nan=False))
