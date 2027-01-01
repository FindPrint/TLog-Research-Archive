"""Small independent same-slot native H8 joint CLI/parent parity fixture."""
import importlib.util, json, os, pathlib, subprocess, sys, tempfile
os.environ.update(OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', PYTHONHASHSEED='0')

def without_s116(x):
    if isinstance(x,dict):
        return {k:without_s116(v) for k,v in x.items()
                if k not in ('embedding_dimension_check','embedding_dimension_diagnostics')}
    if isinstance(x,list):return [without_s116(v) for v in x]
    return x

HERE=pathlib.Path(__file__).resolve().parent
new=HERE/'TLog_V3_5_1_Universel_Candidate.py';parent=HERE.parent/'TLog_V3_5_0_Universel_Candidate.py'
spec=importlib.util.spec_from_file_location('parent_native',parent);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
r=json.loads((HERE/'example_joint_request.json').read_text());r.update(backend='native',cutoff=48,windows=[{'name':'micro','start':0,'stop':48}]);r.pop('profile_pairs')
for f in r['members']:
    f.pop('nulls',None);f.pop('scale_contract',None)
with tempfile.TemporaryDirectory() as d:
    path=pathlib.Path(d)/'native.json';path.write_text(json.dumps(r,allow_nan=False))
    raw=subprocess.check_output([sys.executable,str(new),'--h8','--input',str(path)],timeout=180)
    out=json.loads(raw,parse_constant=lambda v:(_ for _ in ()).throw(AssertionError(v)))
assert out['status']=='AVAILABLE_JOINT_DESCRIPTIVE_ONLY'
assert out['joint_support']['common_valid_count']==48
assert len(out['signed_profiles'])==0
checks={'native_joint_status':True,'native_exact_prefix':True,'single_window_no_fabricated_transition':True}
for f in r['members']:
    request={k:r[k] for k in ('axis','axis_kind','axis_unit','order','windows','backend','expected_step','cutoff')}
    request.update(schema='tlog-h8-v1',clock_provenance=r['axis_provenance'],values=f['values'],value_unit=f['value_unit'],source=f['source'])
    a=m.clean_json(m.h8_analyze(request));b=out['role_reports'][f['name']]['analysis'];a.pop('candidate');b.pop('candidate');assert without_s116(a)==without_s116(b)
    assert len(b['windows'][0]['representations']['raw']['fields'])==29
    checks['native_exact_role_'+f['name']]=True;checks['native_29_fields_'+f['name']]=True
result={'all_passed':all(checks.values()),'passed':len(checks),'total':len(checks),'checks':checks}
(HERE/'native_joint_tests.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print('PASS',len(checks))
