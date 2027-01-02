"""Independent CLI wiring/alias fixture with all 29 fields per level; not inference evidence."""
import argparse,hashlib,json,gzip,sys,subprocess,copy,math
from pathlib import Path
H=Path(__file__).resolve().parent
def dump(path,x):path.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def main():
 p=argparse.ArgumentParser();p.add_argument('--candidate',type=Path,default=H/'../E/TLog_V3_6_0_Universel_Candidate.py');p.add_argument('--measurements',type=Path,default=H/'../B/measurements.json.gz');p.add_argument('--out',type=Path,default=H);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
 c=a.candidate.resolve();sys.path.insert(0,str(c.parent));import TLog_V3_6_0_Universel_Candidate as core
 r=json.loads(gzip.decompress(a.measurements.read_bytes()))[0]
 names=tuple(core.V25_BATTERY_NAMES);assert len(names)==29
 arms=('PHYS','FILTER','TRANSPORT','SHAM');qs=['mechanism','physical_slowing','instrument_filter','transport_shift']
 coords=[];obs={};hyps={arm:{'id':arm,'labels':dict(mechanism=arm,physical_slowing='yes' if arm=='PHYS' else 'no',instrument_filter='yes' if arm=='FILTER' else 'no',transport_shift='yes' if arm=='TRANSPORT' else 'no'),'predictions':{}} for arm in arms}
 views=[];checks=0
 def packet(v,k,ob=False,at=100):
  ok=(k=='categorical' and isinstance(v,str)) or (k=='numeric' and type(v) in (int,float) and math.isfinite(v))
  p={'status':'declared_bound' if ok else 'not_established','provenance':'synthetic fixture S117-B known arm, not independent evidence'}
  if ok:p['categories' if k=='categorical' else 'bounds']=[v] if k=='categorical' else [v,v]
  if ob:p.update(available_at_exclusive=at,resolution_declared=True,independence_declared=False)
  return p
 def add(cid,l,scale,role,field,backend,qt,unit,kind,values,at=100):
  coords.append(dict(id=cid,level=l,scale=scale,role=role,field=field,backend=backend,quantity_type=qt,unit=unit,kind=kind,support='paired synthetic prototype fixture'))
  for arm in arms:hyps[arm]['predictions'][cid]=packet(values[arm],kind)
  obs[cid]=packet(values['PHYS'],kind,True,at)
 for n,level in [(128,'micro'),(256,'meso'),(512,'macro')]:
  ids=[]
  for f in names:
   typed=core.s57_typed_field_contract(f,'f3');k='categorical' if f=='SpectralRegime' else 'numeric';cid=f'{level}:flux_A:{f}'
   vals={arm:r['scales'][str(n)]['end'][arm]['A']['fields'][f]['v'] for arm in arms}
   add(cid,level,str(n),'flux',f,'f3',typed['quantity_type'],typed['unit'],k,vals);ids.append(cid)
  # no extra coordinate to treat a raw target as observed before cutoff
  parents=[] if level=='micro' else ['micro' if level=='meso' else 'meso']
  views.append(dict(id=level,coordinates=ids,extends=parents))
 add('axis:cadence','macro','512','axis',None,'external','declared_sampling_interval','s','numeric',{arm:.125 for arm in arms})
 add('control:B_slope','macro','512','control',None,'external','log_homogeneous_return_slope','per_s','numeric',{arm:r['scales']['512']['end'][arm]['B']['desc']['slope_t'] for arm in arms})
 add('control:C_independent','macro','512','control',None,'external','log_independent_probe_slope','per_s','numeric',{arm:r['scales']['512']['end'][arm]['C']['desc']['slope_t'] for arm in arms},200)
 add('target:W_width','macro','512','target',None,'external','log_width_intercept','log_declared_scale','numeric',{arm:r['scales']['512']['end'][arm]['W']['desc']['intercept'] for arm in arms},200)
 views.extend([dict(id='roles_before',coordinates=['axis:cadence','control:B_slope'],extends=['macro']),dict(id='roles_after',coordinates=['control:C_independent','target:W_width'],extends=['roles_before']),dict(id='independent_probes',coordinates=['axis:cadence','control:C_independent','target:W_width'],extends=[])])
 request=dict(schema='tlog-finite-inverse-v1',cutoff_exclusive=100,catalog=dict(id='S117_REPLAY_TOY',provenance='same synthetic group predictions used solely to verify wiring',available_at_exclusive=0,frozen_before_observation_declared=False,hypotheses=list(hyps.values())),questions=qs,coordinates=coords,observations=obs,views=views,mc={'draws':1,'seed':117},acquisition_candidates=['control:C_independent','target:W_width'])
 summary={'scope':'SOFTWARE_FIXTURE_ONLY_SAME_SYNTHETIC_GROUP','candidate_sha256':hashlib.sha256(c.read_bytes()).hexdigest(),'coordinate_count':len(coords),'historical_fields_per_level':29,'questions':qs,'checks':0,'cutoffs':{}}
 for t in (100,200):
  req=copy.deepcopy(request);req['cutoff_exclusive']=t;fn=a.out/f'inverse_roles_{t}.json';dump(fn,req)
  cmd=[sys.executable,str(c),'--inverse-catalog','--input',str(fn.resolve())]
  cp=subprocess.run(cmd,capture_output=True,check=True);out=json.loads(cp.stdout)
  assert out['physical_qualification']=='NOT_ESTABLISHED' and out['causal_inference']=='NOT_ESTABLISHED' and out['posterior_probability'] is None;checks+=3
  assert out['mc_diagnostic']['used_to_prune'] is False;checks+=1
  o={v['id']:v['observation'] for v in out['coordinates']}
  if t==100:assert o['control:C_independent']['status']=='FUTURE_UNAVAILABLE' and o['target:W_width']['status']=='FUTURE_UNAVAILABLE' and o['target:W_width']['bound'] is None;checks+=3
  vs=out['views'];assert {'PHYS','FILTER'}<=set(vs['macro']['not_excluded_ids']);checks+=1
  assert vs['roles_after']['not_excluded_ids']==(['FILTER','PHYS'] if t==100 else ['PHYS']);checks+=1
  if t==200:assert vs['independent_probes']['not_excluded_ids']==['PHYS'];checks+=1
  for v in vs.values():assert 'PHYS' in v['not_excluded_ids'];checks+=1
  summary['cutoffs'][str(t)]={k:dict(status=v['status'],compatible=v['not_excluded_ids'],questions={q:x['labels'] for q,x in v['questions'].items()}) for k,v in vs.items()}
 summary['checks']=checks;dump(a.out/'inverse_roles_audit.json',summary);print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
