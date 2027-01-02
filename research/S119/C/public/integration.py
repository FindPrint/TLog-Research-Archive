"""Actual frozen CLI cross-check; independent external catalogue and H8 profiles."""
import argparse, copy, hashlib, json, subprocess, sys
from pathlib import Path
import numpy as np
from campaign import CAT, center, measure, worlds, QUESTIONS, FIXED, run, write
CORE_SHA='4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a'
def make_contract(w):
    roles={'axis':'axis','target':'target','control':'control','flux':'flux'}
    names=list(roles)+list(FIXED)
    j={'schema':'tlog-finite-inverse-v1','cutoff_exclusive':128,'coordinates':[],
       'catalog':{'id':'S119-C','provenance':'analytic synthetic catalogue','available_at_exclusive':0,'frozen_before_observation_declared':True,'hypotheses':[]},
       'observations':{},'questions':list(QUESTIONS),'views':[],'acquisition_candidates':list(FIXED),
       'mc':{'draws':4,'seed':119093}}
    for q in names:
        j['coordinates'].append({'id':q,'backend':'external','field':None,'kind':'numeric','level':'micro' if q in roles else 'prospective',
            'quantity_type':'synthetic declared scalar response','role':roles.get(q,'probe'),'scale':'declared support','support':'external simulation, not H8 raw samples','unit':'arb'})
    for k,h in CAT.items():
        j['catalog']['hypotheses'].append({'id':str(k),'labels':{q:str(v) for q,v in zip(QUESTIONS,h)},'predictions':{q:{'bounds':[center(q,h)-1,center(q,h)+1],
            'status':'declared_bound','provenance':'frozen analytic catalog'} for q in names}})
    r=run(w,'fixed',480,True)
    for q in roles:
        y=measure(w,q)
        if y is not None:j['observations'][q]={'available_at_exclusive':128,'bounds':[y-1,y+1],'status':'declared_bound',
            'provenance':'declared observation','resolution_declared':True,'independence_declared':False}
    j['observations']['independent']={'available_at_exclusive':129,'bounds':{'future':'not decoded'},'status':'declared_bound','provenance':'future',
        'resolution_declared':True,'independence_declared':True}
    j['views']=[{'id':'joint','coordinates':list(roles),'extends':[]},{'id':'future','coordinates':['independent'],'extends':['joint']}]
    return j,r
def call(core,path,route):
    x=subprocess.run([sys.executable,str(core),route,'--input',str(path)],capture_output=True,text=True,check=True)
    return json.loads(x.stdout,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def main():
    p=argparse.ArgumentParser();p.add_argument('--core',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    assert hashlib.sha256(a.core.read_bytes()).hexdigest()==CORE_SHA
    a.output.mkdir(parents=True,exist_ok=True)
    w=next(w for w in worlds(1190301,48) if w['scenario']=='nominal' and len(run(w,'fixed',480,True)['initial'])>=2)
    contract,r=make_contract(w)
    path=a.output/'inverse.json';write(path,contract)
    out=call(a.core,path,'--inverse-catalog');assert out==call(a.core,path,'--inverse-catalog')
    assert set(out['views']['joint']['not_excluded_ids'])=={str(h) for h in r['initial']}
    assert set(out['views']['future']['not_excluded_ids'])==set(out['views']['joint']['not_excluded_ids'])
    assert out['physical_qualification']=='NOT_ESTABLISHED';assert out['causal_inference']=='NOT_ESTABLISHED'
    write(a.output/'inverse_result.json',out)
    rng=np.random.default_rng(1190345);n=128;axis=list(range(n));t=np.arange(n,dtype=float)
    members=[]
    a0,b0,c,g=CAT[w['truth']]
    arrays={'ax':np.sin(t/8)*c,'y':np.sin(t/7)*(a0+b0)+rng.normal(0,.1,n),
       'c':np.cos(t/11)*g,'f':np.sin(t/7)*(a0+b0)+rng.normal(0,.1,n)}
    for name,vals in arrays.items():
        members.append({'name':name,'values':vals.tolist(),'axis':axis,'axis_unit':'s','axis_provenance':'synthetic','source':'synthetic witness',
            'group':'g','value_unit':'arb','available_at_exclusive':list(range(1,n+1))})
    req={'schema':'tlog-h8-multiflux-v1','axis':axis,'axis_kind':'time','axis_unit':'s','axis_provenance':'synthetic','group':'g',
         'expected_step':1,'order':'ordered','backend':'f3','cutoff':128,'roles':{'axis':'ax','target':'y','controls':['c'],'fluxes':['f']},
         'windows':[{'name':'micro','start':64,'stop':128},{'name':'meso','start':32,'stop':128},{'name':'macro','start':0,'stop':128}],'members':members}
    path=a.output/'h8_bare.json';write(path,req);bare=call(a.core,path,'--h8')
    req['observability']={'schema':'tlog-h8-observability-v1','inverse_catalog':contract}
    path=a.output/'h8.json';write(path,req);full=call(a.core,path,'--h8')
    assert full==call(a.core,path,'--h8')
    assert full['observability']['inverse_catalog']==out and full['observability']['external_support_link_to_h8_verified'] is False
    b=copy.deepcopy(full);b.pop('observability');assert b==bare
    write(a.output/'h8_result.json',full)
    req['members'][1]['available_at_exclusive'][0]=129;req['members'][1]['values'][0]={'future':'not read'}
    path=a.output/'h8_future.json';write(path,req);refused=call(a.core,path,'--h8')
    assert refused['status']=='REFUSED_JOINT_SUPPORT' and refused['observability']['inverse_catalog']==out
    write(a.output/'h8_future_result.json',refused)
    write(a.output/'integration_summary.json',{'core_sha256':CORE_SHA,'standalone_exact_initial':True,'future_retains_ids':True,
        'exact_cli_replays':2,'joint_h8_bare_parity':True,'future_joint_refused':True,'independent_external_support':False,'physical':'NOT_ESTABLISHED',
        'scope':'synthetic H8 separate support; no catalogue fit from 29 estimates'})
if __name__=='__main__':main()
