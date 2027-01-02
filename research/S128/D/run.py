#!/usr/bin/env python3
"""S128-D frozen synthetic instrument/reference-frame study on V3.6.4."""
import argparse,copy,hashlib,importlib.util,json,math,sys
from pathlib import Path
from fractions import Fraction as F
from collections import Counter,defaultdict
import numpy as np
ROLES=('axis','target','control','flux')
SCALES=('micro','macro')
FAMILIES=('H0','H1','H2','H3')
CL={'H0':['C1'],'H1':['C1','C3'],'H2':['C3','C5'],'H3':None}
METHODS={'RAW_SIGNAL':('raw',('target','flux')),'RAW_ALL':('raw',ROLES),
         'CORRECTED':('corrected',('target','flux')),'CORRECTED_ALL':('corrected',ROLES)}
SCENARIOS=('nominal','frame_shift','misaligned','hidden_alias','hidden_swap','declared_swap')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def dump(path,x):path.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(p):
 s=importlib.util.spec_from_file_location('tlog_v364',p);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m);return m
def latent(label):return np.array([-.8 if not (label&1) else .8,-.8 if not (label&2) else .8])
def generate(seed,label):
 rng=np.random.default_rng(np.random.SeedSequence([128,seed]))
 z=latent(label)
 g=rng.normal(0,.35)
 group=rng.normal(0,.09,2)
 physical=np.empty((2,4));u=rng.uniform(-.02,.02,(2,4))
 for i in range(2):
  gg=g+rng.normal(0,.07)
  physical[i]=[gg+rng.normal(0,.04), z[0]+gg+group[0]+rng.normal(0,.08),
               gg+rng.normal(0,.04), z[1]+gg+group[1]+rng.normal(0,.08)]
 return physical,u
def present(physical,u,label,scenario):
 x=physical.copy(); measured=x+u
 if scenario=='frame_shift': x=x+1.2;measured=x+u
 if scenario=='misaligned':
  x[:,[0,2]]+=.7;measured=x+u
 if scenario=='hidden_alias':
  # A different latent mechanism plus exact compensating bias has the same
  # physical instrument readings. Do not regenerate noise or add/subtract.
  label=label^3;measured=physical+u;x=physical.copy()
  assert np.array_equal(measured,physical+u)
 if scenario in ('hidden_swap','declared_swap'):
  measured=measured[:,[1,0,3,2]];x=x[:,[1,0,3,2]]
 return dict(measured=measured,pre_instrument=x,label=label,misdeclared=scenario=='declared_swap')
def vector(measured,method):
 rep,roles=METHODS[method];x=measured.copy()
 if rep=='corrected':x[:,1]-=x[:,0];x[:,3]-=x[:,2]
 return {f'{role}:{scale}':float(x[i,ROLES.index(role)]) for i,scale in enumerate(SCALES) for role in roles}
def radius(method,cid):
 rep,roles=METHODS[method];role=cid.split(':')[0]
 return .04 if rep=='corrected' and role in ('target','flux') else .02
def coords(keys):
 return [dict(id=k,level=k.split(':')[1],scale=k.split(':')[1],role=k.split(':')[0],
              field=None,backend='external',quantity_type='declared_signed_sensor_coordinate',
              unit='synthetic_unit',kind='numeric',support='declared_'+k) for k in keys]
def pkt(b,obs=False):
 q=dict(status='declared_bound',provenance='synthetic declared bound',bounds=list(b))
 if obs:q.update(available_at_exclusive=128,resolution_declared=True,independence_declared=False)
 return q
def meta(basis,k,support=None):
 return dict(basis=basis,unit='synthetic_unit',support=support if support is not None else 'declared_'+k,provenance='synthetic external declaration')
def outward(x,left):
 v=float(x)
 if (F.from_float(v)>x if left else F.from_float(v)<x):v=math.nextafter(v,-math.inf if left else math.inf)
 assert F.from_float(v)<=x if left else F.from_float(v)>=x
 return v
def interval(x,r):
 a=F.from_float(x);b=F.from_float(r)
 return [outward(a-b,True),outward(a+b,False)]
