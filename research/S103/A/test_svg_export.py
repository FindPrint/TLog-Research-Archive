"""Independent CLI and security oracle for the S103 candidate. Synthetic only."""
from pathlib import Path
import argparse, ast, copy, hashlib, importlib.util, json, os, subprocess, sys, tempfile, xml.etree.ElementTree as ET
import numpy as np

P=Path(__file__).resolve().parent
C=Path(os.environ.get('S103_CANDIDATE',P/'TLog_V3_4_5_Universel_Candidate.py')).resolve()
PARENT=P.parents[1]/'s102/A/TLog_V3_4_4_Universel_Candidate.py'
assert hashlib.sha256(PARENT.read_bytes()).hexdigest()=='332ae48463ea33b8f9a7f036d41de658d777b610e2205741fb7743209c29568c'
COUNTS={}
def chk(key, yes):
    assert yes,key
    COUNTS[key]=COUNTS.get(key,0)+1
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(p,o):p.write_text(json.dumps(o,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
def cli(args, good=True):
    r=subprocess.run([sys.executable,str(C),*map(str,args)],capture_output=True,timeout=240,
                     env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','PYTHONHASHSEED':'0'})
    chk('cli_exit', (r.returncode==0)==good)
    if not good: chk('error_stderr',len(r.stderr)>0)
    return r
def readfig(d, report):
    m=json.loads((d/'MANIFEST.json').read_bytes())
    chk('manifest_schema', m['schema']=='tlog-h8-svg-v1' and m['physical_certified'] is False)
    canonical=json.dumps(json.loads(report),ensure_ascii=False,indent=2,allow_nan=False,sort_keys=True)+"\n"
    chk('digest_scope',m['report_sha256_scope']=='CANONICAL_UTF8_LF_STRICT_JSON_SORT_KEYS_INDENT_2')
    chk('report_digest',sha(canonical.encode('utf-8'))==m['report_sha256'])
    windows_payload=canonical.replace('\n','\r\n')
    win_recovered=json.dumps(json.loads(windows_payload),ensure_ascii=False,indent=2,allow_nan=False,sort_keys=True)+"\n"
    chk('crlf_emulated_digest',sha(win_recovered.encode('utf-8'))==m['report_sha256'])
    chk('complete_manifest',sorted(p.name for p in d.iterdir())==sorted([x['name'] for x in m['files']]+['MANIFEST.json']))
    allowed={'svg','title','desc','g','rect','text'}
    attrs={'xmlns','width','height','viewBox','role','aria-label','font-family','fill','x','y','font-size','text-anchor','font-weight'}
    out={}
    for p in m['files']:
        b=(d/p['name']).read_bytes()
        chk('file_integrity',sha(b)==p['sha256'] and len(b)==p['bytes'])
        root=ET.fromstring(b)
        chk('svg_size',int(root.attrib['height'])<=16000 and int(root.attrib['width'])==1540)
        for e in root.iter():
            chk('svg_element',e.tag.split('}')[-1] in allowed)
            chk('svg_attributes',set(e.attrib)<=attrs)
            chk('no_links_or_events',not any(k.lower().startswith('on') or 'href' in k for k in e.attrib))
        out[p['name']]=root
    return out
def texts(root):
    return [x.text for x in root.iter() if x.tag.endswith('}title') and x.text is not None]
def verify_fields(report, pages):
    if report['schema']=='tlog-h8-multiflux-result-v1':
        roles=list(report['role_reports'].values())
    else:
        roles=[{'analysis':report}]
    field_pages=[r for n,r in pages.items() if n.endswith('_champs.svg')]
    expected=[]
    if roles:
        for member in roles:
            s=member['analysis']; reps=sorted({r for w in s['windows'] for r in w['representations']})
            # CLI report sorting may reorder representations; use field-page identity instead of positional.
            for rep in reps:
                expected.append((s,rep))
    chk('field_page_count',len(field_pages)==len(expected))
    for r in field_pages:
        ts=texts(r)
        chk('all_29',all(f in ts for f in report['registry']['fields']))
    # Each numerical value is printed exactly, not color-mapped across units.
    alltexts=set(x for r in field_pages for x in texts(r))
    for s,rep in expected:
        for w in s['windows']:
            if rep not in w['representations']:continue
            for f,q in w['representations'][rep]['fields'].items():
                good=q['status'].startswith('AVAILABLE');prefix='cat : ' if good and q['kind']=='categorical' else '' if good else '? '
                value=prefix+('n/d' if q['value'] is None else str(q['value']))
                chk('field_value',value in alltexts)
                chk('field_status',q['status'] in alltexts)
                chk('field_unit',report['registry']['fields'][f]['unit'] in alltexts)
    nullpages=[r for n,r in pages.items() if n.endswith('_nuls.svg')]
    allnull=set(x for r in nullpages for x in texts(r))
    for member in roles:
        for w in member['analysis']['windows']:
            for rep in w['representations'].values():
                for family in rep['classes']['C7']['families']:
                    chk('family_name',family['model'] in allnull)
                    chk('family_meaning',family['p_value_meaning'] in allnull)
                    for q in family['fields'].values():
                        def fmt(v):return 'n/d' if v is None else str(v)
                        expected=f"p={fmt(q['p_rank'])} | Holm={fmt(q['p_holm'])} | joint={fmt(q.get('p_holm_joint'))}"
                        chk('rank_values',expected in allnull)
    return field_pages

def main():
    out=Path(os.environ.get('S103_EVIDENCE',P/'evidence'));out.mkdir(exist_ok=False)
    joint=json.loads((P/'FIXTURE_JOINT.json').read_text())
    rng=np.random.default_rng(1032026)
    noise=rng.normal(size=48)
    vals=np.zeros(48)
    for i in range(1,48):vals[i]=.6*vals[i-1]+noise[i]
    vals+=.35*np.sin(np.arange(48)/4)
    unsafe='<svg onload="alert(1)"><script>&\'</script></svg>'
    base={"schema":"tlog-h8-v1","values":vals.tolist(),"axis":list(range(48)),
          "axis_kind":"time","axis_unit":"s","value_unit":"V","source":"synthetic software fixture",
          "order":"ordered","backend":"native","expected_step":1,"clock_provenance":"declared fixture clock",
          "cutoff":48,"windows":[{"name":n,"start":s,"stop":48} for n,s in [('micro',24),('meso',12),('macro',0)]],
          "proxies":True,"direct_measures":[
            {"window":"micro","rubric":"C1","quantity":unsafe,"value":0,"unit":"V","provenance":"fixture declared"},
            {"window":"macro","rubric":"C4","quantity":"relaxation measurement (fixture declaration)","value":7,"unit":"s","provenance":"fixture declared"}],
          "nulls":[{"model":"permutation","B":2,"seed":193,"hypothesis":unsafe},
                   {"model":"external","hypothesis":"fixed deterministic reference","provenance":"synthetic fixture","exchangeability_declared":False,
                    "series":[{"values":noise.tolist(),"axis":list(range(48)),"provenance":"deterministic fixture"}]}],
          "scale_contract":{"schema":"tlog-h8-scale-v1","scale_definition":"declared length","scale_unit":"m","scale_relation":"independent_declared",
                            "quantity":"Q","quantity_unit":"V","reference_unit":"V","provenance":"fixture",
                            "reference_provenance":"fixture","points":[{"window":n,"b":b,"observed":q,"reference":4,"available_at_exclusive":48}
                                                                         for n,b,q in [('micro',1,4),('meso',2,8),('macro',4,4)]]}}
    dump(out/'single_request.json',base)
    dump(out/'joint_request.json',joint)
    for stem,request in [('single',base),('joint',joint)]:
        path=out/(stem+'_request.json')
        args=['--h8','--input',path]
        # Plain machine JSON and opt-in export must be exact bytes, same CLI.
        plain=cli(args).stdout
        fdir=out/(stem+'_figures')
        q=out/(stem+'_json.json')
        cli(args+['--output',q,'--figures-dir',fdir])
        b=q.read_bytes()
        chk('parity',plain==b)
        report=json.loads(b)
        figures=readfig(fdir,b)
        verify_fields(report,figures)
        if stem=='joint':
            expected=set((x['from_window'],x['to_window'],x['representation']) for x in report['signed_profiles'])
            sign_pages=[r for n,r in figures.items() if n.endswith('_signes.svg')]
            chk('orientation_count',len(sign_pages)==len(expected))
            role_order=[report['roles']['axis'],report['roles']['target'],*report['roles']['controls'],*report['roles']['fluxes']]
            fields=sorted(report['registry']['fields'],key=lambda f:(report['registry']['fields'][f]['h8_class'],f))
            expected_palette={-1:'#ecd1a2',0:'#e3e9f0',1:'#a6d9d2',None:'#d3d7dd'}
            for wa,wb,rep in expected:
                title=f"Profils signés | {wa} → {wb} | {rep}"
                page,=[r for r in sign_pages if r.attrib['aria-label']==title]
                chk('orientation_fields',all(f in texts(page) for f in report['registry']['fields']))
                g=next(e for e in page if e.tag.endswith('}g'))
                cells=[e for e in g if e.tag.endswith('}rect') and e.attrib.get('height')=='27']
                chk('orientation_cells',len(cells)==29*len(role_order))
                labels=[e for e in g if e.tag.endswith('}text') and e.attrib.get('font-size')=='16']
                chk('orientation_labels',len(labels)==len(cells))
                lookup={(x['field'],x['role_name']):x for x in report['signed_profiles'] if (x['from_window'],x['to_window'],x['representation'])==(wa,wb,rep)}
                for i,(cell,label) in enumerate(zip(cells,labels)):
                    f=fields[i//len(role_order)];n=role_order[i%len(role_order)]
                    x=lookup[f,n];sign=x['sign'];st=x['status']
                    symbol={-1:'−',0:'0',1:'+',None:'?'}[sign]
                    if st=='CATEGORY_CHANGE':symbol='≠'
                    if st=='CATEGORY_UNCHANGED':symbol='='
                    chk('sign_exact',texts(label)==[symbol])
                    chk('sign_color',cell.attrib['fill']==expected_palette[sign])
                    chk('orientation_status',texts(cell)==[st])
            chk('role_controls', all(role in str(report['roles']) for role in ('target','controls','axis','fluxes')))
        else:
            qp=[r for n,r in figures.items() if n.endswith('_echelles.svg')]
            chk('scale_trace',len(qp)==1 and any('Net=0.0' in t for t in texts(qp[0])) and any('masse positive' in t for t in texts(qp[0])))
            chk('escaped_injection',any(unsafe in t for r in figures.values() for t in texts(r)))
            chk('direct_zero',any('= 0 ' in t or '= 0.0 ' in t for r in figures.values() for t in texts(r)))
        # Repeat via --analyze alias with stdout.
        rdir=out/(stem+'_replay')
        replay=cli(['--analyze','--input',path,'--figures-dir',rdir]).stdout
        chk('alias_parity',replay==b)
        chk('figures_replay',all(v.read_bytes()==(rdir/v.name).read_bytes() for v in fdir.iterdir()))
    refused=copy.deepcopy(base);refused['scale_contract']['reference_unit']='m'
    rp=out/'refused_scale.json';dump(rp,refused)
    fdir=out/'refused_scale_figures'
    rr=cli(['--h8','--input',rp,'--figures-dir',fdir]).stdout
    pages=readfig(fdir,rr)
    sc=json.loads(rr)['scale_contract']
    chk('scale_refused',sc['status']=='REFUSED' and not sc['segments'])
    chk('scale_refusal_shown',any('OBSERVED_REFERENCE_UNIT_MISMATCH' in t for r in pages.values() for t in texts(r)))
    # Refused joint prefix: no fake role analyses or profiles.
    bad=copy.deepcopy(joint); bad['members'][0]['values'][0]=None
    jp=out/'refused_joint.json';dump(jp,bad)
    jd=out/'refused_joint_figures';rb=cli(['--h8','--input',jp,'--figures-dir',jd]).stdout
    ro=json.loads(rb);pg=readfig(jd,rb)
    chk('joint_refusal',ro['status']=='REFUSED_JOINT_SUPPORT' and len(pg)==1 and not ro['signed_profiles'])
    # Path safety: existing user files and output paths must remain unchanged.
    fixture=out/'single_request.json'
    existing=out/'witness';existing.write_bytes(b'keep this exact')
    symlink=out/'symlink';symlink.symlink_to(existing)
    hard=out/'hard';os.link(fixture,hard)
    existing_dir=out/'existing_dir';existing_dir.mkdir()
    parentlink=out/'parentlink';parentlink.symlink_to(existing_dir,target_is_directory=True)
    dangling=out/'dangling';dangling.symlink_to(out/'nonexistent')
    cases=[(existing,None),(existing_dir,None),(symlink,None),(hard,None),(fixture,None),(dangling,None),
           (parentlink/'new',None),(out/'missing_parent'/'new',None),(out/'shared',out/'shared'),
           (out/'new_folder',out/'new_folder'/'output.json'),(out/'independent',fixture),
           (out/'another',existing),(out/'safe'/'..'/'unsafe',None),(C,None)]
    protected={p:sha(p.read_bytes()) for p in (fixture,existing,hard,C)}
    for folder,output in cases:
        args=['--h8','--input',fixture,'--figures-dir',folder]
        if output is not None:args+=['--output',output]
        cli(args,False)
        chk('protected_files',all(sha(p.read_bytes())==h for p,h in protected.items()))
    chk('linked_dirs_unchanged',not list(existing_dir.iterdir()))
    # Inject publication failure into a controlled function call. The new
    # directory may contain pages but no final manifest. No prior output removed.
    spec=importlib.util.spec_from_file_location('s103_mono',C);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
    report=json.loads((out/'single_json.json').read_bytes())
    pages=m._h8_svg_pages(report)
    target=out/'race'
    old_link=m.os.link
    state={'n':0}
    def race(a,b,*args,**kw):
        state['n']+=1
        if state['n']==2:
            Path(b).write_bytes(b'concurrent witness')
        return old_link(a,b,*args,**kw)
    try:
        m.os.link=race
        failed=False
        try:m._h8_svg_publish(target,pages,report)
        except FileExistsError:failed=True
        chk('concurrent_file_refused',failed)
        chk('concurrent_witness_unchanged',any(p.read_bytes()==b'concurrent witness' for p in target.iterdir()))
        chk('incomplete_no_manifest',not (target/'MANIFEST.json').exists())
    finally:m.os.link=old_link
    # AST boundaries: only entrypoint/test/manifest/capabilities and new helpers.
    def defs(path):
        t=ast.parse(path.read_text())
        return {n.name:ast.dump(n,include_attributes=False) for n in t.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
    a,b=defs(PARENT),defs(C)
    changed=sorted(k for k in a.keys()&b.keys() if a[k]!=b[k])
    added=sorted(set(b)-set(a))
    chk('ast_existing_functions',changed==['h8_cli','h8_selftest','v25_manifest','v30_capabilities'] and not set(a)-set(b))
    chk('ast_additions',added==['_h8_svg_pages','_h8_svg_preflight','_h8_svg_publish'])
    summary={'checks':COUNTS,'assertions':sum(COUNTS.values()),'changed_functions':changed,'new_functions':added,
             'parent_sha256':sha(PARENT.read_bytes()),'candidate_sha256':sha(C.read_bytes()),'physical_certified':False}
    dump(Path(os.environ.get('S103_AUDIT',P/'SVG_AUDIT.json')),summary)
    print(json.dumps(summary,sort_keys=True))
if __name__=='__main__':main()
