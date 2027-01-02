"""Independent S134 opt-in API audit against the frozen V366 source."""
import argparse,copy,hashlib,importlib.util,json,sys,subprocess,tempfile
from collections import Counter
from pathlib import Path
import numpy as np
COUNTS=Counter()
PARENT='6f022d1f9b4152a7476b99f6595702e4814e49656b646dfe536c37bd0e2827ca'
def ck(k,x):
 assert bool(x),k
 COUNTS[k]+=1
def load(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def no_version(x,parent,candidate):
 if isinstance(x,list):return [no_version(z,parent,candidate) for z in x]
 if isinstance(x,dict):return {k:no_version(v,parent,candidate) for k,v in x.items()}
 return parent if x==candidate else x
def main():
 p=argparse.ArgumentParser();p.add_argument('parent',type=Path);p.add_argument('candidate',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
 ck('parent_hash',sha(a.parent)==PARENT)
 old=load(a.parent,'old134');new=load(a.candidate,'new134')
 ck('registry_parity',old.V25_BATTERY_NAMES==new.V25_BATTERY_NAMES and len(new.V25_BATTERY_NAMES)==29)
 rng=np.random.default_rng(134073)
 # Across support, a cap is distinguished from a declared expectation and all 29 stay exact.
 for n in (48,96,160):
  x=rng.normal(size=n)
  for tau in (1,2,12):
   od=old.s57_qualified_battery(x,backend='f3',m_embed=8,tau_override=tau)
   nd=new.s57_qualified_battery(x,backend='f3',m_embed=8,tau_override=tau)
   ck('qualified_battery_exact',nd['fields']==od['fields'])
   f=new._s134_metrology_fields(nd['fields'],'f3',{'m':8,'tau':tau,'theiler':4},8,tau)
   for name in f:
    ck('value_retained',f[name]['value']==nd['fields'][name]['value'])
    ck('non_equivalence',f[name]['cross_backend_estimand_equivalence']=='NOT_ESTABLISHED')
   for name in ('CorrelationD2','InformationD1','TwoNN','GraphDimension','MFA_Dim'):
    ck('declared_m_cap_6',f[name]['requested_m_above_algorithmic_cap'] is True and f[name]['algorithmic_m_cap_or_target']==6)
   for name in ('LevinaBickel','PCAIntrinsic95','LocalPCA'):
    ck('declared_m_cap_8',f[name]['algorithmic_m_cap_or_target']==8 and f[name]['requested_m_above_algorithmic_cap'] is False)
   for name in ('GraphDimension','MFA_Dim','PCAIntrinsic95','LocalPCA','SpectralBeta'):
    ck('not_theiler_path',f[name]['theiler_effective_original_slots'] is None)
   grid=new._s134_reference_grid(f)
   for key,g in grid.items():
    ck('grid_ten',len(g)==10 and [i['R'] for i in g]==list(range(1,11)))
    d=f[key]['value'];ambient=(f[key]['embedding_dimension_check'] or {}).get('ambient_dimension')
    for z in g:
     if z['offset_d_minus_R'] is not None:
      ck('grid_offset',z['offset_d_minus_R']==d-z['R'] and z['R']<=ambient)
     if ambient is not None and z['R']>ambient:ck('grid_above_support',z['offset_d_minus_R'] is None)
 # Actual H8 APIs: common clock, one raw probe and joint cloud. No change without opt-in.
 n=96;axis=list(range(n));x=rng.normal(size=n);y=.35*x+rng.normal(size=n);z=x*x+.1*rng.normal(size=n)
 req={'schema':'tlog-h8-multiflux-v1','axis':axis,'axis_kind':'time','axis_unit':'s','axis_provenance':'synthetic clock','expected_step':1,'group':'test','order':'ordered','backend':'f3','cutoff':n,'roles':{'axis':'a','target':'y','controls':['c'],'fluxes':['z']},'windows':[{'name':'micro','start':48,'stop':n},{'name':'macro','start':0,'stop':n}],'members':[{'name':name,'values':v.tolist(),'axis':axis.copy(),'axis_unit':'s','axis_provenance':'synthetic clock','source':'test','group':'test','value_unit':'V','available_at_exclusive':list(range(1,n+1))} for name,v in [('a',x),('y',y),('c',y.copy()),('z',z)]]}
 spec={'schema':'tlog-h8-metrology-alignment-v1','available_at_exclusive':n,'expected':{'m':8,'tau':2,'theiler':7},'f3_probe':{'role':'z','m_embed':8,'tau_override':2},'reference_grid':True,'joint_cloud':{'roles':['y','z'],'representation':'unordered_simultaneous_raw_rows','metric':'column_standardized_euclidean','max_points':40,'seed':23,'k':8}}
 def call(r,s=spec):return new.h8_analyze({**r,'observability':{'schema':'tlog-h8-observability-v1','metrology_alignment':s}})
 o=old.h8_analyze(req);p=new.h8_analyze(req)
 ck('legacy_multiflux_exact',o==no_version(p,old.VERSION,new.VERSION))
 out=call(req);a1=out['observability']['metrology_alignment']
 ck('no_legacy_mutation',p=={k:v for k,v in out.items() if k!='observability'})
 ck('prefix_declared_not_phys',a1['physical_qualification']=='NOT_ESTABLISHED' and a1['parameter_override_performed_on_legacy'] is False)
 for w in a1['f3_probe']['windows']:
  l,r=w['source_slice'];actual=old.s57_qualified_battery(z[l:r],backend='f3',m_embed=8,tau_override=2,order='ordered_time',dt=1,clock_provenance='synthetic clock')
  ck('probe_all29_same',w['all29']==actual['fields'])
 for w in a1['joint_cloud']['windows']:
  l,r=w['source_slice'];oracle=new.s80_f3_cloud_detail(np.c_[y[l:r],z[l:r]],order='unordered',max_points=40,seed=23,k=8,theiler=0)
  ck('joint_equals_declared_cloud',w['geometry']==oracle and w['coordinate_count_not_physical_D']==2)
 # Joint support refusal and later metadata invisible.
 rr=copy.deepcopy(req);rr['members'][1]['value_unit']='mV'
 ck('joint_unit_refused',call(rr)['observability']['metrology_alignment']['joint_cloud']['status']=='REFUSED_MIXED_DECLARED_UNITS')
 rr=copy.deepcopy(req);rr['members'][-1]['values']=(np.linspace(0,.001,n)).tolist();rr['members'][-1]['resolution']=.1
 j=call(rr)['observability']['metrology_alignment']['joint_cloud']
 ck('below_resolution_joint_refused',j['status']=='NO_AVAILABLE_JOINT_GEOMETRY' and all(w['geometry'] is None for w in j['windows']))
 rr=copy.deepcopy(req);rr['members'][-1]['available_at_exclusive'][2]=n+1
 j=call(rr)['observability']['metrology_alignment']['joint_cloud'];ck('future_role_refused',j['status']=='REFUSED_JOINT_SUPPORT')
 rr=copy.deepcopy(req);rr['members'][-1]['values'][3]=None
 j=call(rr)['observability']['metrology_alignment']['joint_cloud'];ck('missing_role_refused',j['status']=='REFUSED_JOINT_SUPPORT')
 future=call(req,{'schema':spec['schema'],'available_at_exclusive':n+1,'expected':'not decoded'})
 ck('future_metadata_not_decoded',future['observability']['metrology_alignment']['status']=='FUTURE_DECLARATION_UNAVAILABLE')
 # CLI strict JSON parse in same entry point as user and legacy field parity.
 with tempfile.TemporaryDirectory() as t:
  pp=Path(t)/'data.csv';pp.write_text('value\n'+'\n'.join(str(v) for v in z)+'\n')
  args=['--qualified-battery','--input',str(pp),'--column','value','--backend','f3','--m-embed','8','--tau-override','2']
  rr=subprocess.run([sys.executable,str(Path(sys.argv[2]).resolve()),*args,'--metrology-alignment'],capture_output=True,text=True,check=True)
  cli=json.loads(rr.stdout)
  ck('cli_alignment_available',len(cli['fields'])==29 and 'metrology_alignment' in cli and cli['metrology_alignment']['TwoNN']['requested_m_above_algorithmic_cap'])
  # existing exact scalar fields under old CLI, if candidate version metadata differs.
  rr0=subprocess.run([sys.executable,str(Path(sys.argv[1]).resolve()),*args],capture_output=True,text=True,check=True)
  ck('cli_legacy_fields_same',cli['fields']==json.loads(rr0.stdout)['fields'])
 result={'candidate_sha':sha(Path(sys.argv[2])),'checks':dict(COUNTS),'assertions':sum(COUNTS.values()),'scope':'software only; synthetic; no physical or causal proof'}
 a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
