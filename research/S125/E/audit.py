#!/usr/bin/env python3
"""Independent finite-count and CLI audit of the optional MC projection."""
import argparse,copy,hashlib,importlib.util,json,math,os,pathlib,subprocess,sys,tempfile
from collections import Counter
from fractions import Fraction

p=argparse.ArgumentParser()
p.add_argument('--parent',type=pathlib.Path,required=True)
p.add_argument('--candidate',type=pathlib.Path,default=pathlib.Path(__file__).with_name('TLog_V3_6_3_Universel_Candidate.py'))
p.add_argument('--fixture',type=pathlib.Path,default=pathlib.Path(__file__).with_name('example_class_mc.json'))
a=p.parse_args()
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);sys.modules[name]=m
    spec.loader.exec_module(m);return m
old=load(a.parent,'parent');new=load(a.candidate,'candidate')
req=json.loads(a.fixture.read_text())
classes=['C'+str(i) for i in range(1,7)]
checks=Counter()
def check(name,test):
    assert test,name;checks[name]+=1
def stable(x):
    if isinstance(x,dict):return {k:stable(v) for k,v in x.items() if k!='candidate'}
    if isinstance(x,list):return [stable(v) for v in x]
    return x
def plain(r):return {k:v for k,v in r.items() if k!='class_mc'}
def run(r):return new.finite_inverse_catalog(r)
base={k:v for k,v in req.items() if k!='class_mc'}
baseline=old.finite_inverse_catalog(base)
result=run(req)
check('legacy_inverse_exact_parity',baseline==run(base)==plain(result))
check('immutable_input',req==json.loads(a.fixture.read_text()))
ids=sorted(h['id'] for h in req['catalog']['hypotheses'])
n=len(ids)
labels={h['id']:h['labels'] for h in req['catalog']['hypotheses']}
def sampler(seed,m):
    for i in range(m):
        attempt=0
        while True:
            # Independent arithmetic: reject the high tail using quotient.
            h=hashlib.sha256(f'TLOG-S125-CLASS-MC-V1\0{seed}\0{i}\0{attempt}'.encode('ascii')).hexdigest()
            v=int(h,16);q,r=divmod(v,n)
            if q < (1<<256)//n:
                yield ids[r];break
            attempt+=1
def assert_counts(c,selected,sampled):
    selected=set(selected)
    b=sum(h in selected for h in sampled)
    check('exact_count',c['exact_count']==len(selected))
    check('sample_count',c['sample_count']==b)
    check('full_denominators',c['exact_denominator']==n and c['sample_denominator']==len(sampled))
    d=c['absolute_sampling_discrepancy']
    check('exact_rational_sampling_discrepancy',Fraction(d['numerator'],d['denominator'])==abs(Fraction(b,len(sampled))-Fraction(len(selected),n)))
def independent(r,out):
    cfg=r['class_mc']; d=cfg['draws']; seed=cfg['seed']; mc=out['class_mc']
    sample=list(sampler(seed,d));check('sample_stream_exact',sample==mc['sampled_catalog_ids'])
    for q in cfg['queries']:
        row=mc['queries'][q['id']];view=out['views'][q['view']]
        U=set(view['not_excluded_ids']);L=set(view['fully_tested_compatible_ids'])
        unresolved=set(view['unresolved_not_excluded_ids'])
        unknown={h for h in U if q['classes_by_hypothesis'][h] is None}
        assert_counts(row['not_excluded'],U,sample)
        assert_counts(row['fully_tested_compatible'],L,sample)
        assert_counts(row['unresolved_support'],unresolved,sample)
        assert_counts(row['unknown_class_membership'],unknown,sample)
        hits={}
        for h in U-unknown:
            mask=tuple(sorted(q['classes_by_hypothesis'][h]))
            hits.setdefault((mask,labels[h][q['question']]),set()).add(h)
        check('all_exact_combinations_retained',set(hits)=={(tuple(item['classes']),item['question_label']) for item in row['combinations']})
        missed=0
        for item in row['combinations']:
            h=hits[tuple(item['classes']),item['question_label']]
            assert_counts(item['not_excluded'],h,sample)
            assert_counts(item['fully_tested_compatible'],h&L,sample)
            missing=not bool(set(sample)&h)
            check('missed_whole_group',item['sample_missed_entire_combination']==missing);missed+=missing
        check('missed_count',row['missed_combinations']==missed)
        for cls in classes:
            h={h for h in U-unknown if cls in q['classes_by_hypothesis'][h]}
            slot=row['by_class'][cls]
            assert_counts(slot['known_member_not_excluded'],h,sample)
            assert_counts(slot['known_member_fully_tested'],h&L,sample)
            assert_counts(slot['possible_member_with_unknown'],h|unknown,sample)
        check('no_class_or_causal_certification',not row['unique_class_certified'] and not row['causal_effect_estimated'])
    check('no_pruning_or_posterior',not mc['used_to_prune'] and mc['posterior_probability'] is None)
