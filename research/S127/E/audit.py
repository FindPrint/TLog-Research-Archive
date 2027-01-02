#!/usr/bin/env python3
"""Independent interval/rank oracle, adversarial CLI and parity tests."""
import argparse,copy,hashlib,importlib.util,json,math,sys,tempfile,subprocess,os
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from itertools import combinations_with_replacement
import xml.etree.ElementTree as ET
p=argparse.ArgumentParser();p.add_argument('--parent',type=Path,required=True)
p.add_argument('--candidate',type=Path,default=Path(__file__).with_name('TLog_V3_6_4_Universel_Candidate.py'))
p.add_argument('--fixture',type=Path,default=Path(__file__).with_name('example_uncertainty.json'));a=p.parse_args()
def load(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m);return m
old=load(a.parent,'parent');new=load(a.candidate,'candidate')
checks=Counter()
def chk(name,condition):assert condition,name;checks[name]+=1
def run(req):return new.finite_inverse_catalog(req)
def stable(x):
 if isinstance(x,dict):return {k:stable(v) for k,v in x.items() if k!='candidate'}
 if isinstance(x,list):return [stable(v) for v in x]
 return x
def frac(x):return F.from_float(x) if type(x) is float else F(x)
def ratio(x):return F(int(x['numerator']),int(x['denominator']))
def pkt(b,obs=False,cat=False):
 p={'status':'declared_bound','provenance':'fixture','categories' if cat else 'bounds':b}
 if obs:p.update(available_at_exclusive=64,resolution_declared=True,independence_declared=False)
 return p
def meta(basis,unit='u',support='s'):
 return {'basis':basis,'unit':unit,'support':support,'provenance':'fixture'}
def fixture(obs,bounds,kind='numeric'):
 c=dict(id='x',level='micro',scale='micro',role='flux',field=None,backend='external',quantity_type='fixture',unit='u',kind=kind,support='s')
 hs=[dict(id=f'h{i:03d}',labels={'q':'same'},predictions={'x':pkt(b,cat=kind=='categorical')}) for i,b in enumerate(bounds)]
 r=dict(schema='tlog-finite-inverse-v1',cutoff_exclusive=64,questions=['q'],coordinates=[c],
        observations={'x':pkt(obs,True,kind=='categorical')},views=[dict(id='v',coordinates=['x'],extends=[])],
        catalog=dict(id='c',provenance='fixture',available_at_exclusive=0,frozen_before_observation_declared=True,hypotheses=hs))
 r['uncertainty_contract']=dict(schema='tlog-finite-inverse-uncertainty-v1',available_at_exclusive=0,
    provenance='fixture',catalog_scope_complete_declared=True,observation_metadata={'x':meta('instrument_interval')},
    prediction_metadata={h['id']:{'x':meta('declared_model_box')} for h in hs})
 return r
def v(r):return run(r)['uncertainty']['views']['v']
intervals=[list(x) for x in combinations_with_replacement(range(-3,3),2)]
for obs in intervals:
 r=fixture(obs,intervals);q=v(r)
 possible=[];contained=[];partial=[];outside=[]
 for i,b in enumerate(intervals):
  h=f'h{i:03d}';row=q['hypotheses'][i];g=row['coordinates'][0]['geometric_observation_vs_prediction']
  margin=min(obs[0]-b[0],b[1]-obs[1]);gap=max(b[0]-obs[1],obs[0]-b[1],0)
  chk('exact_signed_margin',ratio(g['signed_minimum_containment_margin'])==margin)
  chk('exact_gap',ratio(g['disjoint_gap'])==gap)
  chk('closed_overlap',g['closed_intersection']==(gap==0))
  chk('exact_containment',g['observation_contained']==(margin>=0))
  if gap:outside.append(h)
  else:
   possible.append(h)
   (contained if margin>=0 else partial).append(h)
 chk('exact_membership_sets',q['possible_ids']==possible and q['contained_declared_box_ids']==contained and q['robust_contained_ids']==contained and q['partial_intersection_ids']==partial and q['outside_ids']==outside)
 # Existing point/rectangle relation unaffected by opt-in (ordinary inverse).
 base={k:v for k,v in r.items() if k!='uncertainty_contract'}
 chk('old_new_exact_parity',old.finite_inverse_catalog(base)=={k:v for k,v in run(r).items() if k!='uncertainty'})
