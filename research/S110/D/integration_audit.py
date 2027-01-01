#!/usr/bin/env python3
"""S110 actual single-file CLI and immutable-parent AST regression audit."""
from pathlib import Path
import argparse
import ast
import copy
import hashlib
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

import numpy as np

HERE=Path(__file__).resolve().parent
PARENT_SHA='1d2e15c6c97559083a6dd50e5cf5cfb5cedd947bbaafd8905038df4a4f4f9cbb'
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--candidate',type=Path,default=HERE/'TLog_V3_5_0_Universel_Candidate.py')
parser.add_argument('--parent',type=Path,default=HERE.parent.parent/'s104/E/TLog_V3_4_6_Universel_Candidate.py')
parser.add_argument('--out',type=Path,required=True)
args=parser.parse_args()
parent,candidate=args.parent.resolve(),args.candidate.resolve()
out=args.out.resolve();out.mkdir(exist_ok=False)
env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1',PYTHONHASHSEED='0')
sha=lambda x:hashlib.sha256(x).hexdigest()
raw_parent,raw_candidate=parent.read_bytes(),candidate.read_bytes()
assert sha(raw_parent)==PARENT_SHA
standalone=out/'single_file';standalone.mkdir()
isolated=standalone/candidate.name
isolated.write_bytes(raw_candidate)
assert set(standalone.iterdir())=={isolated}
checks={}
def check(name,condition):
    if not bool(condition):
        raise AssertionError(name)
    if name in checks:
        raise ValueError('duplicate check label '+name)
    checks[name]=True
def strict(raw):
    return json.loads(raw,parse_constant=lambda v:(_ for _ in ()).throw(ValueError(v)))
def run(source,flags,ok=True):
    r=subprocess.run([sys.executable,str(source),*map(str,flags)],env=env,capture_output=True,timeout=180)
    if (r.returncode==0)!=ok:
        raise RuntimeError((str(source),flags,r.returncode,r.stderr[-2000:]))
    if not ok:
        assert not r.stdout and b'error:' in r.stderr
    return r
def dump(name,content):
    p=out/name;p.write_text(json.dumps(content,ensure_ascii=False,sort_keys=True,allow_nan=False,indent=2)+'\n')
    return p
def strip_candidate(report):
    base=copy.deepcopy(report)
    base.pop('candidate',None)
    for m in base.get('role_reports',{}).values():
        m['analysis'].pop('candidate',None)
    return base

# AST whitelist is intentionally explicit: a changed existing function
# outside these entry points would be a non-regression blocker.
def definitions(raw):
    tree=ast.parse(raw.decode('utf-8'))
    definitions={}
    for n in tree.body:
        if isinstance(n,(ast.FunctionDef,ast.ClassDef)):
            assert n.name not in definitions,n.name
            definitions[n.name]=ast.dump(n,include_attributes=False)
    return definitions
op,npd=definitions(raw_parent),definitions(raw_candidate)
changed=sorted(n for n in op.keys()&npd if op[n]!=npd[n])
added=sorted(npd.keys()-op.keys())
check('AST_no_removed_functions',op.keys()<=npd.keys())
check('AST_expected_existing_changes',set(changed)=={
    'h8_multiflux_analyze','h8_analyze','_h8_svg_pages','h8_cli',
    'v25_manifest','v30_capabilities','main'})
check('AST_added_helpers_only',set(added)=={
    '_h8_c8_exact_scalar','_h8_c8_ratio','_h8_c8_sign','_h8_c8_envelope',
    '_h8_c8_ref_keys','_h8_c8_ref_text','_h8_c8_ref_rational',
    '_h8_c8_ref_packet','_h8_c8_ref_interval','_h8_c8_reference',
    '_h8_response_atlas','_h8_observability_svg','_h8_observability_prepare',
    '_h8_observability_attach','_h8_observability_selftest'})
