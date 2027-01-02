import argparse,copy,hashlib,json,subprocess,sys
from pathlib import Path
from campaign import CAT,QUESTIONS,center,qualified_prediction,obs,worlds,run,INITIAL,MENU,write
SHA='4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a'
def invoke(core,route,file):
 p=subprocess.run([sys.executable,str(core),route,'--input',str(file)],check=True,capture_output=True,text=True)
 return json.loads(p.stdout,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def main():
 p=argparse.ArgumentParser();p.add_argument('--core',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 assert hashlib.sha256(a.core.read_bytes()).hexdigest()==SHA
 a.output.mkdir(parents=True,exist_ok=True)
 w=next(z for z in worlds(1200301,64) if z['scenario']=='nominal' and len(run(z,'fixed',960,True)['initial']['U'])>1)
 r=run(w,'fixed',960,True)
 # Whole initial and a prospectively available complement; independent declared input.
 roles={'axis':'axis','target':'target','control':'control','flux':'flux'}
 j={'schema':'tlog-finite-inverse-v1','cutoff_exclusive':128,'catalog':{'id':'S120-C','provenance':'synthetic finite catalog','available_at_exclusive':0,'frozen_before_observation_declared':True,'hypotheses':[]},
 'questions':list(QUESTIONS),'coordinates':[],'observations':{},'views':[],'acquisition_candidates':list(MENU),'mc':{'draws':5,'seed':12012}}
 for q in INITIAL+MENU:
  j['coordinates'].append({'backend':'external','field':None,'id':q,'kind':'numeric','level':'declared','quantity_type':'synthetic scalar','role':roles.get(q,'probe'),'scale':'declared',
    'support':'synthetic separate from H8','unit':'arb'})
 for h,c in CAT.items():
  j['catalog']['hypotheses'].append({'id':str(h),'labels':dict(zip(QUESTIONS,map(str,c))),'predictions':{q:{'bounds':[center(q,c)-1,center(q,c)+1],'provenance':'analytic model','status':'declared_bound'} for q in INITIAL+MENU if qualified_prediction(q,h)}})
 for q in INITIAL:
  o=obs(w,q);v=o['value']
  j['observations'][q]={'available_at_exclusive':128,'bounds':[v-1,v+1],'status':'declared_bound','provenance':'synthetic','resolution_declared':True,'independence_declared':False}
 j['observations']['complement']={'available_at_exclusive':129,'bounds':{'future':'no read'},'status':'declared_bound','provenance':'future','resolution_declared':True,'independence_declared':True}
 j['views']=[{'id':'initial','coordinates':list(INITIAL),'extends':[]},{'id':'future','coordinates':['complement'],'extends':['initial']}]
 f=a.output/'catalog.json';write(f,j);o=invoke(a.core,'--inverse-catalog',f)
 assert o==invoke(a.core,'--inverse-catalog',f)
 assert set(o['views']['initial']['not_excluded_ids'])==set(map(str,r['initial']['U']))
 assert set(o['views']['initial']['fully_tested_compatible_ids'])==set(map(str,r['initial']['L']))
 assert set(o['views']['future']['not_excluded_ids'])==set(o['views']['initial']['not_excluded_ids'])
 assert not o['views']['future']['fully_tested_compatible_ids']
 write(a.output/'catalog_result.json',o)
 import math
 n=128;axis=list(range(n));h=CAT[w['truth']];members=[]
 for i,nm in enumerate(('ax','y','c','f')):
  x=[math.sin(t/(i+4))+0.23*math.cos(t/(i+1.3)) for t in axis]
  members.append({'name':nm,'values':x,'axis':axis,'axis_unit':'s','axis_provenance':'synthetic','source':'synthetic','group':'g','value_unit':'arb','available_at_exclusive':list(range(1,n+1))})
 req={'schema':'tlog-h8-multiflux-v1','axis':axis,'axis_kind':'time','axis_unit':'s','axis_provenance':'synthetic','group':'g','expected_step':1,
 'order':'ordered','backend':'f3','cutoff':n,'roles':{'axis':'ax','target':'y','controls':['c'],'fluxes':['f']},
 'windows':[{'name':'micro','start':64,'stop':128},{'name':'meso','start':32,'stop':128},{'name':'macro','start':0,'stop':128}],'members':members,
 'observability':{'schema':'tlog-h8-observability-v1','inverse_catalog':j}}
 f=a.output/'h8.json';write(f,req);base=invoke(a.core,'--h8',f)
 assert base==invoke(a.core,'--h8',f);assert base['observability']['inverse_catalog']==o
 req['roles']={'axis':'ax','target':'f','controls':['y'],'fluxes':['c']}
 f=a.output/'h8_rotated.json';write(f,req);rot=invoke(a.core,'--h8',f)
 assert rot['observability']['inverse_catalog']==o
 assert base['observability']['external_support_link_to_h8_verified'] is False
 # Role permutation may change relation orientation, but raw field by source remains invariant.
 count=0
 for name in ('ax','y','c','f'):
  aa=base['role_reports'][name]['analysis'];bb=rot['role_reports'][name]['analysis']
  for x,y in zip(aa['windows'],bb['windows']):
   xx=x['representations']['raw']['fields'];yy=y['representations']['raw']['fields']
   assert len(xx)==29 and xx==yy
   count+=len(xx)
 write(a.output/'h8_result.json',base);write(a.output/'h8_rotated_result.json',rot)
 req['members'][1]['available_at_exclusive'][0]=129;req['members'][1]['values'][0]={'future':'not read'}
 f=a.output/'h8_future.json';write(f,req);ref=invoke(a.core,'--h8',f)
 assert ref['status']=='REFUSED_JOINT_SUPPORT' and ref['observability']['inverse_catalog']==o
 write(a.output/'h8_future_result.json',ref)
 write(a.output/'cli_summary.json',{'core_sha256':SHA,'raw_parity_count':count,'orientation_profiles':len(base['orientation_profiles']),'signed_profiles':len(base['signed_profiles']),
  'standalone_L_U_exact':True,'future_not_excluded_preserved':True,'future_joint_refused':True,'replay_exact':2,
  'scope':'role permutation only on synchronized scalar same-unit channels, axis and external catalog separate'})
if __name__=='__main__':main()
