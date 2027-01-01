"""Final R1 audit: exact unchanged numerical API via AST and R0/R1 fixture,
standalone F3 CLI and SVG integrity/path safety. Revision evidence separate."""
from pathlib import Path
import ast,copy,hashlib,importlib.util,json,sys,tempfile,subprocess,xml.etree.ElementTree as ET,shutil,os
from collections import Counter
from fractions import Fraction
import numpy as np
r0=Path(sys.argv[1]).resolve();r1=Path(sys.argv[2]).resolve();out=Path(sys.argv[3])
checks=Counter();fail=[]
def check(k,c,context=None):
    checks[k]+=1
    if not bool(c):fail.append({"check":k,"context":str(context)[:2000]})
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def module(p,n):
    spec=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(spec);sys.modules[n]=m;spec.loader.exec_module(m);return m
m0=module(r0,'candidate_s110_r0');m1=module(r1,'candidate_s110_r1')
def defs(p):
    t=ast.parse(p.read_text())
    return {n.name:ast.dump(n,include_attributes=False) for n in t.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
d0,d1=defs(r0),defs(r1)
changed=[n for n in sorted(d0.keys()&d1.keys()) if d0[n]!=d1[n]]
check('R1_same_definitions',d0.keys()==d1.keys())
check('R1_only_SVG_AST_changed',not any(n!='_h8_observability_svg' for n in changed),changed)
check('R1_original_theory_preserved',m0.THEORY_ORIGINAL==m1.THEORY_ORIGINAL and m0.THEORY_V24==m1.THEORY_V24)
check('R1_registry_identical',m0.h8_registry()==m1.h8_registry())
n=64;axis=list(range(n));vals=np.random.default_rng(110307).normal(size=n).tolist()
req={'schema':'tlog-h8-v1','values':vals,'axis':axis,'axis_kind':'time','axis_unit':'s','value_unit':'V','source':'fixture QA <xml> & unsafe label escaped','order':'ordered','expected_step':1,'clock_provenance':'declared clock','backend':'f3','cutoff':n,'windows':[{'name':'micro','start':32,'stop':n},{'name':'macro','start':0,'stop':n}], 'observability':{'schema':'tlog-h8-observability-v1','envelope':{'schema':'tlog-h8-c8-envelope-v1','available_at_exclusive':n,'coordinate_definition':'ln b/b0','coordinate_provenance':'declared coordinate','value_definition':'X','value_provenance':'declared X','variation_bound':2,'variation_provenance':'independent witness','variation_independence_declared':True,'points':[{'t':0,'x':0},{'t':3,'x':0}],'queries':[{'t':1,'threshold':0},{'t':2,'threshold':'0.1'}]},'reference':{'schema':'tlog-h8-reference-identifiability-v1','model_structure':'free_log_scale_coefficient','model_provenance':'declared identity','dimension':{'kind':'dimension','estimand':'declared geometry','unit':'dimensionless','provenance':'A','bound_status':'declared_external_bound','lower':3,'upper':4,'available_at_exclusive':n},'anchor':{'kind':'dimension','estimand':'declared geometry','unit':'dimensionless','provenance':'B','bound_status':'declared_external_bound','lower':4,'upper':5,'available_at_exclusive':n,'independence_declared':True}},'atlas':{'schema':'tlog-h8-response-atlas-v1'}}}
normalize=lambda m,x:json.loads(json.dumps(m.clean_json(x),allow_nan=False,sort_keys=True))
a=normalize(m0,m0.h8_analyze(req));b=normalize(m1,m1.h8_analyze(req))
check('R0_R1_API_exact',a==b)
check('R1_marginality_status_unchanged',b['observability']['envelope']['joint_extrema_certified'] is False)
with tempfile.TemporaryDirectory(prefix='s110qa-r1-') as t:
    root=Path(t);standalone=root/'alone';standalone.mkdir();local=standalone/r1.name;shutil.copyfile(r1,local)
    cfg=root/'request.json';cfg.write_text(json.dumps(req))
    def cli(args, timeout=180):
        return subprocess.run([sys.executable,str(local),*args],cwd=standalone,capture_output=True,timeout=timeout)
    for tag in ('fig1','fig2'):
        r=cli(['--h8','--input',str(cfg),'--figures-dir',str(root/tag)])
        check('R1_cli_success',r.returncode==0,r.stderr.decode()[-1000:])
        if r.returncode==0:
            check('R1_cli_report_matches',json.loads(r.stdout)==b)
    f=root/'fig1';g=root/'fig2'
    mm=json.loads((f/'MANIFEST.json').read_text())
    payload=json.dumps(b,ensure_ascii=False,indent=2,allow_nan=False,sort_keys=True)+'\n'
    check('R1_svg_report_hash',mm['report_sha256']==hashlib.sha256(payload.encode()).hexdigest())
    for x in mm['files']:
        p=f/x['name']
        check('R1_svg_path_and_hash',Path(x['name']).name==x['name'] and p.stat().st_size==x['bytes'] and sha(p)==x['sha256'])
        xml=ET.parse(p).getroot()
        check('R1_svg_xml_and_no_remote_or_active',xml.tag.endswith('svg') and not any(e.tag.split('}')[-1] in {'script','foreignObject','image','a'} or any('href' in k.lower() for k in e.attrib) for e in xml.iter()))
        check('R1_svg_byte_replay',p.read_bytes()==(g/p.name).read_bytes())
    check('R1_svg_marginality_visible',any('marginal' in f.joinpath(x['name']).read_text().lower() for x in mm['files'] if 'enveloppe' in x['name']))
    check('R1_svg_manifest_replay',(f/'MANIFEST.json').read_bytes()==(g/'MANIFEST.json').read_bytes())
    # No overwrite or aliased input.
    original=cfg.read_bytes()
    symlink=root/'symlink';symlink.symlink_to(f,target_is_directory=True)
    dest=root/'existing.json';dest.write_text('preserve')
    for name,args in [('input',['--output',str(cfg)]),('existing',['--output',str(dest)]),('folder',['--figures-dir',str(f)]),('symlink',['--figures-dir',str(symlink/'new')])]:
        res=cli(['--h8','--input',str(cfg),*args])
        check('R1_cli_no_overwrite_'+name,res.returncode!=0)
        check('R1_source_unchanged',cfg.read_bytes()==original and dest.read_text()=='preserve')
    v=cli(['--verify'])
    check('R1_verify_ok',v.returncode==0,v.stderr.decode()[-1000:])
    verify=json.loads(v.stdout)
    for k in ('sections_verified','theory_verified','registry_verified','extensions_static_verified'):check('R1_verify_'+k,verify[k] is True)
    details={'R0_sha256':sha(r0),'R1_sha256':sha(r1),'changed_defs':changed,'R1_figures':len(mm['files']),'verification':{k:verify.get(k) for k in ('version','theory_verified','sections_verified','registry_verified','extensions_static_verified','monolith_sha256')}}
result={'total_assertions':sum(checks.values()),'checks':dict(sorted(checks.items())),'failures':fail,'details':details,'status':'PASS' if not fail else 'FAIL'}
out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps(result,sort_keys=True))
if fail:sys.exit(1)
