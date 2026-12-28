"""Real CLI checks on artificial fixtures in a directory containing one engine only."""
import hashlib,json,os, pathlib,subprocess,sys,tempfile
from pathlib import Path
import numpy as np

def run(src):
  with tempfile.TemporaryDirectory() as td:
    d=Path(td); m=d/src.name; m.write_bytes(src.read_bytes()); old=m.read_bytes()
    rng=np.random.default_rng(81004); x=rng.normal(size=(96,2));
    (d/'series.csv').write_text('time,x,y\n'+''.join(f'{j/10:.1f},{a:.16g},{b:.16g}\n' for j,(a,b) in enumerate(x)))
    (d/'malformed.csv').write_text('x,y\n"broken,2\n')
    (d/'gap.csv').write_text('time,x\n0,1\n1,\n2,3\n3,4\n')
    np.save(d/'cloud.npy',rng.normal(size=(421,4))); a=np.load(d/'cloud.npy'); np.save(d/'reverse.npy',a[::-1]); np.save(d/'big.npy',np.arange(2**53,2**53+100,dtype=np.int64))
    (d/'prefix.json').write_text(json.dumps({'values':x[:,0].tolist()+['unused'],'cutoff':96,'order':'ordered_time','backend':'f3'}))
    result={}; payloads={}
    def probe(name,args,expect=0,strict_json=True):
      p=subprocess.run([sys.executable,str(m),*args],cwd=d,capture_output=True,text=True,env={**os.environ,'OPENBLAS_NUM_THREADS':'1'},timeout=180)
      try: data=json.loads(p.stdout,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
      except ValueError: data=None
      result[name]={'rc':p.returncode,'expected_rc':expect,'stdout_json':data is not None,'pass':p.returncode==expect and ((not strict_json) or data is not None),'stderr':p.stderr[-800:]}
      if data is not None: payloads[name]=data
      return data
    probe('verify',['--verify']); probe('doctor',['--doctor']); probe('capabilities',['--capabilities']); probe('version',['--version'],strict_json=False)
    qargs=['--input','series.csv','--column','x','--axis-kind','time','--axis-column','time','--axis-unit','s','--clock-provenance','simulation','--expected-step','0.1','--column-units','{"x":"V"}','--qualify']
    probe('qualified_time',qargs); probe('qualified_index',['--input','series.csv','--column','x','--axis-kind','index','--qualify'])
    probe('audit_first',['--audit-output','audit.json',*qargs]); probe('audit_last',[*qargs,'--audit-output','audit2.json']); probe('audit_first_equals',['--audit-output=audit3.json',*qargs]); probe('seed_first_equals',['--seed=2',*qargs])
    probe('gap_refusal',['--input','gap.csv','--column','x','--qualify'],2)
    probe('result_alias',[*qargs,'--output','series.csv'],2,False)
    os.link(d/'series.csv',d/'alias.csv'); probe('hardlink_alias',[*qargs,'--output','alias.csv'],2,False)
    probe('unordered_battery',['--qualified-battery','--input','series.csv','--column','x','--order','unordered','--backend','f3'])
    probe('prospective',['--prospective','--input','prefix.json'])
    cargs=['--columns','x1,x2,x3,x4','--order','unordered']; probe('cloud',['--s80-f3-cloud','--input','cloud.npy',*cargs]); probe('cloud_reverse',['--s80-f3-cloud','--input','reverse.npy',*cargs]); probe('lossy_integer',['--s80-f3-cloud','--input','big.npy','--columns','x1','--order','unordered'],2,False); probe('bad_theiler',['--s80-f3-cloud','--input','cloud.npy',*cargs,'--theiler','2'],2,False)
    probe('f3_missing',['--f3','missing.csv','--json'],2,False); probe('cloud_malformed',['--s80-f3-cloud','--input','malformed.csv','--columns','x,y','--order','unordered'],2,False)
    probe('f3',['--f3','series.csv','--targets','x,y','--fast','--n-null','3','--json']); probe('f3_alias',['--blackbox','series.csv','--targets','x,y','--fast','--n-null','3','--json'])
    result['source_unchanged']={'pass':m.read_bytes()==old}; result['input_unchanged']={'pass':(d/'series.csv').read_bytes()==(d/'alias.csv').read_bytes() and (d/'series.csv').read_text().startswith('time,x,y\n')}
    result['cloud_permutation_exact']={'pass':payloads.get('cloud')==payloads.get('cloud_reverse') and 'cloud' in payloads}
    result['f3_alias_exact']={'pass':payloads.get('f3')==payloads.get('f3_alias') and 'f3' in payloads}
    for name in ('qualified_time','unordered_battery','prospective','cloud'):
      if name in payloads: result[name]['details']=payloads[name]
    return result
if __name__=='__main__':
  print(json.dumps(run(Path(sys.argv[1]).resolve()),ensure_ascii=False,indent=2,allow_nan=False))
