"""Independent S136-E CLI contract and numerical corner cases, no modifications."""
from pathlib import Path
import argparse,copy,hashlib,json,math,os,sys,subprocess,tempfile
import numpy as np
import importlib.util
P=Path(__file__).resolve().parents[2];parent=P.parent/'s134/root/publication/stage/research/S134/E/TLog_V3_6_7_Universel_Candidate.py'
ap=argparse.ArgumentParser();ap.add_argument('candidate',type=Path);ap.add_argument('output',type=Path);a=ap.parse_args()
candidate=a.candidate.resolve();assert hashlib.sha256(candidate.read_bytes()).hexdigest()=='0189a2c4f93efe2ed1ce68ec3e2c4509587d29de407d9815fea5dcf1e51c3001'
assert hashlib.sha256(parent.read_bytes()).hexdigest()=='37e1e3f994c8669755e35a45e5e4403d613b62eff2f39d0cc3f791f1be388e75'
spec=importlib.util.spec_from_file_location('s136_independent_candidate',candidate)
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
check=0;cases={}
def ck(b):
 global check
 assert b
 check+=1
seed=136117;n=64;ids=[f'id-{i:03}' for i in range(n)];rng=np.random.default_rng(seed)
X=rng.normal(size=(n,2));A=np.array([[2.,.5],[-.5,1.]])
G=np.array([[2.,.25],[.25,1.]])
b=np.array([.5,-.25]);Y=X@A.T+b
names=['a','y','c','z']
def side(roles,ids,rad):
 return dict(roles=roles,ids=ids,id_provenance='synthetic stable ID',frame_id='declared frame',coordinate_unit='m',error_radius=rad,error_provenance='fixture' if rad is not None else None)
def request(x=X,y=Y,right_ids=ids,scale=1.):
 coords=np.column_stack([x,y])
 mem=[dict(name=k,values=coords[:,i].tolist()+[{'beyond_cutoff':'ignored'}],axis=list(range(n))+['future'],available_at_exclusive=list(range(1,n+1))+['future'],axis_unit='s',axis_provenance='fixture clock',source='synth',group='fixture',value_unit='m',resolution=0.) for i,k in enumerate(names)]
 pair=dict(schema='tlog-h8-paired-geometry-v1',representation='unordered_same_id_raw_rows',question='same declared metric',left=side(names[:2],ids+['bad future'],.01),right=side(names[2:],right_ids+['different beyond prefix'],.02),metric=dict(mode='affine_transport',left_spd=G.tolist(),matrix=A.tolist(),offset=(b*scale).tolist(),unit='m',provenance='fixture'),max_points=27,seed=seed)
 refs=[dict(id='fractional',role='a',window='macro',representation='raw',field='TwoNN',R=1.5,provenance='synthetic local R',question='offset',physical_D=None),dict(id='high',role='a',window='macro',representation='raw',field='TwoNN',R=100.,provenance='fixture reference',question='outside ambient',physical_D=dict(value=4.25,provenance='external declaration only'))]
 return dict(schema='tlog-h8-multiflux-v1',axis=list(range(n))+['future'],axis_kind='time',axis_unit='s',axis_provenance='fixture clock',expected_step=1,group='fixture',order='ordered',backend='f3',cutoff=n,roles=dict(axis='a',target='y',controls=['c'],fluxes=['z']),windows=[dict(name='micro',start=32,stop=n),dict(name='macro',start=0,stop=n)],members=mem,observability=dict(schema='tlog-h8-observability-v1',metrology_alignment=dict(schema='tlog-h8-metrology-alignment-v1',available_at_exclusive=n,expected=dict(m=6,tau=2,theiler=2),reference_grid=True,paired_geometry=pair,conditional_references=refs)))
def met(q):return q['observability']['metrology_alignment']
def pair(q):return met(q)['paired_geometry']
def paired(o):return met(o)['paired_geometry']
def run(q,tag,code=candidate,fail=False):
 with tempfile.TemporaryDirectory() as d:
  rq=Path(d)/'request.json';rq.write_text(json.dumps(q,allow_nan=False))
  r=subprocess.run([sys.executable,str(code),'--h8','--input',str(rq)],capture_output=True,text=True,env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1'),timeout=90)
  if fail:
   ck(r.returncode==2 and 'Traceback' not in r.stderr);cases[tag]={'returncode':r.returncode};return None
  ck(r.returncode==0)
  z=json.loads(r.stdout,parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)));ck(isinstance(z,dict))
  cases[tag]={'returncode':r.returncode,'raw_sha256':hashlib.sha256(r.stdout.encode()).hexdigest()}
  return z
