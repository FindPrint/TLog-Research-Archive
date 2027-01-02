#!/usr/bin/env python3
"""Independent fixture harness for V3.6.2 contract; no scientific validation."""
import argparse, copy, hashlib, importlib.util, json, os, pathlib, subprocess, sys, tempfile
from xml.etree import ElementTree
from collections import Counter
import numpy as np

p=argparse.ArgumentParser()
p.add_argument('--parent',type=pathlib.Path,required=True)
p.add_argument('--candidate',type=pathlib.Path,default=pathlib.Path(__file__).with_name('TLog_V3_6_2_Universel_Candidate.py'))
a=p.parse_args()
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);sys.modules[name]=m
    spec.loader.exec_module(m); return m
old=load(a.parent,'s124_parent')
new=load(a.candidate,'s124_candidate')
checks=Counter()
def check(name,test):
    assert test,name
    checks[name]+=1
def canonical(result):
    # Only candidate version metadata is intentionally changed. No other
    # numeric/status/provenance keys are removed.
    if isinstance(result,dict):
        return {k:canonical(v) for k,v in result.items() if k!='candidate'}
    if isinstance(result,list):return [canonical(v) for v in result]
    return result
n=72
rng=np.random.default_rng(124062)
seq=(np.sin(np.arange(n)/7)+rng.normal(scale=.1,size=n)).tolist()
def base(backend,kind='time'):
    return {'schema':'tlog-h8-v1','axis':list(range(n)),'values':seq,
            'axis_kind':kind,'axis_unit':'s' if kind=='time' else 'index',
            'value_unit':'m','source':'device A','backend':backend,'cutoff':n,
            'order':'unordered' if kind=='unordered' else 'ordered',
            'clock_provenance':'clock A' if kind=='time' else None,
            'expected_step':1 if kind=='time' else None,
            'windows':[{'name':'macro','start':0,'stop':n}]}
def frame(req, role='signal'):
    d={'role':role,'source':req['source'],'acquisition_id':'A','frame_id':'lab coordinates',
       'orientation':'oriented','orientation_provenance':'signed basis fixture',
       'axis_kind':req['axis_kind'],'axis_unit':req['axis_unit'],'axis_provenance':req['clock_provenance'],
       'value_unit':req['value_unit'],'physical_dimension':{'value':4,'provenance':'physical geometry fixture'},
       'observed_geometry':{'coordinates':3,'rank':2,'rank_tolerance':.001,
                            'rank_basis':'centered external metric','provenance':'rank fixture'},
       'coordinate_metric':'raw_euclidean',
       'expected_neighbor_metric':'column_standardized_euclidean' if req['backend']=='f3' else 'raw_euclidean',
       'measurement_bound':{'absolute_radius':.001,'unit':req['value_unit'],'provenance':'bound fixture'}}
    d['marker']={k:d[k] for k in ('frame_id','orientation','orientation_provenance','axis_kind','axis_unit','axis_provenance','value_unit','measurement_bound')}
    d['marker'].update(source='device B',acquisition_id='B',independence_declared=True,provenance='marker fixture')
    return d
def contract(*frames,available=n):
    return {'schema':'tlog-h8-observability-v1','reference_frame':
            {'schema':'tlog-h8-reference-frame-v1','available_at_exclusive':available,'frames':list(frames)}}
def run(req,c):
    return new.h8_analyze({**req,'observability':c})
def projection(r):
    return r['observability']['reference_frame']
def parity(req, result):
    v=old.h8_analyze(req)
    q=new.h8_analyze(req)
    check('old_new_baseline',canonical(old.clean_json(v))==canonical(new.clean_json(q)))
    check('opt_in_projection_only',canonical(new.clean_json(q))==canonical(new.clean_json({k:v for k,v in result.items() if k!='observability'})))
    check('all_fields_preserved',v['registry']==q['registry'])
def no_mutation(req,c):
    q=copy.deepcopy(req);p=copy.deepcopy(c);r=run(req,c)
    check('input_immutable',req==q and p==c)
    return r