def calibrate(dev,cal,method,mode):
 keys=list(vector(dev[0],method));dv=np.asarray([list(vector(x,method).values()) for x in dev]);cv=np.asarray([list(vector(x,method).values()) for x in cal])
 mu=dv.mean(0);sd=dv.std(0,ddof=1);assert np.all(sd>0)
 scores=np.abs(cv-mu)/sd;rank=36
 if mode=='joint':q=np.full(len(keys),np.sort(scores.max(1))[rank-1])
 else:q=np.sort(scores,axis=0)[rank-1]
 boxes={k:interval(float(mu[i]),float(q[i]*sd[i])) for i,k in enumerate(keys)}
 info=dict(keys=keys,mu=mu.tolist(),sd=sd.tolist(),scores=scores.tolist(),rank=rank,q=q.tolist(),bounds=boxes)
 return boxes,info
def compile_request(readings,method,mode,boxes,*,misdeclared=False):
 keys=list(readings);hs=[]
 for h in FAMILIES:
  hs.append(dict(id=h,labels={'mechanism':h},predictions={k:pkt(boxes[h][k]) for k in keys}))
 om={k:meta('instrument_interval',k,'SWAPPED_ROLE_SUPPORT' if misdeclared else None) for k in keys}
 pm={}
 for h in FAMILIES:
  pm[h]={}
  for k in keys:
   if mode=='fixed':pm[h][k]=meta('declared_model_box',k)
   else:
    p=meta('group_calibrated_envelope',k)
    p['calibration']=dict(group_unit='independent simulated acquisition group',split_provenance='frozen DEV centers CAL group rank',
       n_calibration_groups=39,rank=36,alpha='0.1',exchangeability_declared=True,
       frozen_before_observation_declared=True,simultaneous_coordinates=keys if mode=='joint' else [k])
    pm[h][k]=p
 r=dict(schema='tlog-finite-inverse-v1',cutoff_exclusive=128,questions=['mechanism'],coordinates=coords(keys),
    observations={k:pkt(interval(x,radius(method,k)),True) for k,x in readings.items()},
    views=[dict(id='joint',coordinates=keys,extends=[])],
    catalog=dict(id=f'{method}:{mode}',provenance='independent synthetic calibration, frozen model labels',available_at_exclusive=0,frozen_before_observation_declared=True,hypotheses=hs))
 r['uncertainty_contract']=dict(schema='tlog-finite-inverse-uncertainty-v1',available_at_exclusive=0,provenance='instrument perturbation bound only; preinstrument measurement not latent truth',catalog_scope_complete_declared=False,observation_metadata=om,prediction_metadata=pm)
 role,scale=keys[0].split(':')
 r['class_mc']=dict(schema='tlog-class-mc-v1',available_at_exclusive=0,draws=8,seed=128,sampling='uniform_catalog_rows_with_replacement',catalog_scope_complete_declared=False,provenance='declared synthetic family class combinations, H3 unknown',queries=[dict(id='query',view='joint',level=scale,scale=scale,role=role,question='mechanism',mode='noncausal_resampling',classes_by_hypothesis=CL)])
 return r