def normalized(z):
 if isinstance(z,list):return [normalized(x) for x in z]
 if isinstance(z,dict):return {k:normalized(v) for k,v in z.items() if k not in ('candidate','paired_geometry','conditional_references')}
 return z
q=request();v=run(q,'main');o=paired(v);ck(o['status']=='DESCRIPTIVE_PAIRED_GEOMETRY');ck(o['physical_qualification']=='NOT_ESTABLISHED' and not o['correspondence_verified']);ck(o['legacy_29_values_changed'] is False and o['no_automatic_whitening'] is True);ck(o['F3_declared_metric_equivalence'].startswith('NOT_ESTABLISHED'))
# Independent nearest interval and affine metric distances at exactly selected IDs.
for w in o['windows']:
 lo,hi=w['source_slice'];sel=sorted(range(lo,hi),key=lambda i:(hashlib.sha256(seed.to_bytes(8,'big')+b'\0'+ids[i].encode()).digest(),ids[i]))[:27]
 h=hashlib.sha256()
 for j in sel:
  vstr=ids[j].encode();h.update(len(vstr).to_bytes(4,'big'));h.update(vstr)
 ck(w['selected_id_digest_sha256']==h.hexdigest() and w['selected_ids_exported'] is False)
 ck(w['rows_selected']==27 and w['pair_count']==351 and w['rows_matched']==hi-lo and w['cap_applied'] is True);ck(w['distance_equality_certified'] is False)
 M=np.linalg.inv(A).T@G@np.linalg.inv(A)
 for nm,coords,metric,rad in [('left',X,G,.01),('right',Y,M,.02)]:
  dist=np.zeros((len(sel),len(sel)))
  for i,s in enumerate(sel):
   for j,t in enumerate(sel):
    d=coords[s]-coords[t];dist[i,j]=math.sqrt(d@metric@d)
  near=np.sort(dist+np.diag(np.full(len(sel),np.inf)),axis=1)[:,:2] if False else None
  np.fill_diagonal(dist,np.inf);r=np.sort(dist,axis=1)[:,:2];unres=int(np.count_nonzero(r[:,1]-r[:,0]<=4*rad))
  ck(w[nm+'_near_ties']['nearest_order_unresolved_under_declared_radius']==unres)
 ck(w['max_distance_absolute_difference']<1e-12 and w['max_declared_affine_point_residual_in_metric_unit']<1e-12 and w['nonoverlapping_pair_distance_intervals']==0)
refs=met(v)['conditional_references'];ck(refs['automatic_selection'] is False and refs['reference_4_unchanged'] is True)
for r in refs['comparisons']:
 ck(not r['physical_D_inferred'] and not r['D_d_link_verified']);ck(r['R']>0)
 if r['status']=='NUMERICAL_OFFSET_ONLY': ck(abs(r['offset_d_minus_R']-(r['d_observed']-r['R']))<1e-14)
 high=next(t for t in refs['comparisons'] if t['id']=='high')
 ck(high['status'] in ('REFERENCE_ABOVE_CONSTRUCTED_AMBIENT','UNKNOWN_OBSERVATION_SUPPORT') and high['offset_d_minus_R'] is None)