for seed in (0,1,17,55,2**64-1):
    for d in (1,7,64,150,1000):
        r=copy.deepcopy(req);r['class_mc'].update(seed=seed,draws=d)
        o=run(r);independent(r,o)
        check('identical_exact_projection_by_seed',plain(o)==baseline)
# Observation compatibility is unchanged; two mixtures can have identical
# marginals but drastically different joint mass over the same row denominator.
m=result['class_mc']['queries']
for cls in classes:
    check('same_marginals',m['independent']['by_class'][cls]['known_member_not_excluded']['exact_count']==32 and
                           m['correlated']['by_class'][cls]['known_member_not_excluded']['exact_count']==32)
def all_six(item):
    return next(v['not_excluded']['exact_count'] for v in item['combinations'] if v['classes']==classes)
check('distinct_joint',all_six(m['independent'])==1 and all_six(m['correlated'])==32)
# Row-order invariance, class list order, query and coordinate order.
r=copy.deepcopy(req);r['catalog']['hypotheses'].reverse();r['coordinates'].reverse();r['views'].reverse();r['class_mc']['queries'].reverse()
for q in r['class_mc']['queries']:
    for v in q['classes_by_hypothesis'].values():
        if v is not None:v.reverse()
check('ordering_invariance',run(r)['class_mc']==result['class_mc'])
# Missing membership is distinct from known empty; support missing and zero
# survivors must leave the exact view and flags intact.
r=copy.deepcopy(req);r['class_mc']['queries'][0]['classes_by_hypothesis'][ids[0]]=None
o=run(r);independent(r,o)
check('unknown_not_empty',o['class_mc']['queries']['independent']['status']=='ABSTAIN_UNRESOLVED_SUPPORT_OR_MEMBERSHIP')
r=copy.deepcopy(req);del r['observations']['a'];o=run(r);independent(r,o)
check('unresolved_support',o['class_mc']['queries']['independent']['status']=='ABSTAIN_UNRESOLVED_SUPPORT_OR_MEMBERSHIP')
r=copy.deepcopy(req);r['observations']['a']['bounds']=[99,99];o=run(r);independent(r,o)
check('zero_survivors_no_forced_distribution',o['class_mc']['queries']['independent']['status']=='NO_NOT_EXCLUDED_DECLARED_ROW')
r=copy.deepcopy(req);r['class_mc']['catalog_scope_complete_declared']=False
check('declared_incomplete',run(r)['class_mc']['queries']['independent']['status']=='ABSTAIN_UNVALIDATED_OR_INCOMPLETE_DECLARATIONS')
r=copy.deepcopy(req);r['catalog']['frozen_before_observation_declared']=False
check('unfrozen_catalog',run(r)['class_mc']['queries']['independent']['status']=='ABSTAIN_UNVALIDATED_OR_INCOMPLETE_DECLARATIONS')
r=copy.deepcopy(req);r['class_mc'].update(available_at_exclusive=1000,queries='FUTURE_SECRET',seed='future')
o=run(r);check('future_component_not_decoded',o['class_mc']['queries']=={} and 'FUTURE_SECRET' not in json.dumps(o))
check('future_does_not_change_base',plain(o)==baseline)
# Bad declarations deliberately fail closed.
bad=[]
for k,v in [('draws',0),('draws',True),('draws',16385),('seed',-1),('seed',True),
            ('sampling','weights'),('catalog_scope_complete_declared','yes'),('queries',[])]:
    r=copy.deepcopy(req);r['class_mc'][k]=v;bad.append(r)
