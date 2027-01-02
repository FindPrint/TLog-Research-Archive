"""Root CLI audit: additive scope, exact inactive parity, source sections preserved."""
from pathlib import Path
import subprocess,sys,json,hashlib,copy,tempfile
P=Path(__file__).resolve().parent.parent.parent
old=P.parent/'s130/E/public/TLog_V3_6_5_Universel_Candidate.py'
new=P/'E/public/TLog_V3_6_6_Universel_Candidate.py'
N=0
def ck(x):
 global N
 assert x
 N+=1
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def cli(p,route,req=None):
 command=[sys.executable,str(p),route]
 if req is None:return json.loads(subprocess.check_output(command,text=True))
 with tempfile.NamedTemporaryFile('w',suffix='.json',dir='/tmp') as f:
  json.dump(req,f);f.flush()
  v=subprocess.run(command+['--input',f.name],capture_output=True,text=True)
  ck(v.returncode==0)
  return json.loads(v.stdout,parse_constant=lambda s:(_ for _ in ()).throw(ValueError(s)))
def changes(a,b,path=()):
 if isinstance(a,dict) and isinstance(b,dict):
  for k in sorted(set(a)|set(b)):
   if k not in a:yield 'added',path+(k,)
   elif k not in b:yield 'removed',path+(k,)
   else:yield from changes(a[k],b[k],path+(k,))
 elif isinstance(a,list) and isinstance(b,list):
  if len(a)!=len(b):yield 'length',path
  else:
   for n,(x,y) in enumerate(zip(a,b)):yield from changes(x,y,path+(str(n),))
 elif a!=b:yield 'different',path
ck(sha(old)=='a5dcc2ec8caac7b99e383d6e70b168e8bbde14208114178bf6bfe500ca612ce4')
ck(sha(new)=='6f022d1f9b4152a7476b99f6595702e4814e49656b646dfe536c37bd0e2827ca')
v=cli(new,'--verify');ck(v['theory_verified'] and v['sections_verified'] and v['registry_verified']);ck(v['parent_sha256']==sha(old))
r=json.loads((P/'E/public/examples/inverse_request.json').read_text())
old_r=cli(old,'--inverse-catalog',r);new_r=cli(new,'--inverse-catalog',r)
ch=list(changes(old_r,new_r))
for kind,p in ch:
 ck(kind=='added');ck(p[0]=='decision_scope_alignment' or (p[0] in ('mc_diagnostic','class_mc','acquisition_diagnostic') and p[-1]=='scope_alignment'))
align=new_r['decision_scope_alignment'];ck(align['legacy_decisions_changed'] is False and not align['decision_certified'])
for vid,o in old_r['views'].items():
 a=align['views'][vid];u=new_r['uncertainty']['views'][vid];l=set(o['not_excluded_ids']);s=set(u['possible_ids'])
 ck(a['legacy_only_ids']==sorted(l-s));ck(a['uncertainty_only_ids']==sorted(s-l))
 if l!=s:ck(a['status']=='DECLARED_SCOPE_CONFLICT')
 for c in new_r['acquisition_diagnostic']['views'][vid].get('candidates',[]):
  t=c['scope_alignment'];ck(t['uncertainty_contract_applied'] is False and t['conditioning_set']=='legacy_not_excluded_ids')
  ck(t['uncertainty_observation_evaluated_in_current_view']==(vid in t['uncertainty_observation_source_views']))
r.pop('uncertainty_contract')
ck(cli(old,'--inverse-catalog',r)==cli(new,'--inverse-catalog',r))
print(json.dumps({'assertions':N,'added_keys':len(ch),'active_view_status':{k:x['status'] for k,x in align['views'].items()},'scope':'Independent strict JSON CLI, old fields exactly preserved, inactive parity, version/registry verification.'},indent=2))