# Arbitrary finite decimal precision, binary64 relation and very small/large values.
for obs,bound in [(['0.1','0.1'],[.1,.1]),([0.1,0.1],['0.1','0.1']),
                  ([5e-324,5e-324],[0,1e-323]),(['1e1000','1e1000'],['-1e1000','1e1000']),
                  (['0','0'],['-0','0']),(['-1e-1000','0'],['0','1e-1000']),
                  ([2**53,2**53+1],[2**53,2**53])]:
 q=v(fixture(obs,[bound]));g=q['hypotheses'][0]['coordinates'][0]['geometric_observation_vs_prediction']
 a1,a2=map(frac,obs);b1,b2=map(frac,bound);margin=min(a1-b1,b2-a2);gap=max(b1-a2,a1-b2,0)
 chk('decimal_binary_extreme_exact',ratio(g['signed_minimum_containment_margin'])==margin and ratio(g['disjoint_gap'])==gap)
# Nonempty categorical sets (including equality, overlap, disjoint).
sets=[['a'],['b'],['a','b'],['c'],['a','c'],['a','b','c']]
for obs in sets:
 q=v(fixture(obs,sets,'categorical'))
 for i,b in enumerate(sets):
  g=q['hypotheses'][i]['coordinates'][0]['geometric_observation_vs_prediction']
  chk('category_exact',g['intersection_categories']==sorted(set(obs)&set(b)) and g['observation_categories_outside_prediction']==sorted(set(obs)-set(b)) and g['observation_contained']==(set(obs)<=set(b)))
# Example with MC, group statistics, uncertain/provenance failures and overlap.
r=json.loads(a.fixture.read_text());z=run(r);q=z['uncertainty']['views']['v']
parent={k:v for k,v in r.items() if k!='uncertainty_contract'}
chk('class_MC_exact_unchanged',old.finite_inverse_catalog(parent)=={k:v for k,v in z.items() if k!='uncertainty'})
chk('robust_statistical_separate',q['robust_contained_ids']==['A'] and q['statistical_envelope_contained_ids']==['E'])
chk('possible_unknown_outside',q['possible_ids']==['A','B','D','E'] and q['unresolved_possible_ids']==['D'] and q['outside_ids']==['C'])
u='uncertainty_contract'
for field,val,reason in [('unit','wrong','PRED_DECLARED_UNIT_MISMATCH'),('support','wrong','PRED_DECLARED_SUPPORT_MISMATCH'),('basis','unknown','PRED_EXPLICIT_BASIS_UNKNOWN')]:
 t=copy.deepcopy(r);t[u]['prediction_metadata']['C']['x'][field]=val
 rr=v(t);rec=next(x for x in rr['hypotheses'] if x['id']=='C')['coordinates'][0]
 chk('provenance_unknown_keeps_candidate','C' in rr['unresolved_possible_ids'] and reason in rec['reasons'])
# Explicit unbounded, unknown, absent, future, unresolved resolution.
t=copy.deepcopy(r);t[u]['prediction_metadata']['D']['x']['basis']='unbounded_declared';rec=next(x for x in v(t)['hypotheses'] if x['id']=='D')['coordinates'][0]
chk('unbounded_prediction_distinct','PREDICTION_UNBOUNDED_DECLARED_NO_FINITE_DISCRIMINATION' in rec['reasons'])
t=copy.deepcopy(r);t['observations']['x']={'status':'not_established','provenance':'fixture','available_at_exclusive':64,'resolution_declared':False,'independence_declared':False};t[u]['observation_metadata']['x']['basis']='unbounded_declared'
q=v(t);chk('unbounded_obs_distinct',all('OBSERVATION_UNBOUNDED_DECLARED_NOT_A_FINITE_MEASUREMENT' in x['coordinates'][0]['reasons'] for x in q['hypotheses']) and len(q['unresolved_possible_ids'])==5)
t=copy.deepcopy(r);t['observations']['x']['available_at_exclusive']=65;t['observations']['x']['bounds']='PRIVATE_FUTURE'
o=run(t);chk('future_observation_hidden','PRIVATE_FUTURE' not in json.dumps(o) and len(o['uncertainty']['views']['v']['unresolved_possible_ids'])==5)
t=copy.deepcopy(r);t[u].update(available_at_exclusive=65,observation_metadata='PRIVATE_FUTURE_METADATA')
o=run(t);chk('future_metadata_hidden','PRIVATE_FUTURE_METADATA' not in json.dumps(o) and o['uncertainty']['views']=={})
t=copy.deepcopy(r);t['observations']['x']['resolution_declared']=False
chk('unqualified_resolution',len(v(t)['unresolved_possible_ids'])==5)
t=copy.deepcopy(r);t[u]['observation_metadata']={}
chk('missing_metadata_does_not_exclude',len(v(t)['unresolved_possible_ids'])==5)
t=copy.deepcopy(r);t[u]['observation_metadata']['x']['basis']='represented_point'
chk('false_point_abstains',len(v(t)['unresolved_possible_ids'])==5)
t['observations']['x']['bounds']=[1,1]
q=v(t);chk('point_not_robust',not q['robust_contained_ids'] and 'A' in q['point_or_mixed_contained_ids'])
for key in ('exchangeability_declared','frozen_before_observation_declared'):
 t=copy.deepcopy(r);t[u]['prediction_metadata']['E']['x']['calibration'][key]=False
 chk('group_unknown_retained','E' in v(t)['unresolved_possible_ids'])