pv=strict(run(parent,['--verify']).stdout)
nv=strict(run(isolated,['--verify']).stdout)
check('verification',nv['theory_verified'] and nv['registry_verified'] and nv['sections_verified'] and nv['full_source_seal']['verified'])
check('parent_provenance',nv['parent_sha256']==PARENT_SHA and nv['monolith_sha256']==sha(raw_candidate))
check('historical_theory_texts_and_registry',nv['theory_texts']==pv['theory_texts'] and nv['registry']==pv['registry'])
check('section_inventory_preserved',set(nv['sections'])==set(pv['sections']) and len(nv['sections'])==25)
sections_changed=sorted(k for k,v in nv['sections'].items() if v!=pv['sections'][k])
check('expected_sections_changed',set(sections_changed)=={
    '01 THEORIE_ET_CONTRATS','03A H8_ANALYSE_PRINCIPALE',
    '08 TESTS_LOGICIELS_ET_INTERFACE','10 INTERFACE_UNIFIEE','23 TABLE_UNIQUE_DES_INTERFACES'})
for flag in ('--theory','--theory-original'):
    check('historical_'+flag,run(parent,[flag]).stdout==run(isolated,[flag]).stdout)

# Fixed fixture, no model fitted. Exact declaration t=ln(b/b0) is supplied
# separately from the time axis; its origin and bounds are not inferred.
n=96
rng=np.random.default_rng(11027)
values=rng.normal(size=n).tolist()
axis=list(range(n))
windows=[dict(name='micro',start=48,stop=n),dict(name='meso',start=24,stop=n),dict(name='macro',start=0,stop=n)]
req={'schema':'tlog-h8-v1','values':values,'axis':axis,'axis_kind':'time','axis_unit':'s',
     'value_unit':'V','order':'ordered','windows':windows,'backend':'f3','source':'synthetic fixture',
     'expected_step':1,'clock_provenance':'fixture & <clock> "quoted"','cutoff':n}
envelope={'schema':'tlog-h8-c8-envelope-v1','available_at_exclusive':n,
          'coordinate_definition':'externally declared ln(b/b0)','coordinate_provenance':'fixture scale',
          'value_definition':'external exact X','value_provenance':'fixture observables',
          'variation_bound':'5','variation_provenance':'independent mathematical fixture V',
          'variation_independence_declared':True,'lipschitz_bound':'2',
          'lipschitz_provenance':'independent mathematical fixture L','lipschitz_independence_declared':True,
          'points':[{'t':0,'x':0},{'t':2,'x':2},{'t':4,'x':1}],
          'queries':[{'t':1,'threshold':3},{'t':3,'threshold':1},{'t':4,'threshold':1}]}
d={'kind':'dimension','estimand':'declared geometry','unit':'dimensionless','provenance':'fixture A',
   'bound_status':'declared_external_bound','lower':'3.8','upper':'4.2','available_at_exclusive':n}
reference={'schema':'tlog-h8-reference-identifiability-v1','model_structure':'free_log_scale_coefficient',
           'model_provenance':'declared symbolic fixture','dimension':d,
           'anchor':{**d,'provenance':'fixture B','lower':'4.8','upper':'5.2','independence_declared':True}}
spec={'schema':'tlog-h8-observability-v1','envelope':envelope,'reference':reference,
      'atlas':{'schema':'tlog-h8-response-atlas-v1'}}
base=dump('request_without_observability.json',req)
full=dump('example_observability_request.json',{**req,'observability':spec})
old=strict(run(parent,['--h8','--input',base]).stdout)
new=strict(run(isolated,['--analyze','--input',base]).stdout)
check('old_actual_cli_parity',strip_candidate(old)==strip_candidate(new))
a=run(isolated,['--h8','--input',full])
r=strict(a.stdout); obs=r['observability']
check('actual_cli_optin_parity',new=={k:v for k,v in r.items() if k!='observability'})
check('actual_cli_replay',a.stdout==run(isolated,['--analyze','--input',full]).stdout)
check('envelope_exact_ratios',obs['envelope']['queries'][0]['bounds']==[{'numerator':'0','denominator':'1'},{'numerator':'2','denominator':'1'}])
check('reference_alias_and_intervals',obs['reference']['alias']['status']=='REFERENCE_NON_IDENTIFIABLE' and
      obs['reference']['independent_calibration']['slope_interval']==['-7/5','-3/5'])