for backend in ('native','f3'):
    for kind in ('time','index','unordered'):
        req=base(backend,kind); f=frame(req)
        c=contract(f)
        result=no_mutation(req,c)
        parity(req,result)
        r=projection(result)['frames'][0]
        check('actual_backend_not_external_metric',r['neighbor_metric']['backend_path']==f['expected_neighbor_metric'] and r['neighbor_metric']['external_metric_equivalence']=='NOT_ESTABLISHED')
        check('physical_rank_m_separation',r['declared_metadata']['physical_dimension']['value']==4 and r['declared_metadata']['observed_geometry']['rank']==2 and len(r['embedding_diagnostics'])==2)
        check('no_inference',not r['intrinsic_motion_identified'] and not r['external_rank_verified'] and not r['orientation_verified'])
        check('no_auto',not projection(result)['automatic_detrending_or_calibration'] and not r['marker']['correction_performed'])
        check('expected_vs_actual_only',r['neighbor_metric']['status']=='BACKEND_PATH_MATCHES_DECLARATION_ONLY')
        future=contract('UNDECODED_FUTURE_PAYLOAD',available=n+1)
        fr=run(req,future)
        check('future_packet_hides_payload',projection(fr)['frames']==[] and 'UNDECODED_FUTURE_PAYLOAD' not in json.dumps(new.clean_json(fr),allow_nan=False))
        suffix={**req,'values':req['values']+['ignored'],'axis':req['axis']+['ignored']}
        check('prefix_future_suffix',new.clean_json(run(suffix,c))==new.clean_json(result))
        if kind=='time':
            check('marker_declaration_only',r['marker']['status']=='CONDITIONAL_MARKER_DECLARATION_ONLY' and not r['marker']['independence_verified'])
        else:check('marker_axis_provenance_missing',r['marker']['status']=='MARKER_QUALIFICATION_INCOMPLETE_OR_CONFLICT')
        pages=new._h8_svg_pages(result)
        qpages=new._h8_svg_pages(new.h8_analyze(req))
        check('read_only_svg_additive',len(pages)==len(qpages)+1 and all(pages[k]==qpages[k] for k in qpages))
        check('valid_xml',all(ElementTree.fromstring(v).tag.endswith('svg') for v in pages.values()))
        check('svg_read_only',new.clean_json(run(req,c))==new.clean_json(result))
# Named mismatch cases; every case uses same frozen observations.
req=base('f3'); f=frame(req)
cases=[
 ('source','other','ROLE_SOURCE_OR_VALUE_UNIT_MISMATCH'),
 ('value_unit','kg','ROLE_SOURCE_OR_VALUE_UNIT_MISMATCH'),
 ('axis_unit','minutes','ROLE_AXIS_DECLARATION_MISMATCH'),
 ('axis_provenance','other clock','ROLE_AXIS_DECLARATION_MISMATCH'),
 ('orientation','unknown','ORIENTATION_NOT_DECLARED_WITH_PROVENANCE'),
 ('orientation_provenance',None,'ORIENTATION_NOT_DECLARED_WITH_PROVENANCE'),
 ('measurement_bound',None,'MEASUREMENT_BOUND_UNAVAILABLE'),
 ('measurement_bound',{'absolute_radius':1,'unit':'seconds','provenance':'external'},'MEASUREMENT_BOUND_UNIT_MISMATCH'),
 ('expected_neighbor_metric','raw_euclidean','METRIC_DECLARATION_CONFLICT'),
 ('expected_neighbor_metric','unknown','EXPECTED_METRIC_UNDECLARED'),
]
for key,val,why in cases:
    q=copy.deepcopy(f);q[key]=val
    r=projection(run(req,contract(q)))['frames'][0]
    check('explicit_'+why,why in r['reasons'])
for key,val,why in [
    ('source',f['source'],'SAME_DECLARED_SOURCE_OR_ACQUISITION'),
    ('acquisition_id',f['acquisition_id'],'SAME_DECLARED_SOURCE_OR_ACQUISITION'),
    ('acquisition_id',None,'ACQUISITION_ID_UNAVAILABLE'),
    ('independence_declared',False,'INDEPENDENCE_NOT_DECLARED'),
    ('measurement_bound',None,'MARKER_BOUND_UNAVAILABLE'),
    ('value_unit','kg','MARKER_DECLARATION_MISMATCH'),
    ('frame_id','other coordinates','MARKER_DECLARATION_MISMATCH'),
    ('axis_provenance','other clock','MARKER_DECLARATION_MISMATCH'),
    ('measurement_bound',{'absolute_radius':1,'unit':'kg','provenance':'other'},'MARKER_BOUND_UNIT_MISMATCH')]:
    q=copy.deepcopy(f);q['marker'][key]=val
    r=projection(run(req,contract(q)))['frames'][0]
    check('marker_'+why,why in r['marker']['reasons'] and not r['marker']['independence_verified'])