t=copy.deepcopy(r);t[u]['prediction_metadata']['E']['x']['calibration'].update(n_calibration_groups=4,rank=5,alpha='0.05')
chk('unbounded_rank_no_containment','E' in v(t)['unresolved_possible_ids'])
# No class-union inference: two partial boxes together cover observation.
t=fixture([0,4],[[0,2],[2,4]]);q=v(t)
chk('union_not_hypothesis_robust',q['possible_ids']==['h000','h001'] and not q['robust_contained_ids'] and not q['class_union_coverage_inferred'])
# S120 co-presence: valid outer disjunction, unresolved outer overlap; blocked guarantees.
t=fixture([1,2],[[0,2],[2,3],[3,4]])
t['certificate_contract']={'schema':'tlog-finite-inverse-certificate-v1','scope':'DECLARED_FINITE_RECTANGULAR_CATALOG_ONLY','provenance':'fixture','scope_description':'fixture',
 **{k:True for k in ('finite_catalog_scope_complete_declared','observation_bounds_valid_declared','exact_rectangular_predictions_declared','outer_envelopes_valid_declared','joint_cartesian_feasibility_declared')}}
for h in t['catalog']['hypotheses']:h['predictions']['x']['fidelity']='robust_exact' if h['id']=='h000' else 'fast_outer_envelope'
q=v(t);chk('S120_outer_overlap_not_containment',q['robust_contained_ids']==['h000'] and q['unresolved_possible_ids']==['h001'] and q['outside_ids']==['h002'])
for key in ('observation_bounds_valid_declared','joint_cartesian_feasibility_declared','outer_envelopes_valid_declared'):
 x=copy.deepcopy(t);x['certificate_contract'][key]=False
 chk('S120_guarantee_blocks_robust',not v(x)['robust_contained_ids'])
# Invalid numeric/type/schema cases, strict malformed declarations.
bad=[]
for value in ([True,2],[float('nan'),2],[1,float('inf')],['1e1001','1e1001'],[2,1],['1/3',2]):
 t=copy.deepcopy(r);t['observations']['x']['bounds']=value;bad.append(t)
for key,val in [('schema','incorrect'),('catalog_scope_complete_declared','yes'),('available_at_exclusive',True),
                ('observation_metadata',{'unknown':meta('instrument_interval')})]:
 t=copy.deepcopy(r);t[u][key]=val;bad.append(t)
for key,val in [('rank',True),('alpha','0'),('alpha','1'),('rank',7),('n_calibration_groups',0),
                ('simultaneous_coordinates',['x','x']),('simultaneous_coordinates',['unknown'])]:
 t=copy.deepcopy(r);t[u]['prediction_metadata']['E']['x']['calibration'][key]=val;bad.append(t)
t=copy.deepcopy(r);t['catalog']['hypotheses'].append(copy.deepcopy(t['catalog']['hypotheses'][0]));bad.append(t)
t=copy.deepcopy(r);t[u]['prediction_metadata']['unknown']={};bad.append(t)
t=fixture(['a'],[['a']],'categorical');t[u]['observation_metadata']['x']['basis']='unbounded_declared';bad.append(t)
for t in bad:
 try:run(t)
 except (ValueError,TypeError,KeyError,OverflowError):chk('invalid_refused',True)
 else:raise AssertionError('accepted invalid packet')
