import argparse,json,sys,subprocess,copy
from pathlib import Path
from campaign import load,center,CAT,Q,lab,write,worlds,SHA
def main():
 p=argparse.ArgumentParser();p.add_argument('--core',type=Path,required=True);p.add_argument('--rows',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();mod=load(a.core)
 rows=json.loads(a.rows.read_text());r=next(r for r in rows if r['scenario']=='nominal' and r['stop']=='question' and r['first'] and len(r['trace'][-1]['U'])>len(r['trace'][-1]['L'])>0 and len(r['trace'][-1]['U'])>1)
 t=r['trace'][-1];w=worlds(1210399,100)[r['group']];coords=t['coords'];ex={tuple(z) for z in t['exact']}
 ctr={'schema':'tlog-finite-inverse-certificate-v1','scope':'DECLARED_FINITE_RECTANGULAR_CATALOG_ONLY','provenance':'frozen simulated SCM','scope_description':'declared independent bounded observation errors'}
 ctr.update({x:True for x in mod._S120_REQUIRED_GUARANTEES})
 def pred(h,q):
  v=center(q,CAT[h]);rob=(h,q) in ex;rad=1 if rob else 3
  return {'status':'declared_bound','provenance':'simulated declared bound','bounds':[v-rad,v+rad],'fidelity':'robust_exact' if rob else 'fast_outer_envelope'}
 j={'schema':'tlog-finite-inverse-v1','cutoff_exclusive':128,'certificate_contract':ctr,'questions':list(Q),
  'coordinates':[{'id':q,'level':'micro' if q in ('axis','target') else 'prospective','scale':'declared','role':q if q in ('axis','target') else 'probe','field':None,'backend':'external','quantity_type':'synthetic scalar','unit':'arb','kind':'numeric','support':'frozen SCM; joint independent errors'} for q in coords],
  'observations':{q:{'status':'declared_bound','provenance':'synthetic acquisition','bounds':t['obs'][q],'available_at_exclusive':128,'resolution_declared':True,'independence_declared':False} for q in coords},
  'views':[{'id':'active','coordinates':coords[:],'extends':[]}],
  'catalog':{'id':'S121-C','provenance':'finite synthetic SCM','available_at_exclusive':0,'frozen_before_observation_declared':True,'hypotheses':[{'id':str(h),'labels':{q:lab(h,q) for q in Q},'predictions':{q:pred(h,q) for q in coords}} for h in CAT]},
  'mc':{'draws':4,'seed':w['seed']}}
 a.output.mkdir(parents=True,exist_ok=True)
 def call(name,obj):
  f=a.output/(name+'.json');write(f,obj)
  p=subprocess.run([sys.executable,str(a.core),'--inverse-catalog','--input',str(f)],check=True,capture_output=True,text=True)
  o=json.loads(p.stdout,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)));assert o==mod.finite_inverse_catalog(obj)
  write(a.output/(name+'_result.json'),o);return o
 out=call('early_question',j);v=out['views']['active'];assert set(v['fully_tested_compatible_ids'])==set(map(str,t['L'])) and set(v['not_excluded_ids'])==set(map(str,t['U']))
 assert v['questions'][r['question']]['conditional_certificate']['status']=='CONDITIONAL_UNIQUE_LABEL'
 assert v['status']=='ABSTAIN_INCOMPLETE_SUPPORT'
 blocked=copy.deepcopy(j);blocked['certificate_contract']['joint_cartesian_feasibility_declared']=False
 o=call('blocked_joint',blocked);assert all(x['conditional_certificate']['status']=='ABSTAIN_UNVALIDATED_DECLARATIONS' for x in o['views']['active']['questions'].values())
 future=copy.deepcopy(j);future['observations'][coords[-1]]['available_at_exclusive']=129;future['observations'][coords[-1]]['bounds']={'future':'not read'}
 o=call('future',future);assert not o['views']['active']['fully_tested_compatible_ids']
 write(a.output/'cli_summary.json',{'core_sha256':SHA,'group':r['group'],'question':r['question'],'L':t['L'],'U':t['U'],'question_answer':t['cert'][r['question']]['answer'],'global_status':v['status'],'blocked_joint':True,'future_no_exact_witness':True,'same_as_in_process':3})
if __name__=='__main__':main()