# Invalid declarations. Never coerce boolean, strings or impossible rank.
bad=[]
for key,val in [
    ('role','bad'),('frame_id',''),('source',' leading'),('axis_kind','bad'),
    ('coordinate_metric','bad'),('expected_neighbor_metric','bad'),('orientation','bad'),
    ('physical_dimension',{'value':True,'provenance':'fixture'}),
    ('physical_dimension',{'value':0,'provenance':'fixture'}),
    ('physical_dimension',{'value':3.5,'provenance':'fixture'}),
    ('measurement_bound',{'absolute_radius':-1,'unit':'m','provenance':'fixture'}),
    ('measurement_bound',{'absolute_radius':True,'unit':'m','provenance':'fixture'}),
    ('observed_geometry',{'coordinates':2,'rank':3,'rank_tolerance':0,'rank_basis':'x','provenance':'fixture'}),
    ('observed_geometry',{'coordinates':2,'rank':1,'rank_tolerance':-1,'rank_basis':'x','provenance':'fixture'}),
]:
    q=copy.deepcopy(f);q[key]=val;bad.append(contract(q))
q=copy.deepcopy(f);q['marker']['independence_declared']='yes';bad.append(contract(q))
bad.append(contract(f,f));bad.append(contract())
for c in bad:
    try:run(req,c)
    except ValueError:check('invalid_refused',True)
    else:raise AssertionError('invalid input accepted')
# Multiflux with explicit exact names/source/acquisition and shared axis.
names=['axis_role','target','control','flux']
members=[{'name':name,'values':seq,'axis':list(range(n)),'axis_unit':'s',
          'axis_provenance':'clock A','value_unit':'m','source':'device A',
          'available_at_exclusive':list(range(1,n+1)),'group':'g','acquisition_id':'A'} for name in names]
j={'schema':'tlog-h8-multiflux-v1','axis':list(range(n)),'axis_kind':'time','axis_unit':'s',
   'axis_provenance':'clock A','expected_step':1,'order':'ordered','cutoff':n,'group':'g',
   'backend':'f3','roles':{'axis':names[0],'target':names[1],'controls':[names[2]],'fluxes':[names[3]]},
   'windows':req['windows'],'members':members}
q=frame(req,'target');r=run(j,contract(q));parity(j,r)
check('joint_reports_bound',r['status']=='AVAILABLE_JOINT_DESCRIPTIVE_ONLY' and projection(r)['frames'][0]['role_acquisition_id_text_matches'])
badj=copy.deepcopy(j);badj['axis'][0]=None
out=run(badj,contract(q))
check('joint_refusal_no_metric_fabrication',out['status']=='REFUSED_JOINT_SUPPORT' and projection(out)['frames'][0]['neighbor_metric']['backend_path'] is None)
q['acquisition_id']='different'
r=projection(run(j,contract(q)))['frames'][0]
check('joint_acquisition_mismatch','ROLE_ACQUISITION_ID_MISMATCH' in r['reasons'])
# Actual CLI, independently compare full JSON for the no-opt and opt-in paths.
with tempfile.TemporaryDirectory() as td:
    d=pathlib.Path(td); raw=d/'raw.json'; active=d/'active.json'
    raw.write_text(json.dumps(req));active.write_text(json.dumps({**req,'observability':contract(frame(req))}))
    def cli(path, inp):
        x=subprocess.run([sys.executable,str(path),'--h8','--input',str(inp)],capture_output=True,check=True)
        return json.loads(x.stdout)
    baseline=cli(a.parent,raw); candidate=cli(a.candidate,raw); active_r=cli(a.candidate,active)
    check('cli_parity',canonical(baseline)==canonical(candidate))
    check('cli_opt_in',canonical(candidate)==canonical({k:v for k,v in active_r.items() if k!='observability'}))
    check('cli_schema',projection(active_r)['schema']=='tlog-h8-reference-frame-result-v1')
    refused=d/'refused.json';refused.write_text(json.dumps({**req,'observability':bad[-1]}))
    z=subprocess.run([sys.executable,str(a.candidate),'--h8','--input',str(refused)],capture_output=True)
    check('invalid_cli_nonzero',z.returncode!=0)
check('parent_sha',hashlib.sha256(a.parent.read_bytes()).hexdigest()=='b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732')
check('theory_bytes',old.THEORY_ORIGINAL==new.THEORY_ORIGINAL and old.THEORY_V24==new.THEORY_V24)
check('exact_29_fields',old.V25_BATTERY_NAMES==new.V25_BATTERY_NAMES and len(new.V25_BATTERY_NAMES)==29)
print(json.dumps({'checks':dict(checks),'total':sum(checks.values()),'parent_sha256':hashlib.sha256(a.parent.read_bytes()).hexdigest(),
                  'candidate_sha256':hashlib.sha256(a.candidate.read_bytes()).hexdigest(),'scope':'SOFTWARE_ONLY'},sort_keys=True,indent=2))