check('atlas_29_per_declared_scale_pair',len(obs['atlas']['profiles'])==3*29)
check('no_physical_claim',obs['physical_qualification']=='NOT_ESTABLISHED' and not obs['independence_verified'] and not obs['prediction_validated'])
check('historical_reference_unchanged',r['references']['historical_reference']['value']==4)

p1=out/'figures';p2=out/'figures_replay';json_path=out/'authoritative_report.json'
run(isolated,['--h8','--input',full,'--output',json_path,'--figures-dir',p1])
run(isolated,['--h8','--input',full,'--figures-dir',p2])
mp=strict((p1/'MANIFEST.json').read_bytes())
payload=(json.dumps(r,ensure_ascii=False,sort_keys=True,allow_nan=False,indent=2)+'\n').encode()
check('authoritative_report_same',strict(json_path.read_bytes())==r)
check('authoritative_report_hash',mp['report_sha256']==sha(payload))
check('manifest_byte_exact_replay',(p1/'MANIFEST.json').read_bytes()==(p2/'MANIFEST.json').read_bytes())
for file in mp['files']:
    b=(p1/file['name']).read_bytes()
    root=ET.fromstring(b)
    check('svg_xml_and_bytes_'+file['name'],root.tag=='{http://www.w3.org/2000/svg}svg' and
          len(b)==file['bytes'] and sha(b)==file['sha256'] and b==(p2/file['name']).read_bytes())
check('new_svg_pages',any(x['name'].startswith('observabilite-') for x in mp['files']))
check('manifest_contains_only_listed_files',set(p.name for p in p1.iterdir())=={'MANIFEST.json'}|{f['name'] for f in mp['files']})
before=json_path.read_bytes()
run(isolated,['--h8','--input',full,'--output',json_path],ok=False)
check('no_overwrite',json_path.read_bytes()==before)
run(isolated,['--h8','--input',full,'--figures-dir',p1],ok=False)
check('no_overwrite_svg',(p1/'MANIFEST.json').read_bytes()==(p2/'MANIFEST.json').read_bytes())

future=copy.deepcopy(spec)
future['envelope'].update(available_at_exclusive=n+1,points={'SECRET_FUTURE_OBS':'private'})
future['reference']['anchor'].update(available_at_exclusive=n+1,lower='SECRET_FUTURE_ANCHOR')
future_file=dump('future_declarations.json',{**req,'observability':future})
f=run(isolated,['--h8','--input',future_file]).stdout
fo=strict(f)['observability']
check('actual_cli_future_not_disclosed',b'SECRET_FUTURE' not in f and fo['envelope']['status']=='REFUSED' and fo['reference']['status']=='REFUSED')
suffix=dump('suffix.json',{**req,'axis':axis+[None],'values':values+['not decoded'],'observability':spec})
check('actual_cli_suffix_invariance',run(isolated,['--h8','--input',suffix]).stdout==a.stdout)
uncut={**req,'observability':spec};uncut.pop('cutoff')
run(isolated,['--h8','--input',dump('no_cutoff.json',uncut)],ok=False)
check('actual_cli_no_cutoff_refused',True)
missing={**req,'observability':{'schema':'tlog-h8-observability-v1'}}
run(isolated,['--h8','--input',dump('empty_observability.json',missing)],ok=False)
check('actual_cli_empty_optin_refused',True)

check('immutable_parent_and_candidate',parent.read_bytes()==raw_parent and candidate.read_bytes()==raw_candidate and isolated.read_bytes()==raw_candidate)
summary={'status':'PASS','passed':len(checks),'total':len(checks),'checks':checks,
         'candidate_sha256':sha(raw_candidate),'parent_sha256':PARENT_SHA,
         'ast_changed_existing_functions':changed,'ast_added_functions':added,
         'ast_preserved_existing_function_count':len(op)-len(changed),
         'changed_sections':sections_changed,'figure_files':len(mp['files']),
         'scope':'SOFTWARE_CLI_AND_AST_ONLY; NO_PHYSICAL_VALIDATION'}
dump('integration_audit.json',summary)
print(json.dumps(summary,sort_keys=True,indent=2))
