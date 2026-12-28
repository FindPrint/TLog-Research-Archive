"""Independent audit of one candidate and exact baseline; synthetic inputs only."""
from pathlib import Path
import ast, argparse, hashlib, json, os, sys, subprocess, tempfile
import numpy as np
from common_audit import sha,write
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--candidate',type=Path,default=ROOT/'D'/'TLog_V3_2_7_Universel_Candidate.py');a=p.parse_args()
baseline=ROOT/'root'/'TLog_V3_2_6_Universel_Candidate.py'; cand=a.candidate.resolve()
def constants(f):
    a=ast.parse(f.read_text()); return {v.id:n.value.value for n in a.body if isinstance(n,ast.Assign) and isinstance(n.value,ast.Constant) for v in n.targets if isinstance(v,ast.Name)}
def functions(f):
    return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(f.read_text()).body if isinstance(n,ast.FunctionDef)}
c0,c1=map(constants,[baseline,cand]);assert c1['S81_PARENT_SHA256']==sha(baseline.read_bytes())
assert c0['THEORY_ORIGINAL']==c1['THEORY_ORIGINAL'] and c0['THEORY_V24']==c1['THEORY_V24']
f0,f1=map(functions,[baseline,cand]);changed=[k for k in sorted(f0.keys()&f1.keys()) if f0[k]!=f1[k]]
# Check AST scientific functions unchanged; enumerate all edits explicitly in report.
changed_scientific=[k for k in changed if not any(x in k for x in ('cli','main','manifest','capabilities'))]
result={'candidate_sha256':sha(cand.read_bytes()),'parent_sha256':sha(baseline.read_bytes()),'theories_identical':True,'functions_changed':changed,'functions_added':sorted(f1.keys()-f0.keys()),'functions_removed':sorted(f0.keys()-f1.keys()),'changed_scientific_filter':changed_scientific}
with tempfile.TemporaryDirectory() as name:
    d=Path(name); c=d/'candidate.py'; c.write_bytes(cand.read_bytes()); b=d/'baseline.py'; b.write_bytes(baseline.read_bytes())
    rng=np.random.default_rng(329811)
    raw='ix,val,other\n'+''.join(f'{i},{x:.17g},{y:.17g}\n' for i,(x,y) in enumerate(rng.normal(size=(128,2))))
    data=d/'data.csv';data.write_text(raw)
    cloud=d/'cloud.csv';cloud.write_text('x,y\n'+''.join(f'{x:.17g},{y:.17g}\n' for x,y in rng.normal(size=(500,2))))
    broken=d/'bad.csv';broken.write_text('x,y\n"123,456\n')
    def run(f,args,rc=0,jsonout=True):
      v=subprocess.run([sys.executable,str(f),*args],cwd=d,capture_output=True,text=True,timeout=100,env={**os.environ,'OPENBLAS_NUM_THREADS':'1'})
      assert v.returncode==rc,(args,v.returncode,v.stderr[-500:])
      if jsonout:
        return json.loads(v.stdout,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
      assert 'Traceback (' not in v.stderr,(args,v.stderr)
      return v
    verified=run(c,['--verify'])
    assert all(verified[k] for k in ('registry_verified','sections_verified','theory_verified','extensions_static_verified')) and verified['full_source_seal']['verified']
    tests=['--input','data.csv','--column','val','--axis-kind','index','--qualify']
    q=run(c,[*tests,'--audit-output','audit_last.json']);q0=run(c,['--audit-output','audit_first.json',*tests]);assert q==q0
    assert (d/'audit_first.json').read_bytes()==(d/'audit_last.json').read_bytes()
    run(c,['--f3','absent.csv','--json'],2,False)
    run(c,['--f3','bad.csv','--json'],2,False)
    q3=run(c,['--audit-output=audit_equal.json',*tests]);assert q3==q
    run(c,['--s80-f3-cloud','--input','bad.csv','--columns','x,y','--order','unordered'],2,False)
    qb=run(b,['--qualified-battery','--input','data.csv','--column','val','--order','unordered','--backend','f3'])
    qc=run(c,['--qualified-battery','--input','data.csv','--column','val','--order','unordered','--backend','f3'])
    def strip(v):
        if isinstance(v,dict):return {k:strip(x) for k,x in v.items() if k not in ('version','monolith_sha256','distribution','parent_sha256') }
        if isinstance(v,list):return [strip(x) for x in v]
        return v
    assert strip(qb)==strip(qc)
    ca=run(c,['--s80-f3-cloud','--input','cloud.csv','--columns','x,y','--order','unordered'])
    cb=run(b,['--s80-f3-cloud','--input','cloud.csv','--columns','x,y','--order','unordered'])
    assert strip(ca)==strip(cb)
    os.link(data,d/'alias.csv'); run(c,['--f3','data.csv','--targets','val','--fast','--n-null','2','--report','alias.csv'],2,False)
    assert data.read_text()==raw and (d/'alias.csv').read_text()==raw
    run(c,['--f3','data.csv','--targets','val','--fast','--n-null','2','--report','out.html','--json'])
    assert f"TLog {c1['VERSION']} (F3)" in (d/'out.html').read_text()
    result.update(verify='PASS',audit_argument_position='exact JSON and sidecar',f3_missing='refused with no traceback',cloud_bad='refused with no traceback',battery_parity='PASS',cloud_parity='PASS',report_hardlink='refused; input intact',html_title='current version',checks=11)
write(ROOT/'review'/'CANDIDATE_AUDIT.json',result);print(json.dumps(result,indent=2))
