"""Static function AST and real native CLI parity for the frozen UI-only candidate."""
import ast,hashlib,json,os,pathlib,subprocess,sys,tempfile
from pathlib import Path
import numpy as np
PARENT='0165f55e785885c918767c5fb1de9d397d46f2832e40a0f13d13eb947437b636'
CANDIDATE='c4e57f77765be01bc916511a8594363372b2fee77524cb815d8f1f5c23a5bdd7'

def run(parent,candidate):
  assert hashlib.sha256(parent.read_bytes()).hexdigest()==PARENT
  assert hashlib.sha256(candidate.read_bytes()).hexdigest()==CANDIDATE
  def astmap(p): return {n.name:ast.dump(n) for n in ast.parse(p.read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
  a,b=astmap(parent),astmap(candidate)
  changed=[k for k in a if a[k]!=b[k]]
  allowed=['v25_manifest','v30_native_main','f3_main','main','s46_feature_cli','s80_f3_cloud_cli']
  checks={'identical_function_names':set(a)==set(b),'changed_only_interface_manifest':changed==allowed}
  env={**os.environ,'OPENBLAS_NUM_THREADS':'1'}
  with tempfile.TemporaryDirectory() as td:
    d=Path(td); x=np.random.default_rng(81701).normal(size=96); np.save(d/'data.npy',x)
    def call(path,args):
      r=subprocess.run([sys.executable,str(path),*args],cwd=d,capture_output=True,env=env,timeout=180)
      if r.returncode: raise RuntimeError(f'{args}: {r.returncode}: {r.stderr[-500:]}')
      return r.stdout
    p=d/parent.name;p.write_bytes(parent.read_bytes());q=d/candidate.name;q.write_bytes(candidate.read_bytes())
    for route in ('--theory','--theory-original'):
      checks[route+'_byte_exact']=call(p,[route])==call(q,[route])
    modes={'voie1':['--mode','voie1'],'voie2':['--mode','voie2','--bootstrap','3','--iaaft','3','--no-stress']}
    summaries={}
    for name,args in modes.items():
      cmd=[*args,'--input','data.npy','--axis-kind','index','--seed','7']
      old,new=[json.loads(call(engine,cmd)) for engine in (p,q)]
      differences=[k for k in set(old)|set(new) if old.get(k)!=new.get(k)]
      checks[name+'_no_numeric_changes']=set(differences)<= {'version','duree_s','elapsed_s'}
      summaries[name]={'top_level_keys':len(old),'differences':differences}
    checks['no_execution_on_import']=all(call(engine,['--verify']) for engine in (p,q))
    # Separate import test using runpy, no CLI execution or files generated.
    for name,engine in [('parent',p),('candidate',q)]:
      pp=subprocess.run([sys.executable,'-c',f'import runpy; runpy.run_path({str(engine)!r},run_name="not_main")'],cwd=d,capture_output=True,env=env,timeout=60)
      checks[name+'_import_silent']=pp.returncode==0 and not pp.stdout and not pp.stderr
  return {'functions_and_classes':len(a),'unchanged_function_ast':len(a)-len(changed),'changed':changed,'checks':checks,'summary':summaries,'all_passed':all(checks.values())}
if __name__=='__main__':print(json.dumps(run(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve()),indent=2))
