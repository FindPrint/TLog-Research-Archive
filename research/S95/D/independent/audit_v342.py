"""Independent root audit of the joint schema, synthetic fixtures only."""
import copy,hashlib,importlib.util,json,sys
from pathlib import Path
import math
base=Path(__file__).resolve().parent.parent
candidate=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else base/'D/TLog_V3_4_2_Universel_Candidate.py'
fixture=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else base/'D/example_joint_request.json'
s=importlib.util.spec_from_file_location('candidate_s95',candidate)
m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
r=json.loads(fixture.read_text()); checks={}
def ck(key,cond):
    checks[key]=bool(cond);assert checks[key],key
def act(req):return m.h8_analyze(req)
orig=act(r)
ck('available',orig['status']=='AVAILABLE_JOINT_DESCRIPTIVE_ONLY')
ck('no_claim',orig['physical_qualification']=='NOT_ESTABLISHED' and orig['causal_inference']=='NOT_ESTABLISHED' and orig['independent_information']=='NOT_ESTABLISHED' and not orig['prediction_validated'])
ck('roles',set(orig['role_reports'])=={'a','y','c','z'})
ck('29_each',all(len(v['analysis']['windows'])==3 and all(len(w['representations']['raw']['fields'])==29 for w in v['analysis']['windows']) for v in orig['role_reports'].values()))
ck('all_8_each',all(set(w['representations']['raw']['classes'])=={f'C{i}' for i in range(1,9)} for v in orig['role_reports'].values() for w in v['analysis']['windows']))
# All cross-role and explicit cross-field signs must remain linked to exact role/window/field outputs.
idx={(x['role_name'],x['from_window'],x['to_window'],x['representation'],x['field']):x for x in orig['signed_profiles']}
for i,p in enumerate(orig['orientation_profiles']):
    key=(p['from_window'],p['to_window'],p['representation'],p['field'])
    ck(f'pair_sign_{i}',p['signs']==[idx[(p['from_role'],*key)]['sign'],idx[(p['to_role'],*key)]['sign']])
for i,p in enumerate(orig['explicit_cross_field_profiles']):
    key=(p['from_window'],p['to_window'],p['representation'])
    ck(f'explicit_sign_{i}',p['signs']==[idx[(p['from_role'],*key,p['from_field'])]['sign'],idx[(p['to_role'],*key,p['to_field'])]['sign']])
for i,p in enumerate(orig['all_role_sign_vectors']):
    key=(p['from_window'],p['to_window'],p['representation'],p['field'])
    ck(f'vector_{i}',p['signs']==[idx[(role,*key)]['sign'] for role in p['role_names']])
# Independently recompute Holm using exactly reported family (refusals included).
tests=[]
for v in orig['role_reports'].values():
    for w in v['analysis']['windows']:
        for rep in w['representations'].values():
            for fam in rep['classes']['C7']['families']:
                if fam['p_value_meaning']=='NO_RANK_TEST_DETERMINISTIC_OR_NONEXCHANGEABLE_REFERENCE':continue
                tests.extend(f for f in fam['fields'].values() if f['status']!='CATEGORY_NO_RANK_TEST')
ck('family_size',len(tests)==orig['C7_multiplicity']['family_size'])
tests.sort(key=lambda f:f['p_rank'] if f['p_rank'] is not None else 1)
for i,f in enumerate(tests):
    p=f['p_rank']
    a=None if p is None else max(min(1,(len(tests)-j)*(v['p_rank'] if v['p_rank'] is not None else 1)) for j,v in enumerate(tests[:i+1]))
    ck(f'holm_{i}',f['p_holm_joint']==a)
# Append malformed future slots only to one member and the shared axis; not sampled.
future=copy.deepcopy(r);future['axis'] += ['THIS IS FUTURE']
future['members'][1]['values'] += [{'sentinel':'NEVER DECODE'}]
future['members'][2]['axis'] += [{'sentinel':'NEVER DECODE'}]
future['members'][3]['available_at_exclusive'] += [None]
ck('suffix_ignored',act(future)==orig)
# Prefix states which must refuse without inventing measurements.
for key,change in [('missing',lambda v:v['members'][1]['values'].__setitem__(0,None)),
 ('declared_late',lambda v:(v['members'][1]['available_at_exclusive'].__setitem__(3,v['cutoff']+1),v['members'][1]['values'].__setitem__(3,{'future':'do not decode'}))),
 ('group',lambda v:v['members'][1].__setitem__('group','another group')),
 ('axis_unit',lambda v:v['members'][1].__setitem__('axis_unit','bad unit')),
 ('axis_delta',lambda v:v['members'][1]['axis'].__setitem__(3,v['members'][1]['axis'][2])),
 ('shared_duplicate',lambda v:[a.__setitem__(3,a[2]) for a in [v['axis']]+[o['axis'] for o in v['members']]])]:
    req=copy.deepcopy(r);change(req)
    try:
        answer=act(req);ck(key,answer['status'].startswith('REFUSED') and answer['role_reports']=={})
    except ValueError:
        ck(key,True)
# Mutation of role declaration should change ordered interpretation, not claim physical direction.
y=copy.deepcopy(r);y['roles']['axis'],y['roles']['target']=y['roles']['target'],y['roles']['axis']
reversed_roles=act(y)
for name,report in orig['role_reports'].items():
    ck('same_battery_'+name,report['analysis']==reversed_roles['role_reports'][name]['analysis'])
ck('no_independence_relabel',reversed_roles['independent_information']=='NOT_ESTABLISHED')
out={'assertions':len(checks),'passed':sum(checks.values()),'sha256':hashlib.sha256(candidate.read_bytes()).hexdigest(),'fixture_sha256':hashlib.sha256(fixture.read_bytes()).hexdigest(),'scope':'software only; synthetic fixture; no physical validation'}
print(json.dumps(out,sort_keys=True))
Path(__file__).with_name('audit_v342.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