# Work cap: 129 hypotheses * 128 coordinates = 16512. Legacy exact route valid.
big=fixture([0,0],[[0,0] for _ in range(129)])
orig=big['coordinates'][0]
big['coordinates']=[dict(orig,id=f'x{i:03d}') for i in range(128)]
big['views']=[dict(id='v',coordinates=[c['id'] for c in big['coordinates']],extends=[])]
big['observations']={c['id']:pkt([0,0],True) for c in big['coordinates']}
for h in big['catalog']['hypotheses']:h['predictions']={c['id']:pkt([0,0]) for c in big['coordinates']}
big[u]['observation_metadata']={};big[u]['prediction_metadata']={}
o=run(big);chk('work_budget_abstains_and_retains_base',o['uncertainty']['status']=='REFUSED_UNCERTAINTY_WORK_BUDGET' and len(o['views']['v']['not_excluded_ids'])==129)
# CLI in temporary directory with only exact candidate; strict stdout JSON.
env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
with tempfile.TemporaryDirectory() as tmp:
 d=Path(tmp);c=d/'TLog_V3_6_4_Universel_Candidate.py';c.write_bytes(a.candidate.read_bytes())
 def cli(path,req,route='--inverse-catalog',valid=True,raw=None):
  f=d/'input.json';f.write_text(raw if raw is not None else json.dumps(req,allow_nan=False))
  proc=subprocess.run([sys.executable,str(path.resolve()),route,'--input',str(f)],capture_output=True,env=env,cwd=d)
  if valid:
   chk('strict_cli_returncode',proc.returncode==0)
   return json.loads(proc.stdout)
  chk('strict_cli_reject_no_stdout',proc.returncode!=0 and not proc.stdout.strip())
 chk('standalone_candidate_verifies',json.loads(subprocess.run([sys.executable,str(c),'--verify'],capture_output=True,check=True,cwd=d,env=env).stdout)['sections_verified'])
 chk('CLI_legacy_parity',cli(a.parent,parent)==cli(c,parent))
 chk('CLI_optin_parity',cli(c,r)==z)
 cli(c,bad[0],valid=False)
 cli(c,None,valid=False,raw='{"schema":"tlog-finite-inverse-v1","schema":"duplicate"}')
 cli(c,None,valid=False,raw='{"schema":"tlog-finite-inverse-v1","cutoff_exclusive":NaN}')
 # Existing H8 route composes unchanged, including class MC. SVG adds one page.
 h8={'schema':'tlog-h8-v1','values':[math.sin(.31*i)+.2*math.cos(.91*i) for i in range(64)],'axis':list(range(64)),
     'axis_kind':'time','axis_unit':'s','value_unit':'u','order':'ordered','expected_step':1,
     'clock_provenance':'fixture clock','source':'fixture','backend':'f3','cutoff':64,'windows':[dict(name='macro',start=0,stop=64)]}
 b={**h8,'observability':{'schema':'tlog-h8-observability-v1','inverse_catalog':parent}}
 h={**h8,'observability':{'schema':'tlog-h8-observability-v1','inverse_catalog':r}}
 br=cli(a.parent,b,'--h8');hr=cli(c,h,'--h8')
 chk('H8_uncertainty_matches_direct',hr['observability']['inverse_catalog']['uncertainty']==z['uncertainty'])
 modified=copy.deepcopy(hr);modified['observability']['inverse_catalog'].pop('uncertainty')
 chk('H8_legacy_exact_parity',stable(br)==stable(modified))
 chk('H8_29_fields',len(hr['windows'][0]['representations']['raw']['fields'])==29)
 # In-process objects required for exact SVG renderer (qualified records).
 bb=new.h8_analyze(b);hh=new.h8_analyze(h);bp=new._h8_svg_pages(bb);hp=new._h8_svg_pages(hh)
 chk('SVG_additive_read_only',len(hp)==len(bp)+1 and all(bp[k]==hp[k] for k in bp))
 chk('SVG_valid_XML',all(ET.fromstring(x).tag.endswith('svg') for x in hp.values()))
chk('parent_sha',hashlib.sha256(a.parent.read_bytes()).hexdigest()=='cdad29e3536431c08cfa080cf4b96793baf575ba41c575f4fe096720e7acc5d4')
chk('theory_and_registry_exact',old.THEORY_ORIGINAL==new.THEORY_ORIGINAL and old.THEORY_V24==new.THEORY_V24 and old.V25_BATTERY_NAMES==new.V25_BATTERY_NAMES)
print(json.dumps({'checks':dict(checks),'total':sum(checks.values()),'candidate_sha256':hashlib.sha256(a.candidate.read_bytes()).hexdigest(),'parent_sha256':hashlib.sha256(a.parent.read_bytes()).hexdigest(),'scope':'SOFTWARE_ONLY'},sort_keys=True,indent=2))