# Parent numerical outputs outside optional components identical.
q0=copy.deepcopy(q);del met(q0)['paired_geometry'];del met(q0)['conditional_references']
baseline=run(q0,'parent_legacy',parent);newbase=run(q0,'candidate_legacy')
ck(normalized(baseline)==normalized(newbase)==normalized(v))
# Stable ID selection across right row permutation within both relevant windows. No claim about legacy time order.
perm=np.r_[rng.permutation(32),rng.permutation(32)+32]
rel=request(X,Y[perm],[ids[i] for i in perm]);z=paired(run(rel,'row_permutation'));ck(z['windows']==o['windows'])
cross=np.arange(n);cross[0],cross[40]=cross[40],cross[0]
z=paired(run(request(X,Y[cross],[ids[i] for i in cross]),'window_mismatch'));ck(z['status']=='PARTIAL_PAIRED_GEOMETRY');ck(z['windows'][0]['status']=='REFUSED_DIFFERING_WINDOW_ID_SETS');ck(z['windows'][1]==o['windows'][1])
# Prefix-only parsing and future metadata refusal.
r=copy.deepcopy(q);pair(r)['right']['ids'][n]={'unknown_future_type':1}
ck(paired(run(r,'future_id_suffix'))==o)
r=copy.deepcopy(q);met(r)['available_at_exclusive']=n+1;met(r)['paired_geometry']={'malformed_future':True}
z=run(r,'future_declaration');ck(met(z)['status']=='FUTURE_DECLARATION_UNAVAILABLE' and 'paired_geometry' not in met(z))
r=copy.deepcopy(q);r['members'][2]['available_at_exclusive'][5]=n+1;r['members'][2]['values'][5]={'future':True};z=paired(run(r,'future_value'));ck(z['status']=='REFUSED_JOINT_SUPPORT')
# refusals without partial computations
for name,edit,want in [
 ('unknown_id',lambda t:pair(t)['left']['ids'].__setitem__(0,None),'UNKNOWN_OCCURRENCE_ID'),
 ('duplicate_id',lambda t:pair(t)['left']['ids'].__setitem__(0,ids[1]),'REFUSED_DUPLICATE_OCCURRENCE_ID'),
 ('different_ids',lambda t:pair(t)['right']['ids'].__setitem__(0,'other'),'REFUSED_DIFFERING_PREFIX_ID_SETS'),
 ('mixed_units',lambda t:pair(t)['right'].__setitem__('coordinate_unit','K'),'REFUSED_MIXED_OR_MISMATCHED_DECLARED_UNITS'),
 ('singular',lambda t:pair(t)['metric'].__setitem__('matrix',[[1,1],[1,1]]),'REFUSED_METRIC_SUPPORT'),
 ('indefinite',lambda t:pair(t)['metric'].__setitem__('left_spd',[[1,2],[2,1]]),'REFUSED_METRIC_SUPPORT'),
 ('illconditioned',lambda t:pair(t)['metric'].__setitem__('left_spd',[[1,0],[0,1e-7]]),'REFUSED_METRIC_SUPPORT')]:
 r=copy.deepcopy(q);edit(r);z=paired(run(r,name));ck(z['status']==want and z['windows']==[])
r=copy.deepcopy(q);pair(r)['left']['error_radius']=None;pair(r)['left']['error_provenance']=None
z=paired(run(r,'unknown_radius'));ck(all(w['left_near_ties']['nearest_order_unresolved_under_declared_radius'] is None and w['nonoverlapping_pair_distance_intervals'] is None and 'INDEPENDENT_DECLARED_METRIC_LENGTH_ERROR_RADIUS_ON_BOTH_SIDES' in w['needed_information'] for w in z['windows']))
for name,edit in [('negative_r',lambda r:met(r)['conditional_references'][0].__setitem__('R',-1)),('negative_D',lambda r:met(r)['conditional_references'][1]['physical_D'].__setitem__('value',0)),('malformed_prefix_id',lambda r:pair(r)['left']['ids'].__setitem__(0,123))]:
 r=copy.deepcopy(q);edit(r);run(r,name,fail=True)
# R1 regression and huge/small represented coordinates on direct projection; same point witness.
def direct_extreme(scale):
 x=np.random.default_rng(136).normal(size=(12,2))*scale;y=2*x
 names2=['a','b','c','d'];g={k:{'values':v.tolist()} for k,v in zip(names2,np.column_stack((x,y)).T)}
 ids2=list(map(str,range(12)));p=dict(schema='tlog-h8-paired-geometry-v1',representation='unordered_same_id_raw_rows',question='extreme',left=side(names2[:2],ids2,0.),right=side(names2[2:],ids2,0.),metric=dict(mode='affine_transport',left_spd=[[1,0],[0,1]],matrix=[[1,0],[0,1]],offset=[0,0],unit='m',provenance='fixture'),max_points=12,seed=136)
 report={'member_diagnostics':[{'name':k,'unit':'m'} for k in names2],'windows':[{'name':'macro','start':0,'stop':12}]}
 res=m._s136_paired_project(report,m._s136_paired_prepare(p,{'schema':'tlog-h8-multiflux-v1'},12),g);w=res['windows'][0]
 expected=max(math.hypot(*v) for v in x)
 ck(w['status']=='DESCRIPTIVE_NUMERICAL_DISTANCES');ck(math.isclose(w['max_declared_affine_point_residual_in_metric_unit'],expected,rel_tol=1e-14))
 ck(w['max_declared_affine_point_residual_in_metric_unit']>0 and w['max_distance_absolute_difference']>0)
 cases[f'direct_scale_{scale}']={'expected':expected,'actual':w['max_declared_affine_point_residual_in_metric_unit'],'scope':'direct projection; not a physical proof'}
for scl in (1e-180,1e180):direct_extreme(scl)
out={'checks':check,'candidate_sha256':hashlib.sha256(candidate.read_bytes()).hexdigest(),'cases':cases,'scope':'Actual --h8 CLI tests plus direct projection for extreme represented scales; legacy numeric output compared excluding only version label and opt-in additions. No physical judgment.'}
a.output.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print('checks',check,'cases',len(cases))
