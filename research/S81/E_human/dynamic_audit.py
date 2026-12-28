"""CLI smoke audit with synthetic fixtures; no scientific adaptation or user data."""
import hashlib,json,pathlib,subprocess,sys,tempfile,os
import numpy as np
source=pathlib.Path(sys.argv[1]).resolve()
dest=pathlib.Path(sys.argv[2]);dest.mkdir(parents=True,exist_ok=True)
results=[]
def strict_load(s):
    def fail(x): raise ValueError('Nonstandard numeric token '+x)
    return json.loads(s,parse_constant=fail)
def run(label,args,expect_json=False,expected=None,timeout=120):
    try:
        p=subprocess.run([sys.executable,str(source),*map(str,args)],capture_output=True,text=True,timeout=timeout)
        info={'label':label,'args':list(map(str,args)),'returncode':p.returncode,'stdout_bytes':len(p.stdout.encode()),'stderr_bytes':len(p.stderr.encode()),'strict_json':False,'stderr_head':p.stderr[:800],'stdout_head':p.stdout[:200]}
        if expect_json:
            try:
                j=strict_load(p.stdout); info['strict_json']=True;info['keys']=list(j) if isinstance(j,dict) else None
                info['statuses']={k:j.get(k) for k in ['status','numeric_ready','physical_qualification','causal_qualification','all_passed'] if isinstance(j,dict) and k in j}
            except Exception as exc: info['parse_error']=str(exc)
        if expected is not None: info['expected_rc']=expected;info['expected_rc_match']=p.returncode==expected
    except subprocess.TimeoutExpired:
        info={'label':label,'timed_out':True}
    # Do not expose absolute workstation or scratch paths in the public record.
    def portable(v):
        if isinstance(v, str):
            return v.replace(str(source), '<MONOLITH>').replace(str(d), '<FIXTURE_DIR>')
        if isinstance(v, list): return [portable(x) for x in v]
        if isinstance(v, dict): return {k: portable(x) for k,x in v.items()}
        return v
    info=portable(info)
    results.append(info)
    print(label,info.get('returncode'),info.get('strict_json'),info.get('stderr_head','')[:100].replace('\n',' '),flush=True)
    return info
with tempfile.TemporaryDirectory(prefix='tlog-s81e-') as directory:
    d=pathlib.Path(directory)
    rng=np.random.default_rng(81777)
    f=d/'clean.csv'
    f.write_text('t,x,y\n'+''.join(f'{i},{x:.16g},{y:.16g}\n' for i,(x,y) in enumerate(rng.normal(size=(96,2)))),encoding='utf-8')
    malformed=d/'malformed.csv';malformed.write_text('x,y\n"broken,2\n',encoding='utf-8')
    gap=d/'gap.csv';gap.write_text('t,x\n0,1\n1,\n2,3\n',encoding='utf-8')
    const=d/'constant.csv';const.write_text('x\n'+'2\n'*64)
    cloud=d/'cloud.npy';np.save(cloud,rng.normal(size=(64,3)))
    prefix=d/'prefix.json';prefix.write_text(json.dumps({'values':rng.normal(size=48).tolist()+['bad suffix'],'cutoff':48,'backend':'f3','order':'ordered_time','dt':0.1,'clock_provenance':'fixture'}))
    initial=hashlib.sha256(f.read_bytes()).hexdigest()
    for flag in ['--help','--help-all','--version','--capabilities','--doctor','--verify','--selftest-fast']:
        run(flag,[flag],flag in {'--capabilities','--doctor','--verify','--selftest-fast'},0)
    help_routes=['--f3','--blackbox','--loupe','--multiaxis','--periodic-exploratory','--prospective','--qualified-battery','--qualified-growth','--s55-axis','--s55-spectrum','--s57-multiflux','--s80-f3-cloud','--joint4','--exact4','--observation-contract','--axis-contract','--s17-joint','--s18-exact4','--s19-contract','--s19-axis','--s8-discrete','--s10-ablation','--s11-guard']
    for route in help_routes: run(route+' help',[route,'--help'],False,0)
    common=['--input',f,'--column','x','--axis-kind','time','--axis-column','t','--axis-unit','s','--expected-step','1','--clock-provenance','fixture']
    run('qualify clean',common+['--qualify'],True,0)
    run('audit output first',['--audit-output',d/'audit.json',*common,'--qualify'],True,0)
    run('audit output last',common+['--qualify','--audit-output',d/'audit2.json'],True,0)
    run('gap qualify',['--input',gap,'--column','x','--qualify'],True,2)
    run('constant qualify',['--input',const,'--qualify'],True)
    run('native voie1',common+['--mode','voie1'],True,0)
    run('native explicit input alias',common+['--qualify','--output',f],False,2)
    hard=d/'hard';os.link(f,hard)
    run('native hardlink alias',common+['--qualify','--output',hard],False,2)
    symlink=d/'symlink';symlink.symlink_to(f)
    run('native symlink alias',common+['--qualify','--output',symlink],False,2)
    run('output pair alias',common+['--qualify','--output',d/'same','--audit-output',d/'same'],False,2)
    run('native absent input',['--input',d/'absent','--qualify'],True)
    run('F3 malformed CSV',['--f3',malformed,'--json'],False,2)
    run('F3 missing CSV',['--f3',d/'absent','--json'],False,2)
    run('F3 clean',['--f3',f,'--targets','x','--fast','--n-null','2','--json'],True,0)
    run('F3 selftest',['--f3','--selftest'],True,0)
    run('F3 selftest report ignored',['--f3','--selftest','--report',d/'f3_selftest.html'],True,0)
    results[-1]['report_created']=(d/'f3_selftest.html').exists()
    run('unordered cloud',['--s80-f3-cloud','--input',cloud,'--columns','x1,x2,x3','--order','unordered'],True,0)
    run('unordered malformed CSV',['--s80-f3-cloud','--input',malformed,'--columns','x,y','--order','unordered'],False,2)
    run('unordered cloud alias',['--s80-f3-cloud','--input',cloud,'--columns','x1,x2','--order','unordered','--output',cloud],False,2)
    run('qualified battery',['--qualified-battery','--input',f,'--column','x','--order','ordered_time','--dt','1','--clock-provenance','fixture','--backend','f3'],True,0)
    run('prospective',['--prospective','--input',prefix],True,0)
    assert hashlib.sha256(f.read_bytes()).hexdigest()==initial
(dest/'dynamic.json').write_text(json.dumps({'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'python':sys.version,'numpy':np.__version__,'results':results},indent=2)+'\n')
