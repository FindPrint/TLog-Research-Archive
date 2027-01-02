#!/usr/bin/env python3
"""Independent small non-power-of-two catalog tests of exact L/U + class MC."""
import argparse,copy,hashlib,importlib.util,json,pathlib,sys
from fractions import Fraction
ap=argparse.ArgumentParser()
ap.add_argument('--candidate',type=pathlib.Path,default=pathlib.Path(__file__).with_name('TLog_V3_6_3_Universel_Candidate.py'))
a=ap.parse_args()
s=importlib.util.spec_from_file_location('candidate',a.candidate);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
def pkt(lo,hi,f=None):
 p={'status':'declared_bound','provenance':'fixture','bounds':[lo,hi]}
 if f is None:p.update(available_at_exclusive=64,resolution_declared=True,independence_declared=False)
 else:p['fidelity']=f
 return p
guarantees=['finite_catalog_scope_complete_declared','observation_bounds_valid_declared','exact_rectangular_predictions_declared','outer_envelopes_valid_declared','joint_cartesian_feasibility_declared']
contract={'schema':'tlog-finite-inverse-certificate-v1','scope':'DECLARED_FINITE_RECTANGULAR_CATALOG_ONLY','provenance':'fixture','scope_description':'external finite rectangular fixture',**{k:True for k in guarantees}}
r={'schema':'tlog-finite-inverse-v1','cutoff_exclusive':64,'questions':['mechanism'],
   'coordinates':[dict(id='x',level='micro',scale='micro',role='control',field=None,backend='external',quantity_type='fixture',unit='u',kind='numeric',support='fixture')],
   'observations':{'x':pkt(0,0)},'views':[{'id':'v','coordinates':['x'],'extends':[]}],
   'catalog':{'id':'fixture','provenance':'fixture','available_at_exclusive':0,'frozen_before_observation_declared':True,
              'hypotheses':[{'id':'a','labels':{'mechanism':'A'},'predictions':{'x':pkt(0,0,'robust_exact')}},
                            {'id':'b','labels':{'mechanism':'B'},'predictions':{'x':pkt(0,1,'fast_outer_envelope')}},
                            {'id':'c','labels':{'mechanism':'C'},'predictions':{'x':pkt(1,2,'fast_outer_envelope')}}]},
   'certificate_contract':contract}
q=dict(id='Q',view='v',level='micro',scale='micro',role='control',question='mechanism',mode='noncausal_resampling',
       classes_by_hypothesis={'a':['C1','C2'],'b':['C3','C4'],'c':['C5','C6']})
p=dict(schema='tlog-class-mc-v1',available_at_exclusive=64,draws=127,seed=42,
       sampling='uniform_catalog_rows_with_replacement',catalog_scope_complete_declared=True,provenance='fixture',queries=[q])
checks={}
def check(k,x):assert x,k;checks[k]=True
base=m.finite_inverse_catalog(r);out=m.finite_inverse_catalog({**r,'class_mc':p});cm=out['class_mc'];z=cm['queries']['Q']
check('certificate_projection_unchanged',base=={k:v for k,v in out.items() if k!='class_mc'})
check('exact_U_and_L',out['views']['v']['not_excluded_ids']==['a','b'] and out['views']['v']['fully_tested_compatible_ids']==['a'])
check('class_mc_unresolved',z['not_excluded']['exact_count']==2 and z['fully_tested_compatible']['exact_count']==1 and z['unresolved_support']['exact_count']==1 and z['status']=='ABSTAIN_UNRESOLVED_SUPPORT_OR_MEMBERSHIP')
check('upper_and_lower_masks_distinct',z['by_class']['C3']['known_member_not_excluded']['exact_count']==1 and z['by_class']['C3']['known_member_fully_tested']['exact_count']==0)
sample=cm['sampled_catalog_ids']
check('nonpower_of_two_draws',len(sample)==127 and set(sample)=={'a','b','c'})
cnt=z['not_excluded'];delta=cnt['absolute_sampling_discrepancy']
check('rational_denominator_three',Fraction(delta['numerator'],delta['denominator'])==abs(Fraction(sum(h in {'a','b'} for h in sample),127)-Fraction(2,3)))
for key in guarantees:
 t=copy.deepcopy(r);t['certificate_contract'][key]=False
 o=m.finite_inverse_catalog({**t,'class_mc':p});z=o['class_mc']['queries']['Q']
 check('blocked_'+key,z['status']=='ABSTAIN_UNVALIDATED_OR_INCOMPLETE_DECLARATIONS' and not z['unique_class_certified'])
# Even exact singleton never becomes a physical class decision or MC certainty.
t=copy.deepcopy(r);t['catalog']['hypotheses'][1]['predictions']['x']['bounds']=[2,3]
o=m.finite_inverse_catalog({**t,'class_mc':p});z=o['class_mc']['queries']['Q']
check('singleton_not_certified',z['status']=='CONDITIONAL_SINGLE_COMBINATION_NOT_CERTIFIED' and not z['unique_class_certified'])
# Duplicate compatible state under a different catalog identity changes row
# frequency but does not add new mechanisms, conditional labels or information.
t=copy.deepcopy(r);h=copy.deepcopy(t['catalog']['hypotheses'][0]);h['id']='a_copy';t['catalog']['hypotheses'].append(h)
p2=copy.deepcopy(p);p2['queries'][0]['classes_by_hypothesis']['a_copy']=['C1','C2']
o=m.finite_inverse_catalog({**t,'class_mc':p2});z=o['class_mc']['queries']['Q']
check('duplicate_row_changes_measure',z['by_class']['C1']['known_member_not_excluded']['exact_count']==2 and z['by_class']['C1']['known_member_not_excluded']['exact_denominator']==4 and z['exact_combination_count']==2)
check('representation_dependence_explicit','DUPLICATED_OR_ALIASED' in o['class_mc']['frequency_representation_dependence'])
print(json.dumps({'checks':checks,'total':len(checks),'candidate_sha256':hashlib.sha256(a.candidate.read_bytes()).hexdigest(),'scope':'SOFTWARE_ONLY'},sort_keys=True,indent=2))
