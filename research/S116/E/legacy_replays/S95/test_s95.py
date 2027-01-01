"""S95-D independent deterministic CLI/API regression tests, no fitting."""
import copy, csv, hashlib, importlib.util, json, os, pathlib, subprocess, sys, tempfile
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONHASHSEED='0')
import numpy as np
HERE=pathlib.Path(__file__).resolve().parent
PARENT=HERE.parent/'TLog_V3_5_0_Universel_Candidate.py'
NEW=HERE/'TLog_V3_5_1_Universel_Candidate.py'
assert hashlib.sha256(PARENT.read_bytes()).hexdigest()=='8c5293e6cbb758c1d6ed498fdcf310a94547f7009aaaf76e4727dd33066673be'

def without_s116(x):
    if isinstance(x,dict):
        return {k:without_s116(v) for k,v in x.items()
                if k not in ('embedding_dimension_check','embedding_dimension_diagnostics')}
    if isinstance(x,list):return [without_s116(v) for v in x]
    return x

def load(p,name):
    spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
m,old=load(NEW,'s95'),load(PARENT,'s94')
rng=np.random.default_rng(202695);n=128
axis=[str(10**19+i)+'.00' for i in range(n)]
vals={'a':rng.normal(size=n).tolist(),'y':rng.normal(size=n).tolist(),'c':rng.normal(size=n).tolist(),'z':rng.normal(size=n).tolist()}
vals['z']=[-2*x+1 for x in vals['c']]
roles={'axis':'a','target':'y','controls':['c'],'fluxes':['z']}
req={'schema':'tlog-h8-multiflux-v1','axis':axis,'axis_kind':'time','axis_unit':'s','axis_provenance':'fixture coordinates','group':'fixture group','expected_step':1,'order':'ordered','backend':'f3','cutoff':n,
     'roles':roles,'windows':[{'name':name,'start':start,'stop':n} for name,start in [('micro',64),('meso',32),('macro',0)]],
     'profile_pairs':[{'from_role':'a','from_field':'Higuchi','to_role':'y','to_field':'TwoNN'}, {'from_role':'y','from_field':'TwoNN','to_role':'a','to_field':'Higuchi'}, {'from_role':'z','from_field':'SampleEn','to_role':'z','to_field':'DFA_Dim'}],
     'members':[{'name':name,'values':v,'axis':axis.copy(),'axis_unit':'s','axis_provenance':'fixture coordinates','source':'synthetic fixture','group':'fixture group','value_unit':'V','available_at_exclusive':list(range(1,n+1))} for name,v in vals.items()]}
req['members'][1]['nulls']=[{'model':'permutation','hypothesis':'declared fixture permutation','B':1,'seed':95}]
req['members'][2]['nulls']=[{'model':'permutation','hypothesis':'declared fixture permutation','B':1,'seed':96}]
req['members'][3]['scale_contract']={'schema':'tlog-h8-scale-v1','scale_definition':'fixture length','scale_unit':'m','scale_relation':'independent_declared','quantity':'Q','quantity_unit':'V','reference_unit':'V','provenance':'fixture Q','reference_provenance':'fixture reference','points':[{'window':name,'b':b,'observed':q,'reference':4,'available_at_exclusive':n} for name,b,q in [('micro',1,4),('meso',2,8),('macro',4,4)]]}
# Binary64 exact affine copies by construction: integers, not floating cancellation.
req['members'][2]['values']=list(range(n));req['members'][3]['values']=[2*x+3 for x in range(n)]
checks={}
def check(k,v):
    assert bool(v),k;checks[k]=True

def strict(raw):
    return json.loads(raw,parse_constant=lambda v:(_ for _ in ()).throw(AssertionError(v)))
def dump(path,value):path.write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n')
def call(p,args,ok=True):
    r=subprocess.run([sys.executable,str(p),*map(str,args)],capture_output=True,timeout=180)
    assert (r.returncode==0)==ok,(p,args,r.returncode,r.stderr[-800:]);return r