for k,v in [('question','unknown'),('view','unknown'),('role','unknown'),('scale','unknown'),('mode','causal'),
            ('classes_by_hypothesis',{}),('classes_by_hypothesis',{h:['C7'] for h in ids}),
            ('classes_by_hypothesis',{h:['C1','C1'] for h in ids})]:
    r=copy.deepcopy(req);r['class_mc']['queries'][0][k]=v;bad.append(r)
r=copy.deepcopy(req);r['class_mc']['queries'][1].pop('intervention');bad.append(r)
r=copy.deepcopy(req);r['class_mc']['queries'][0]['intervention']=r['class_mc']['queries'][1]['intervention'];bad.append(r)
r=copy.deepcopy(req);r['class_mc']['queries'][1]['id']=r['class_mc']['queries'][0]['id'];bad.append(r)
for r in bad:
    try:run(r)
    except ValueError:check('invalid_packet_refused',True)
    else:raise AssertionError('invalid packet accepted')
# Tiny sample can miss every compatible row; the exact combination remains.
r=copy.deepcopy(req)
chosen=next(iter(sampler(17,1)))
for h in r['catalog']['hypotheses']:
    if h['id']!=chosen:h['predictions']['a']['bounds']=[1,1]
r['class_mc'].update(seed=17,draws=1)
# invert: remove sampled row only and retain the other exact candidates
for h in r['catalog']['hypotheses']:
    h['predictions']['a']['bounds']=[1,1] if h['id']==chosen else [0,0]
o=run(r);independent(r,o)
check('zero_sample_survivors_exact_groups_preserved',o['class_mc']['queries']['independent']['not_excluded']['sample_count']==0 and
      o['class_mc']['queries']['independent']['not_excluded']['exact_count']==63 and
      o['class_mc']['queries']['independent']['exact_combination_count']==63)
# Real CLI and H8 embedding. H8 preserves all 29 values and optional S124 frame
# functionality because the MC packet is attached only to the existing inverse.
with tempfile.TemporaryDirectory() as td:
    d=pathlib.Path(td)
    def call(path,data,route='--inverse-catalog',good=True):
        f=d/'request.json';f.write_text(json.dumps(data,allow_nan=False))
        z=subprocess.run([sys.executable,str(path),route,'--input',str(f)],capture_output=True)
        if good:
            assert z.returncode==0,z.stderr
            return json.loads(z.stdout)
        check('invalid_cli_refused',z.returncode!=0 and not z.stdout.strip())
    check('actual_cli_legacy_parity',call(a.parent,base)==call(a.candidate,base))
    check('actual_cli_mc_parity',call(a.candidate,req)==result)
    call(a.candidate,bad[-1],good=False)
    h8={'schema':'tlog-h8-v1','values':[math.sin(.31*i)+.2*math.cos(.93*i) for i in range(64)],
        'axis':list(range(64)),'axis_kind':'time','axis_unit':'s','value_unit':'u','order':'ordered',
        'source':'fixture','expected_step':1,'clock_provenance':'fixture clock','backend':'f3','cutoff':64,
        'windows':[{'name':'macro','start':0,'stop':64}]}
    h8base={**h8,'observability':{'schema':'tlog-h8-observability-v1','inverse_catalog':base}}
    h8new={**h8,'observability':{'schema':'tlog-h8-observability-v1','inverse_catalog':req}}
    oldr=call(a.parent,h8base,'--h8');newr=call(a.candidate,h8new,'--h8')
    check('H8_exact_MC_projection',newr['observability']['inverse_catalog']['class_mc']==result['class_mc'])
    mod=copy.deepcopy(newr);mod['observability']['inverse_catalog'].pop('class_mc')
    check('H8_legacy_parity',stable(mod)==stable(oldr))
    check('H8_registry_29',len(newr['windows'][0]['representations']['raw']['fields'])==29)
check('frozen_original',hashlib.sha256(a.parent.read_bytes()).hexdigest()=='c30565f7d5cb82f1a817515dc27622dd445f26491299b9ece0d95ccf084ac259')
check('theory_and_registry',old.THEORY_ORIGINAL==new.THEORY_ORIGINAL and old.THEORY_V24==new.THEORY_V24 and old.V25_BATTERY_NAMES==new.V25_BATTERY_NAMES)
print(json.dumps({'checks':dict(checks),'total':sum(checks.values()),'parent_sha256':hashlib.sha256(a.parent.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(a.candidate.read_bytes()).hexdigest(),'scope':'SOFTWARE_ONLY'},sort_keys=True,indent=2))
