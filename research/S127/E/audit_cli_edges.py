#!/usr/bin/env python3
"""Actual standalone CLI edge cases; strict stdout and bounded work."""
import argparse,copy,hashlib,json,os,subprocess,sys,tempfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--candidate',type=Path,default=Path(__file__).with_name('TLog_V3_6_4_Universel_Candidate.py'));a=p.parse_args()
r=json.loads(Path(__file__).with_name('example_uncertainty.json').read_text());u='uncertainty_contract'
env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1');checks={}
def chk(k,b):assert b,k;checks[k]=True
with tempfile.TemporaryDirectory() as tmp:
 d=Path(tmp); src=d/'candidate.py';src.write_bytes(a.candidate.read_bytes())
 def cli(t,valid=True):
  inp=d/'request.json';inp.write_text(json.dumps(t,allow_nan=False))
  proc=subprocess.run([sys.executable,str(src),'--inverse-catalog','--input',str(inp)],capture_output=True,env=env,cwd=d)
  if valid:
   assert proc.returncode==0,proc.stderr
   return json.loads(proc.stdout)
  return proc.returncode!=0 and not proc.stdout.strip()
 for key,bound in [('inverted',[2,1]),('overflow',['1e1001','1e1001']),('bool',[True,2]),('wrong_type',['1/3',2])]:
  t=copy.deepcopy(r);t['observations']['x']['bounds']=bound
  chk('CLI_refuses_'+key,cli(t,False))
 t=copy.deepcopy(r);t['catalog']['hypotheses'].append(copy.deepcopy(t['catalog']['hypotheses'][0]));chk('CLI_refuses_duplicate',cli(t,False))
 # Isolate a single known hypothesis for controlled exact margin witnesses.
 b=copy.deepcopy(r);b.pop('class_mc');b['catalog']['hypotheses']=b['catalog']['hypotheses'][:1];b[u]['prediction_metadata']={'A':b[u]['prediction_metadata']['A']}
 for key,obs,pr,contained in [('zero',[0,0],[0,0],True),('closed_touch',[1,2],[2,3],False),('subnormal',[5e-324,5e-324],[0,1e-323],True),('huge_decimal',['1e1000','1e1000'],['-1e1000','1e1000'],True),('exact_decimal_binary',['0.1','0.1'],[.1,.1],False)]:
  t=copy.deepcopy(b);t['observations']['x']['bounds']=obs;t['catalog']['hypotheses'][0]['predictions']['x']['bounds']=pr
  o=cli(t)['uncertainty']['views']['v'];chk('CLI_exact_'+key,('A' in o['robust_contained_ids'])==contained)
 t=copy.deepcopy(b);t['observations']={};o=cli(t)['uncertainty']['views']['v'];chk('CLI_missing_obs_retained',o['unresolved_possible_ids']==['A'])
 t=copy.deepcopy(b);t[u].update(available_at_exclusive=65,observation_metadata='PRIVATE_FUTURE');o=cli(t)
 chk('CLI_future_hidden',o['uncertainty']['status']=='FUTURE_DECLARATION_UNAVAILABLE' and 'PRIVATE_FUTURE' not in json.dumps(o))
 # Large opt-in budget handled as refusal rather than an exception.
 t=copy.deepcopy(b);c=t['coordinates'][0];ids=[f'x{i:03d}' for i in range(128)]
 t['coordinates']=[dict(c,id=i) for i in ids];t['views']=[dict(id='v',coordinates=ids,extends=[])]
 t['observations']={i:b['observations']['x'] for i in ids}
 t['catalog']['hypotheses']=[dict(id=f'h{j:03d}',labels={'q':'fixture'},predictions={i:b['catalog']['hypotheses'][0]['predictions']['x'] for i in ids}) for j in range(129)]
 t[u]['observation_metadata']={};t[u]['prediction_metadata']={}
 o=cli(t);chk('CLI_budget_refusal_retains_legacy',o['uncertainty']['status']=='REFUSED_UNCERTAINTY_WORK_BUDGET' and len(o['views']['v']['not_excluded_ids'])==129)
print(json.dumps({'checks':checks,'total':len(checks),'candidate_sha256':hashlib.sha256(a.candidate.read_bytes()).hexdigest(),'scope':'standalone CLI exact JSON or strict refusal'},sort_keys=True,indent=2))