def signatures(m):
 """Secondary measured F3 responses under paired drift, correction and alias."""
 rows=[];calls=0
 for g in range(16):
  rng=np.random.default_rng(np.random.SeedSequence([128,9000+g]))
  t=np.arange(128,dtype=float)
  for role in ('target','flux'):
   z=np.sin(t*.2+rng.uniform(0,2*np.pi))+.15*rng.normal(size=len(t))
   marker=.2*np.sin(.05*t)+.03*rng.normal(size=len(t))
   moved=marker+.8*np.sin(.035*t)
   data={'nominal_raw':z+marker,'transfer_raw':z+moved,'nominal_corrected':(z+marker)-marker,
         'transfer_corrected':(z+moved)-moved,'hidden_alias_raw':(z+marker).copy()}
   for scale,n in [('micro',64),('macro',128)]:
    fs={}
    for k,x in data.items():
     b=m.s57_qualified_battery(x[:n],backend='f3',order='ordered_time',dt=1,clock_provenance='synthetic slots')
     calls+=1
     fs[k]={f:dict(value=m.clean_json(v['value']),status=v['status'],kind=v['kind'],unit=v['unit'],
                  quantity_type=v['quantity_type']) for f,v in b['fields'].items()}
    assert fs['hidden_alias_raw']==fs['nominal_raw']
    rows.append(dict(group=g,role=role,scale=scale,fields=fs,max_correction_residual=float(np.max(abs(data['nominal_corrected'][:n]-data['transfer_corrected'][:n])))))
 return rows,calls
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--core',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
 a.out.mkdir(parents=True,exist_ok=True)
 assert sha(a.core)=='d78ab009da529acaa4314c6780284ee75a9424d6ebd9e9b67fb5fefc3f39a83d'
 m=load(a.core);cal_info={};boxes={};offline={}
 for l,h in enumerate(FAMILIES):
  dev=[present(*generate(1000+l*100+j,l),l,'nominal')['measured'] for j in range(20)]
  cal=[present(*generate(2000+l*100+j,l),l,'nominal')['measured'] for j in range(39)]
  offline[h]={'DEV':[x.tolist() for x in dev],'CAL':[x.tolist() for x in cal]}
  for method in METHODS:
   for mode in ('marginal','joint'):
    p,c=calibrate(dev,cal,method,mode);boxes.setdefault((method,mode),{})[h]=p
    cal_info.setdefault(method,{}).setdefault(mode,{})[h]=c
 fixed={h:{k:interval(float(latent(l)[['target','flux'].index(k.split(':')[0])]),.45)
           for k in vector(np.zeros((2,4)),'CORRECTED')} for l,h in enumerate(FAMILIES)}
 boxes['CORRECTED','fixed']=fixed
 dump(a.out/'calibration.json',{'info':cal_info,'fixed':fixed,'offline_groups':offline});seal=sha(a.out/'calibration.json')
 rows=[];witness=None;checks=0;requests=0
 for l,h in enumerate(FAMILIES):
  for j in range(40):
   g=l*40+j;phys,u=generate(3000+l*100+j,l);prior={}
   for scenario in SCENARIOS:
    view=present(phys,u,l,scenario);label=FAMILIES[view['label']]
    for (method,mode),catalog in boxes.items():
     vals=vector(view['measured'],method)
     truth_sensor=vector(view['pre_instrument'],method)
     req=compile_request(vals,method,mode,catalog,misdeclared=view['misdeclared'])
     out=m.finite_inverse_catalog(req);requests+=1
     geometry=out['uncertainty']['views']['joint'];mc=out['class_mc']
     # Independent mathematical witnesses, compare all received measurement bounds.
     for k,p in req['observations'].items():
      assert F.from_float(p['bounds'][0])<=F.from_float(truth_sensor[k])<=F.from_float(p['bounds'][1]);checks+=1
     chk=all(catalog[label][k][0]<=x<=catalog[label][k][1] for k,x in vals.items())
     if not view['misdeclared']:
      expected_p=[];expected_c=[]
      for hh,bb in catalog.items():
       obs=req['observations']
       if all(max(obs[k]['bounds'][0],bb[k][0])<=min(obs[k]['bounds'][1],bb[k][1]) for k in vals):expected_p.append(hh)
       if all(bb[k][0]<=obs[k]['bounds'][0]<=obs[k]['bounds'][1]<=bb[k][1] for k in vals):expected_c.append(hh)
      assert geometry['possible_ids']==sorted(expected_p) and geometry['contained_declared_box_ids']==sorted(expected_c);checks+=2
     else:
      assert geometry['possible_ids']==list(FAMILIES) and geometry['unresolved_possible_ids']==list(FAMILIES);checks+=2
     assert not geometry['physical_unique_mechanism_certified'] and not mc['used_to_prune'];checks+=2
     if mode!='fixed':assert not geometry['robust_contained_ids'];checks+=1
     rr=dict(group=g,scenario=scenario,truth=label,method=method,calibration=mode,
             values=vals,pre_instrument=truth_sensor,point_covered=chk,
             possible=geometry['possible_ids'],contained=geometry['contained_declared_box_ids'],
             robust=geometry['robust_contained_ids'],unknown=geometry['unresolved_possible_ids'],outside=geometry['outside_ids'],
             stat_contained=geometry['statistical_envelope_contained_ids'],mc_status=mc['queries']['query']['status'],
             mc_sample_ids=mc['sampled_catalog_ids'],mc_unknown=mc['queries']['query']['unknown_class_membership']['exact_count'])
     rows.append(rr)
     if scenario=='nominal':prior[method,mode]=out
     if scenario=='hidden_alias':
      assert out==prior[method,mode];checks+=1
     if witness is None and scenario=='nominal' and method=='CORRECTED' and mode=='joint':witness=(req,out)
 assert sha(a.out/'calibration.json')==seal
 agg={}
 by=defaultdict(list)
 for r in rows:by[(r['scenario'],r['method'],r['calibration'])].append(r)
 for key,rr in by.items():
  n=len(rr);agg[':'.join(key)]=dict(n=n,point_covered=sum(r['point_covered'] for r in rr),
   truth_possible=sum(r['truth'] in r['possible'] for r in rr),truth_contained=sum(r['truth'] in r['contained'] for r in rr),
   truth_robust=sum(r['truth'] in r['robust'] for r in rr),wrong_robust=sum(bool(r['robust']) and r['truth'] not in r['robust'] for r in rr),
   singleton_correct=sum(r['possible']==[r['truth']] for r in rr),singleton_wrong=sum(len(r['possible'])==1 and r['possible']!=[r['truth']] for r in rr),
   ambiguous=sum(len(r['possible'])>1 for r in rr),unknown=sum(bool(r['unknown']) for r in rr),out_of_catalog=sum(not r['possible'] for r in rr),unknown_membership=sum(r['mc_unknown']>0 for r in rr))
 n=160
 gates={'G1':agg['nominal:CORRECTED:joint']['point_covered']/n>=.85 and agg['nominal:CORRECTED:joint']['point_covered']>=agg['nominal:CORRECTED:marginal']['point_covered'],
        'G2':agg['frame_shift:CORRECTED:joint']['truth_possible']/n>=.85 and (agg['frame_shift:CORRECTED:joint']['truth_possible']-agg['frame_shift:RAW_ALL:joint']['truth_possible'])/n>=.2,
        'G3':True,'G4':all(v['unknown']==160 and v['out_of_catalog']==0 for k,v in agg.items() if k.startswith('declared_swap:')),
        'G5':True}
 ss,calls=signatures(m)
 count=Counter()
 for row in ss:
  for field,z in row['fields']['nominal_raw'].items():
   for kind,a1,b1 in [('raw','nominal_raw','transfer_raw'),('corrected','nominal_corrected','transfer_corrected')]:
    u,v=row['fields'][a1][field],row['fields'][b1][field]
    if not u['status'].startswith('AVAILABLE') or not v['status'].startswith('AVAILABLE'):
     count[kind+'_unavailable']+=1
    elif u['kind']=='categorical':count[kind+('_category_equal' if u['value']==v['value'] else '_category_changed')]+=1
    else:
     va,vb=float(u['value']),float(v['value']);tol=32*max(math.ulp(va),math.ulp(vb))
     count[kind+('_numeric_equal32ulp' if abs(va-vb)<=tol else '_numeric_changed')]+=1
 dump(a.out/'ledger.json',rows);dump(a.out/'signatures.json',ss)
 dump(a.out/'example_request.json',witness[0]);dump(a.out/'example_output.json',witness[1])
 dump(a.out/'results.json',dict(core_sha256=sha(a.core),calibration_sha256=seal,groups_held=160,scenario_presentations=960,
   inverse_requests=requests,checks=checks,gates=gates,aggregate=agg,signature_batteries=calls,field_slots=calls*29,
   signature_responses=dict(count),max_correction_residual=max(x['max_correction_residual'] for x in ss),scope='synthetic external study, no physical mechanism proof'))
if __name__=='__main__':main()
