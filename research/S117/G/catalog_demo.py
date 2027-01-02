#!/usr/bin/env python3
"""Declared exact synthetic SCM catalog, separate from MC effect estimates."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
import argparse,copy,hashlib,importlib.util,json,sys
from pathlib import Path

def coordinate(cid,level):
    return {'id':cid,'level':level,'scale':level,'role':'declared',
            'field':None,'backend':'external','quantity_type':'unit_response',
            'unit':'dimensionless','kind':'numeric','support':'synthetic exact SCM rho=0.5'}
def packet(value,obs=False,at=20):
    p={'status':'declared_bound','provenance':'synthetic structural identity, not empirical CI','bounds':[value,value]}
    if obs:p.update(available_at_exclusive=at,resolution_declared=True,independence_declared=True)
    return p
def request(cutoff=20):
    rows=[
      ('direct','physical_direct','nonzero','nonzero','zero','0.5','0.5','0'),
      ('instrument','measurement_only','nonzero','zero','nonzero','0.5','0.5','0.5'),
      ('hidden','hidden_common_cause','zero','zero','zero','0.5','0','0'),
      ('reverse','reverse_direction','zero','zero','zero','0.5','0','0')]
    hyp=[]
    for hid,mech,observed,latent,sensor,obs,act,cal in rows:
        hyp.append({'id':hid,'labels':{'mechanism':mech,'observed_do_X_effect':observed,
            'latent_physical_effect':latent,'sensor_effect':sensor},'predictions':{
                'obs_slope':packet(obs),'do_X_observed':packet(act),'do_sensor_removed_slope':packet(cal)}})
    return {'schema':'tlog-finite-inverse-v1','cutoff_exclusive':cutoff,
            'coordinates':[coordinate('obs_slope','observation'),coordinate('do_X_observed','intervention_system'),
                           coordinate('do_sensor_removed_slope','intervention_measurement')],
            'questions':['mechanism','observed_do_X_effect','latent_physical_effect','sensor_effect'],
            'observations':{'obs_slope':packet('0.5',True,10),'do_X_observed':packet('0.5',True,20),
                            'do_sensor_removed_slope':packet('0',True,30)},
            'views':[{'id':'observational','coordinates':['obs_slope'],'extends':[]},
                     {'id':'system_intervention','coordinates':['do_X_observed'],'extends':['observational']},
                     {'id':'joint_with_sensor','coordinates':['do_sensor_removed_slope'],'extends':['system_intervention']}],
            'catalog':{'id':'four_structural_aliases','provenance':'synthetic analytic SCM rho=.5; no causal certification',
                       'available_at_exclusive':0,'frozen_before_observation_declared':True,'hypotheses':hyp},
            'mc':{'draws':1,'seed':1170702},
            'acquisition_candidates':['do_sensor_removed_slope']}
def main():
    p=argparse.ArgumentParser();p.add_argument('--candidate',required=True);p.add_argument('--output',required=True);p.add_argument('--request-output');a=p.parse_args()
    spec=importlib.util.spec_from_file_location('s117_candidate',a.candidate)
    m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
    scenarios={str(c):m.finite_inverse_catalog(request(c)) for c in (10,20,30)}
    assert scenarios['10']['views']['observational']['not_excluded_ids']==['direct','hidden','instrument','reverse']
    assert scenarios['20']['views']['system_intervention']['not_excluded_ids']==['direct','instrument']
    assert scenarios['30']['views']['joint_with_sensor']['not_excluded_ids']==['direct']
    assert scenarios['30']['physical_qualification']=='NOT_ESTABLISHED'
    result={'candidate_sha256':hashlib.sha256(Path(a.candidate).read_bytes()).hexdigest(),
            'scope':'synthetic exact catalog only, conditional not physical certificate',
            'scenarios':scenarios}
    Path(a.output).write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n')
    if a.request_output:Path(a.request_output).write_text(json.dumps(request(20),sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
