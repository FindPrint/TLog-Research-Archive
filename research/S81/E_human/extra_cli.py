"""Run the human guide's multi-axis/loupe examples and measure output shape."""
import json,pathlib,subprocess,sys,tempfile
import numpy as np
p=pathlib.Path(sys.argv[1]).resolve()
out=pathlib.Path(sys.argv[2])
with tempfile.TemporaryDirectory() as td:
 d=pathlib.Path(td);x=np.random.default_rng(8181).normal(size=(128,2));f=d/'example.csv';np.savetxt(f,np.column_stack([np.arange(len(x)),x]),delimiter=',',header='t,x,y',comments='')
 routes={
  'multiaxis':['--multiaxis','--input',f,'--columns','x,y','--exchangeability','undeclared','--n-null','0','--no-derived'],
  'loupe':['--loupe','--input',f,'--columns','x,y','--split','64','--widths','32,48','--timestamp-column','t','--timestamp-unit','s','--null-family','none','--refs','2,4,8'],
 }
 result={}
 for name,args in routes.items():
  a=subprocess.run([sys.executable,str(p),*map(str,args)],capture_output=True,text=True,timeout=180)
  status={'returncode':a.returncode,'stderr':a.stderr[:1000],'stdout_bytes':len(a.stdout.encode())}
  try:
   def reject(v): raise ValueError(v)
   j=json.loads(a.stdout,parse_constant=reject);status['strict_json']=True;status['keys']=list(j);status['status']=j.get('status')
   status['panel_keys']={k:list(v) for k,v in j.items() if isinstance(v,dict)}
  except Exception as e:status['strict_json']=False;status['parse_error']=str(e)
  result[name]=status
  print(name,status,flush=True)
 out.write_text(json.dumps(result,indent=2)+'\n')