with tempfile.TemporaryDirectory() as tmp:
    t=pathlib.Path(tmp); standalone=t/NEW.name;standalone.write_bytes(NEW.read_bytes())
    assert list(t.iterdir())==[standalone]
    fixture=t/'fixture.json';dump(fixture,req);dump(HERE/'example_joint_request.json',req)
    r=call(standalone,['--h8','--input',fixture]);out=strict(r.stdout)
    check('standalone_cli_exact_replay',r.stdout==call(standalone,['--analyze','--input',fixture]).stdout)
    dump(HERE/'example_joint_result_summary.json',{k:out[k] for k in ('status','roles','support_axis','C7_multiplicity','C8','reference_4','physical_qualification','alias_indicators')})
    check('joint_scope',out['status']=='AVAILABLE_JOINT_DESCRIPTIVE_ONLY' and out['joint_support']['common_valid_count']==n)
    check('exact_decimal_span',out['support_axis']['duration']==n-1)
    check('group_declared',out['group']=='fixture group' and not out['C8']['independence_verified'])
    check('all_signed_fields',len(out['signed_profiles'])==4*3*29)
    check('orientation_profiles',len(out['orientation_profiles'])==4*3*3*29)
    check('all_roles_signs',len(out['all_role_sign_vectors'])==3*29 and all(len(p['signs'])==4 for p in out['all_role_sign_vectors']))
    check('cross_field_prespecified',len(out['explicit_cross_field_profiles'])==9)
    for i,p in enumerate(out['explicit_cross_field_profiles']):
        check('cross_no_amplitude_'+str(i),p['amplitude_comparison']=='NOT_PERFORMED' and p['joint_null_test']=='NOT_PERFORMED')
    for i in range(3):
        a,b=out['explicit_cross_field_profiles'][i],out['explicit_cross_field_profiles'][3+i]
        check('cross_reverse_'+str(i),a['signs']==b['signs'][::-1])
    check('alias_all_pairs',len(out['alias_indicators'])==6 and any(a['status']=='EXACT_NONCONSTANT_AFFINE_TARGET_RELATION_CANDIDATE' and {a['left_role'],a['right_role']}=={'c','z'} for a in out['alias_indicators']))
    check('scale_signed_preserved',out['role_reports']['z']['analysis']['scale_contract']['net']==0 and out['role_reports']['z']['analysis']['scale_contract']['positive_mass']>0)
    check('h8_registries_original',old.h8_registry()==m.h8_registry() and len(out['registry']['fields'])==29)
    alltest=[]
    for member in req['members']:
        name=member['name'];newr=copy.deepcopy(out['role_reports'][name]['analysis'])
        single={k:req[k] for k in ('axis','axis_kind','axis_unit','expected_step','order','backend','cutoff','windows')};single.update(schema='tlog-h8-v1',clock_provenance=req['axis_provenance'],values=member['values'],value_unit=member['value_unit'],source=member['source'])
        for key in ('nulls','scale_contract'):
            if key in member:single[key]=member[key]
        original=old.clean_json(old.h8_analyze(single))
        for w in newr['windows']:
            for rep in w['representations'].values():
                check(f'{name}_{w["name"]}_exact_registry',len(rep['fields'])==29 and len(rep['classes'])==8)
                for nul in rep['classes']['C7']['families']:
                    for record in nul['fields'].values():
                        if 'p_holm_joint' in record:
                            joint=record.pop('p_holm_joint');p=record['p_rank'];alltest.append((p,joint))
                            if p is not None:check(f'joint_rank_{len(alltest)}',p<=joint<=1 and record['p_holm']<=joint)
        newr.pop('candidate');original.pop('candidate');check('role_exact_parent_'+name,without_s116(newr)==without_s116(original))
    check('joint_family_size',len(alltest)==out['C7_multiplicity']['family_size']==2*3*28)
    running=0
    for i,(p,joint) in enumerate(sorted(alltest,key=lambda t:t[0] if t[0] is not None else 1)):
        running=max(running,min(1,(len(alltest)-i)*(p if p is not None else 1)))
        check('independent_holm_'+str(i),joint==(None if p is None else running))
    check('no_pair_null_claim',out['C7_multiplicity']['pair_profile_nulls']=='NOT_CALIBRATED')
    def alter(name,fn,reason=None,cli_error=False):
        z=copy.deepcopy(req);fn(z)
        f=t/'variant.json';dump(f,z);r=call(standalone,['--h8','--input',f],ok=not cli_error)
        if cli_error:check(name,not r.stdout and b'error:' in r.stderr);return
        o=strict(r.stdout)
        check(name,o['status']=='REFUSED_JOINT_SUPPORT' and not o['role_reports'] and not o['signed_profiles'] and any(reason in s for s in o['reasons']))
    alter('future_value_not_decoded',lambda q:(q['members'][1]['available_at_exclusive'].__setitem__(45,n+1),q['members'][1]['values'].__setitem__(45,{'private_future':'not a number'})),'FUTURE_VALUE_UNAVAILABLE')
    alter('missing_slot',lambda q:q['members'][1]['values'].__setitem__(10,None),'INCOMPLETE_PREFIX')
    alter('axis_null',lambda q:q['axis'].__setitem__(10,None),'MISSING_AXIS_SLOT')
    alter('member_axis_null',lambda q:q['members'][0]['axis'].__setitem__(10,None),'EXACT_AXIS_PREFIX_MISMATCH')
    alter('shared_duplicate',lambda q:q['axis'].__setitem__(10,q['axis'][9]),'ORDERED_AXIS_NOT_STRICTLY_INCREASING')
    alter('member_duplicate',lambda q:q['members'][1]['axis'].__setitem__(10,q['members'][1]['axis'][9]),'EXACT_AXIS_PREFIX_MISMATCH')
    alter('axis_gap',lambda q:q['axis'].__setitem__(10,str(10**19+100)), 'DECLARED_STEP_MISMATCH')
    alter('unit_mismatch',lambda q:q['members'][1].update(axis_unit='ms'),'AXIS_DECLARATION_MISMATCH')
    alter('clock_mismatch',lambda q:q['members'][1].update(axis_provenance='different clock'),'AXIS_DECLARATION_MISMATCH')
    alter('group_mismatch',lambda q:q['members'][3].update(group='other group'),'GROUP_MISMATCH')
    alter('short_prefix',lambda q:q['members'][3]['values'].pop(),cli_error=True)
    alter('duplicate_role',lambda q:q['roles'].update(axis='y'),cli_error=True)
    alter('bad_step',lambda q:q.update(expected_step=0),cli_error=True)
    alter('window_not_common',lambda q:q['windows'][1].update(stop=n-1),cli_error=True)
    alter('bad_pair',lambda q:q['profile_pairs'][0].update(to_field='not a field'),cli_error=True)
    alter('duplicate_pair',lambda q:q['profile_pairs'].append(copy.deepcopy(q['profile_pairs'][0])),cli_error=True)
    alter('float_loses_precision',lambda q:q['members'][0]['values'].__setitem__(5,2**53+1),cli_error=True)
    # Suffix lengths deliberately differ, all beyond cutoff; not inspected.
    suffix=copy.deepcopy(req);suffix['axis'].extend([{},'invalid']);suffix['members'][0]['axis'].append(None);suffix['members'][2]['values'].extend(['future',{},False]);suffix['members'][3]['available_at_exclusive'].append('invalid')
    f=t/'suffix.json';dump(f,suffix);check('suffix_asymmetric_lengths_types',strict(call(standalone,['--h8','--input',f]).stdout)==out)
    # Exact mixed representations for integer and decimal coordinates.
    mixed=copy.deepcopy(req);mixed['members'][0]['axis']=[10**19+i for i in range(n)];mixed['members'][1]['axis']=[str(10**19+i) for i in range(n)]
    f=t/'mixed.json';dump(f,mixed);check('exact_canonical_coordinates',strict(call(standalone,['--h8','--input',f]).stdout)==out)
    # Scale coordinate kind is physical declaration, not chronology.
    scale=copy.deepcopy(req);scale['axis_kind']='scale';scale['axis_unit']='m';scale['axis_provenance']='fixture scale'
    for member in scale['members']:
        member['axis_unit']='m';member['axis_provenance']='fixture scale';member.pop('nulls',None);member.pop('scale_contract',None)
    f=t/'scale.json';dump(f,scale);o=strict(call(standalone,['--h8','--input',f]).stdout)
    check('scale_not_time',o['status']=='AVAILABLE_JOINT_DESCRIPTIVE_ONLY' and o['role_reports']['y']['analysis']['observation_contract']['axis_kind']=='scale')
    # Historical CLI routes remain byte exact after version/name normalization;
    # H8 help alone intentionally advertises the extra schema.
    aliases=set(m.V30_ROUTES)|{'--joint4','--exact4','--observation-contract','--axis-contract','--s17-joint','--s18-exact4','--s19-contract','--s19-axis','--s8-discrete','--s10-ablation','--s11-guard'}
    assert len(aliases)==27
    def norm(r,p):return r.stdout.decode().replace(p.name,'MONOLITH.py').replace('3.5.0-candidate-s110-c8-observability','VERSION').replace('3.5.1-candidate-s116-c8-embedding-support','VERSION')
    for route in sorted(aliases):
        a,b=norm(call(PARENT,[route,'--help']),PARENT),norm(call(NEW,[route,'--help']),NEW)
        check('old_help_'+route, ('tlog-h8-multiflux-v1' in b and '--input' in b and '--output' in b) if route in ('--h8','--analyze') else a.split()==b.split())
    for arg in ('--theory','--theory-original'):
        check('theory_'+arg,call(PARENT,[arg]).stdout==call(NEW,[arg]).stdout)
    csvp=t/'fixture.csv'
    with csvp.open('w',newline='') as fh:
        writer=csv.writer(fh);writer.writerow(['x']);writer.writerows([[v] for v in vals['a']])
    for label,args in [('battery',['--qualified-battery','--input',csvp,'--column','x','--backend','f3','--order','unordered']),('growth',['--qualified-growth','--input',csvp,'--column','x','--backend','native','--order','unordered']),('native',['--input',csvp,'--column','x','--axis-kind','index','--qualify'])]:
        aa,bb=call(PARENT,args).stdout,call(NEW,args).stdout
        check('historical_numeric_'+label,without_s116(strict(aa))==without_s116(strict(bb)) if label=='battery' else aa==bb)
    # Prior S94 scale fixture with and without scale opt-in parity.
    previous=json.loads((HERE/'example_s94_request.json').read_text());f=t/'s94.json';dump(f,previous)
    a=strict(call(PARENT,['--h8','--input',f]).stdout);b=strict(call(NEW,['--h8','--input',f]).stdout)
    a.pop('candidate');b.pop('candidate');check('legacy_s94_scale_exact',without_s116(a)==without_s116(b))
    f=t/'output.json';call(standalone,['--h8','--input',fixture,'--output',f]);before=f.read_bytes();call(standalone,['--h8','--input',fixture,'--output',f],ok=False);check('output_no_overwrite',f.read_bytes()==before)
    check('output_strict_json',strict(before)==out)
    before=fixture.read_bytes();call(standalone,['--h8','--input',fixture,'--output',fixture],ok=False);check('input_no_overwrite',fixture.read_bytes()==before)
    f=t/'duplicate.json';f.write_text('{"schema":"tlog-h8-multiflux-v1","schema":"tlog-h8-multiflux-v1"}');check('duplicate_json_rejected',not call(standalone,['--h8','--input',f],ok=False).stdout)
    f=t/'nan.json';f.write_text('{"x":NaN}');check('nonfinite_json_rejected',not call(standalone,['--h8','--input',f],ok=False).stdout)
assert all(checks.values())
dump(HERE/'external_tests.json',{'passed':len(checks),'total':len(checks),'checks':checks,'all_passed':True})
print('PASS',len(checks))
