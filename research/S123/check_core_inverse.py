import json,sys,subprocess,os,hashlib
from pathlib import Path
from inverse_frame import W,P,Q,observed,filter_obs,label
core=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False)
assert hashlib.sha256(core.read_bytes()).hexdigest()=="b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732"
cases=[('nominal',(1,0,0,1),'nominal',True),('bounded',(1,0,0,1),'bounded',True),('hidden_flip',(1,0,0,1),'hidden_flip',True),('incomplete',(1,0,0,1),'nominal',False)]
coords=['m1','red','m2','orient','ref','col']
fmt=lambda x:','.join(map(str,x)) if isinstance(x,tuple) else str(x)
summary=[]
for name,w,scenario,scope in cases:
 idx=W.index(w)
 obs={}
 for k in coords:
  v,e=observed(idx,k,scenario);obs[k]={'available_at_exclusive':1,'bounds':[v-e,v+e],'independence_declared':False,'provenance':'declared synthetic observation; exact copy red not independent','resolution_declared':True,'status':'declared_bound'}
 hs=[]
 for i,world in enumerate(W):
  hs.append({'id':str(i),'labels':{q:fmt(label(world,q)) for q in Q},'predictions':{k:{'bounds':[P[i][k],P[i][k]],'fidelity':'robust_exact','provenance':'finite point model','status':'declared_bound'} for k in coords}})
 views=[]; prev=[]
 for k in coords:
  views.append({'coordinates':[k],'extends':prev,'id':k});prev=[k]
 req={'schema':'tlog-finite-inverse-v1','cutoff_exclusive':1,'catalog':{'id':'S123-frame','available_at_exclusive':0,'frozen_before_observation_declared':True,'provenance':'finite signed frame point model','hypotheses':hs},'coordinates':[{'backend':'external','field':None,'id':k,'kind':'numeric','level':'frame','quantity_type':'coordinate','role':'probe','scale':'declared','support':'finite synthetic frame model','unit':'dimensionless'} for k in coords],'observations':obs,'questions':list(Q),'views':views,'certificate_contract':{'schema':'tlog-finite-inverse-certificate-v1','scope':'DECLARED_FINITE_RECTANGULAR_CATALOG_ONLY','scope_description':'exact model, actual validity conditional; hidden flip intentionally violates declaration','provenance':'declared frame model','exact_rectangular_predictions_declared':True,'finite_catalog_scope_complete_declared':scope,'joint_cartesian_feasibility_declared':True,'observation_bounds_valid_declared':True,'outer_envelopes_valid_declared':True},'mc':{'draws':3,'seed':12301}}
 ip=out/(name+'.json');op=out/(name+'_result.json')
 ip.write_text(json.dumps(req,sort_keys=True,separators=(',',':'))+'\n')
 subprocess.run([sys.executable,str(core),'--inverse-catalog','--input',str(ip),'--output',str(op)],check=True,stdout=subprocess.DEVNULL,env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'})
 d=json.loads(op.read_text());assert d['causal_inference']=='NOT_ESTABLISHED'
 U=tuple(range(len(W)));counts=0; per=[]
 for k in coords:
  v,e=observed(idx,k,scenario);U=filter_obs(U,k,v,e);view=d['views'][k]
  assert set(view['not_excluded_ids'])=={str(i) for i in U};counts+=1
  for q in Q:
   expected={fmt(label(W[i],q)) for i in U}
   got=view['questions'][q]['conditional_certificate']
   if scope:
    assert set(got['upper_labels'])==expected; counts+=1
    if len(expected)==1:
     assert got['answer']==next(iter(expected));counts+=1
   else:
    assert got['logical_certificate_enabled']==False;counts+=1
  per.append({'view':k,'retained':len(U),'true_retained':idx in U,'A_answer':view['questions']['A']['conditional_certificate']['answer']})
 summary.append({'case':name,'checks':counts,'views':per})
(out/'summary.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
print(summary)
