"""S136-E synthetic independent selection/metric/radius/reference and actual CLI audit."""
import argparse,copy,hashlib,json,math,subprocess,sys,tempfile,importlib.util
from pathlib import Path
from collections import Counter
from itertools import combinations
import numpy as np
PARENT='37e1e3f994c8669755e35a45e5e4403d613b62eff2f39d0cc3f791f1be388e75'
C=Counter()
def ck(k,v):assert bool(v),k;C[k]+=1
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(path,name):
 sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sys.modules[name]=m;sp.loader.exec_module(m);return m
def normalize(x):
 if isinstance(x,dict):return {k:normalize(v) for k,v in x.items() if k!='candidate'}
 if isinstance(x,list):return [normalize(v) for v in x]
 return x
def canonical(x):return json.loads(json.dumps(x,allow_nan=False))
def cli(path,req,file,ok=True):
 file.write_text(json.dumps(req,indent=2,allow_nan=False)+'\n')
 z=subprocess.run([sys.executable,str(path),'--h8','--input',str(file)],capture_output=True,text=True)
 ck('CLI_return',(z.returncode==0)==ok)
 if ok:return json.loads(z.stdout,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
 ck('CLI_refusal_no_partial_JSON',not z.stdout.strip())
def fixture(n=96,d=2,seed=136):
 rng=np.random.default_rng(seed);X=rng.normal(size=(n,d));A=np.eye(d)*1.7;A[0,-1]=.3;off=rng.normal(size=d)
 G=np.eye(d);G[0,0]=2;G[1,1]=.8;G[0,1]=G[1,0]=.1
 Y=X@A.T+off;names=[f'left{i}' for i in range(d)]+[f'right{i}' for i in range(d)]
 ids=[f'occ-private-{i:03d}' for i in range(n)]
 side=lambda roles,frame:{"roles":roles,"ids":ids.copy(),"id_provenance":"synthetic stable occurrence IDs",
        "frame_id":frame,"coordinate_unit":"m","error_radius":.01,"error_provenance":"fixture declared radius"}
 packet={"schema":"tlog-h8-paired-geometry-v1","representation":"unordered_same_id_raw_rows","question":"same geometry?",
         "left":side(names[:d],"fixture-left"),"right":side(names[d:],"fixture-right"),
         "metric":{"mode":"affine_transport","left_spd":G.tolist(),"matrix":A.tolist(),"offset":off.tolist(),"unit":"m","provenance":"fixture known affine"},
         "max_points":20,"seed":136}
 members=[{"name":name,"values":values.tolist(),"axis":list(range(n)),"axis_unit":"s","axis_provenance":"fixture clock","source":"fixture",
      "group":"fixture","value_unit":"m","available_at_exclusive":list(range(1,n+1))} for name,values in zip(names,np.column_stack((X,Y)).T)]
 req={"schema":"tlog-h8-multiflux-v1","axis":list(range(n)),"axis_kind":"time","axis_unit":"s","axis_provenance":"fixture clock",
      "expected_step":1,"group":"fixture","order":"ordered","backend":"f3","cutoff":n,
      "roles":{"axis":names[0],"target":names[1],"controls":[names[2]],"fluxes":names[3:]},
      "windows":[{"name":"micro","start":n//2,"stop":n},{"name":"macro","start":0,"stop":n}],"members":members}
 ref=[{"id":"local_"+w,"role":names[0],"window":w,"representation":"raw","field":"TwoNN","R":rv,
       "provenance":"fixture declared reference","question":"local offset at "+w,"physical_D":None if w=='micro' else {"value":3.5,"provenance":"external fixture (not inferred)"}}
      for w,rv in [('micro',2.5),('macro',3.25)]]
 req["observability"]={"schema":"tlog-h8-observability-v1","metrology_alignment":{
       "schema":"tlog-h8-metrology-alignment-v1","available_at_exclusive":n,
       "expected":{"m":None,"tau":None,"theiler":None},"reference_grid":True,
       "paired_geometry":packet,"conditional_references":ref}}
 return req,X,Y,G,A,off
def raw_parts(req):
 p=req["observability"]["metrology_alignment"]["paired_geometry"]
 members={m["name"]:m for m in req["members"]}
 report={"member_diagnostics":[{"name":n,"unit":r["value_unit"]} for n,r in members.items()],"windows":req["windows"]}
 return p,members,report
def independent_ids(ids,seed,cap):
 # Deterministic caller ID hashing, independent code, no coordinate access.
 ranks=[(hashlib.sha256(seed.to_bytes(8,'big')+bytes([0])+v.encode()).hexdigest(),v) for v in ids]
 s=[v for _,v in sorted(ranks)[:cap]]
 b=b''.join(len(v.encode()).to_bytes(4,'big')+v.encode() for v in s)
 return s,hashlib.sha256(b).hexdigest()
def quadratic_dist(X,G):
 # independent scalar quadratic form; no Cholesky or source distance helper.
 return np.array([math.sqrt(max(0.,float((X[i]-X[j])@G@(X[i]-X[j])))) for i,j in combinations(range(len(X)),2)])
def near_oracle(D,n,r):
 from scipy.spatial.distance import squareform
 s=np.sort(squareform(D)+np.diag(np.full(n,np.inf)),axis=1)
 return int(np.sum(s[:,0]+2*r>=np.maximum(0.,s[:,1]-2*r)))
def main():
 p=argparse.ArgumentParser();p.add_argument('--parent',type=Path,required=True);p.add_argument('--candidate',type=Path,required=True)
 p.add_argument('--out',type=Path,required=True);p.add_argument('--examples',type=Path,required=True);a=p.parse_args()
 ck('parent_sha',sha(a.parent)==PARENT);old=load(a.parent,'old136');new=load(a.candidate,'new136')
 ck('registry',old.h8_registry()==new.h8_registry() and old.V25_BATTERY_NAMES==new.V25_BATTERY_NAMES)
 results=[]
 for d in (2,3,4):
  for n in (48,96,512):
   req,X,Y,G,A,off=fixture(n,d,seed=136+d+n);p,members,rep=raw_parts(req)
   prepared=new._s136_paired_prepare(p,req,n);z=new._s136_paired_project(rep,prepared,members)
   B=np.linalg.inv(A);GY=B.T@G@B
   ck('metric_scope',not z['legacy_29_values_changed'] and z['physical_qualification']=='NOT_ESTABLISHED' and not z['correspondence_verified'])
   for w,row in zip(req['windows'],z['windows']):
    lo,hi=w['start'],w['stop'];ids,digest=independent_ids(p['left']['ids'][lo:hi],p['seed'],p['max_points'])
    ck('selection_digest',digest==row['selected_id_digest_sha256'])
    ck('selection_counts',len(ids)==row['rows_selected'] and hi-lo==row['rows_matched'] and row['pair_count']==len(ids)*(len(ids)-1)//2)
    idx=[p['left']['ids'].index(v) for v in ids]
    dx=quadratic_dist(X[idx],G);dy=quadratic_dist(Y[idx],GY)
    ck('metric_distance_oracle',abs(np.max(abs(dx-dy))-row['max_distance_absolute_difference'])<2e-12)
    ck('affine_residual',row['max_declared_affine_point_residual_in_metric_unit']<1e-12)
    for side,dist in [('left',dx),('right',dy)]:
     ck('radius_nearest_oracle',near_oracle(dist,len(ids),.01)==row[side+'_near_ties']['nearest_order_unresolved_under_declared_radius'])
    ck('interval_oracle',int(np.sum(abs(dx-dy)>.04))==row['nonoverlapping_pair_distance_intervals'])
    ck('no_id_export',all(v not in json.dumps(z) for v in ids))
   # Permute each group of right coordinates+IDs within nested window blocks;
   # same selected points and output digest despite ordering change.
   rng=np.random.default_rng(137+n+d);k=n//2;perm=np.r_[rng.permutation(k),k+rng.permutation(n-k)]
   qq=copy.deepcopy(req);pp,mm,rr=raw_parts(qq);pp["right"]["ids"]=[pp["right"]["ids"][i] for i in perm]
   for name in pp["right"]["roles"]:mm[name]["values"]=[mm[name]["values"][i] for i in perm]
   zp=new._s136_paired_project(rr,new._s136_paired_prepare(pp,qq,n),mm)
   ck('reordered_ID_exact',zp==z)
   results.append({'d':d,'n':n,'max_diff':max(w['max_distance_absolute_difference'] for w in z['windows'])})
 # Refusals at actual paired projection boundary.
 req,X,Y,G,A,off=fixture();p,m,rep=raw_parts(req);n=req['cutoff']
 def variant(edit,status,window=None):
  req1=copy.deepcopy(req);q,mm,rr=raw_parts(req1);edit(q,mm,rr)
  z=new._s136_paired_project(rr,new._s136_paired_prepare(q,req1,n),mm)
  got=z['status'] if window is None else z['windows'][window]['status']
  ck('named_refusal_or_partial',got==status)
  return z
 variant(lambda p,m,r:p['left']['ids'].__setitem__(0,None),'UNKNOWN_OCCURRENCE_ID')
 variant(lambda p,m,r:p['left']['ids'].__setitem__(0,p['left']['ids'][1]),'REFUSED_DUPLICATE_OCCURRENCE_ID')
 variant(lambda p,m,r:p['right']['ids'].__setitem__(0,'other'),'REFUSED_DIFFERING_PREFIX_ID_SETS')
 variant(lambda p,m,r:p['right']['ids'].__setitem__(slice(None),list(reversed(p['right']['ids']))),'REFUSED_DIFFERING_WINDOW_ID_SETS',0)
 variant(lambda p,m,r:p['right'].__setitem__('coordinate_unit','other'),'REFUSED_MIXED_OR_MISMATCHED_DECLARED_UNITS')
 variant(lambda p,m,r:p['metric'].__setitem__('left_spd',[[1,0],[.5,1]]),'REFUSED_METRIC_SUPPORT')
 variant(lambda p,m,r:p['metric'].__setitem__('left_spd',[[1,0],[0,-1]]),'REFUSED_METRIC_SUPPORT')
 variant(lambda p,m,r:p['metric'].__setitem__('matrix',[[1,0],[1,0]]),'REFUSED_METRIC_SUPPORT')
 variant(lambda p,m,r:p['metric'].__setitem__('matrix',[[1,0],[0,1e-7]]),'REFUSED_METRIC_SUPPORT')
 variant(lambda p,m,r:m['left0'].__setitem__('resolution',1e6),'NO_QUALIFIED_PAIRED_GEOMETRY')
 variant(lambda p,m,r:m['left0'].__setitem__('values',[v+1e12 for v in m['left0']['values']]),'NO_QUALIFIED_PAIRED_GEOMETRY')
 z=variant(lambda p,m,r:(p['left'].__setitem__('error_radius',None),p['left'].__setitem__('error_provenance',None)),'DESCRIPTIVE_PAIRED_GEOMETRY')
 ck('unknown_error_no_interval',all(w['nonoverlapping_pair_distance_intervals'] is None and w['left_near_ties']['nearest_order_unresolved_under_declared_radius'] is None for w in z['windows']))
 # Direct SPD pair: deliberately different metric; no F3 substitution.
 def spd(q,m,r):
  q['metric']={'mode':'declared_spd_pair','left_spd':[[1,0],[0,1]],'right_spd':[[10,0],[0,10]],'unit':'m','provenance':'fixture discrepancy'}
 z=variant(spd,'DESCRIPTIVE_PAIRED_GEOMETRY');ck('metric_discrepancy_detected',all(w['nonoverlapping_pair_distance_intervals']>0 and 'max_declared_affine_point_residual_in_metric_unit' not in w for w in z['windows']))
 # Exact coordinate duplicates with distinct IDs are not deduplicated.
 def dup(q,m,r):
  q['max_points']=96
  for name in q['left']['roles']+q['right']['roles']:m[name]['values'][1]=m[name]['values'][0]
 z=variant(dup,'DESCRIPTIVE_PAIRED_GEOMETRY')
 ck('duplicates_preserved',z['windows'][1]['left_zero_distance_pairs']>=1 and z['windows'][1]['rows_selected']==96)
 # Independent post-audit R1 regression: tiny/large represented affine
 # discrepancy must not collapse through squared Euclidean norm.
 for scale in (1e-180,1e180):
  req1=copy.deepcopy(req);q,mm,rr=raw_parts(req1)
  q['metric'].update(left_spd=[[1,0],[0,1]],matrix=[[1,0],[0,1]],offset=[0,0])
  q['max_points']=96
  tx=X*scale;ty=2*tx
  for key,col in zip(q['left']['roles']+q['right']['roles'],np.column_stack((tx,ty)).T):mm[key]['values']=col.tolist()
  z=new._s136_paired_project(rr,new._s136_paired_prepare(q,req1,n),mm)
  w=z['windows'][1];want=max(math.hypot(*row) for row in tx)
  ck('stable_extreme_residual',w['status']=='DESCRIPTIVE_NUMERICAL_DISTANCES' and math.isclose(w['max_declared_affine_point_residual_in_metric_unit'],want,rel_tol=1e-14))
  ck('extreme_residual_nonzero',w['max_declared_affine_point_residual_in_metric_unit']>0)
 # Refuse malformed packet scalar types and IDs (rather than silently repair).
 for bad in (lambda p:p['right']['ids'].__setitem__(0,True),lambda p:p['metric'].__setitem__('left_spd',[[True,0],[0,1]]),lambda p:p.__setitem__('seed',True),
             lambda p:p['left'].__setitem__('error_radius',-1),lambda p:p['right'].__setitem__('roles',p['left']['roles'])):
  q=copy.deepcopy(p);bad(q)
  try:new._s136_paired_prepare(q,req,n)
  except ValueError:ck('malformed_refused',True)
  else:ck('malformed_refused',False)
 # Actual mono/multi H8 and historical metrology output exact outside additions.
 legacy=copy.deepcopy(req);l=legacy['observability']['metrology_alignment'];l.pop('paired_geometry');l.pop('conditional_references')
 before=old.h8_analyze(legacy);zz=new.h8_analyze(req);stripped=copy.deepcopy(zz);sl=stripped['observability']['metrology_alignment'];sl.pop('paired_geometry');cr=sl.pop('conditional_references')
 ck('H8_legacy_active_exact',normalize(before)==normalize(stripped))
 ck('H8_legacy_inactive_exact',normalize(old.h8_analyze(legacy))==normalize(new.h8_analyze(legacy)))
 for row in cr['comparisons']:
  if row['offset_d_minus_R'] is not None:ck('fractional_offset',row['offset_d_minus_R']==row['d_observed']-row['R'])
  ck('external_D_distinct',not row['physical_D_inferred'] and not row['D_d_link_verified'])
 ck('unknown_D',cr['comparisons'][0]['external_physical_D_declared'] is None and cr['comparisons'][1]['external_physical_D_declared']['value']==3.5)
 # Legacy support refusal propagates, without parsing unavailable suffix.
 fut=copy.deepcopy(req);fut['axis'].append('future')
 fp,mm,_=raw_parts(fut)
 for side in ('left','right'):fp[side]['ids'].append({'future':True})
 for item in mm.values():
  for k in ('values','axis','available_at_exclusive'):item[k].append('future')
 ck('strict_prefix',zz==new.h8_analyze(fut))
 fu=copy.deepcopy(req);fu['members'][0]['available_at_exclusive'][0]=97;fu['members'][0]['values'][0]='future'
 u=new.h8_analyze(fu)['observability']['metrology_alignment']
 ck('future_support_refused',u['paired_geometry']['status']=='REFUSED_JOINT_SUPPORT')
 fo=copy.deepcopy(req);fo['observability']['metrology_alignment'].update(available_at_exclusive=97,paired_geometry='future')
 ck('future_spec_not_decoded',new.h8_analyze(fo)['observability']['metrology_alignment']['status']=='FUTURE_DECLARATION_UNAVAILABLE')
 # Standalone actual CLI; all JSON strict, exact in-process parity.
 a.examples.mkdir(parents=True,exist_ok=True)
 z=cli(a.candidate,req,a.examples/'paired_request.json');ck('CLI_exact',z==canonical(zz))
 (a.examples/'paired_result.json').write_text(json.dumps(z,indent=2,allow_nan=False)+'\n')
 bad=copy.deepcopy(req);bad['observability']['metrology_alignment']['conditional_references'][0]['R']=True
 cli(a.candidate,bad,a.examples/'invalid_reference.json',False)
 # Mono local reference without any metric proposal allowed.
 mono={"schema":"tlog-h8-v1","axis":list(range(n)),"values":X[:,0].tolist(),"axis_kind":"time","axis_unit":"s",
      "value_unit":"m","order":"ordered","expected_step":1,"clock_provenance":"fixture","backend":"f3","source":"fixture","cutoff":n,
      "windows":[{"name":"macro","start":0,"stop":n}]}
 ref={"id":"external-ref","role":"signal","window":"macro","representation":"raw","field":"TwoNN","R":3.5,
      "question":"local dimension","provenance":"declared fixture","physical_D":None}
 mono["observability"]={"schema":"tlog-h8-observability-v1","metrology_alignment":{"schema":"tlog-h8-metrology-alignment-v1",
      "available_at_exclusive":n,"expected":{"m":None,"tau":None,"theiler":None},"conditional_references":[ref,dict(ref,id='above',R=100),dict(ref,id='missing',representation='trend')]}}
 z=new.h8_analyze(mono);r0=z['observability']['metrology_alignment']['conditional_references']['comparisons']
 ck('no_best_R',not z['observability']['metrology_alignment']['conditional_references']['automatic_selection'])
 ck('missing_representation_known',r0[2]['status']=='UNKNOWN_OBSERVATION_SUPPORT')
 ck('reference_above_or_unavailable',r0[1]['status'] in ('REFERENCE_ABOVE_CONSTRUCTED_AMBIENT','UNKNOWN_OBSERVATION_SUPPORT') and r0[1]['offset_d_minus_R'] is None)
 m0=copy.deepcopy(mono);m0['observability']['metrology_alignment'].pop('conditional_references')
 p0=copy.deepcopy(z);p0['observability']['metrology_alignment'].pop('conditional_references')
 ck('mono_legacy_parity',normalize(old.h8_analyze(m0))==normalize(p0))
 zcli=cli(a.candidate,mono,a.examples/'references_request.json');ck('mono_CLI_exact',zcli==canonical(z))
 (a.examples/'references_result.json').write_text(json.dumps(zcli,indent=2,allow_nan=False)+'\n')
 a.out.write_text(json.dumps({'assertions':sum(C.values()),'counts':dict(C),'parent':sha(a.parent),'candidate':sha(a.candidate),
    'paired_synthetic_cases':results,'scope':'software qualification only, no physical metric/dimension certification or new estimator'},sort_keys=True,indent=2,allow_nan=False)+'\n')
 print(sum(C.values()),"checks")
if __name__=="__main__":main()
