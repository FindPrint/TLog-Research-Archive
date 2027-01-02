"""S131-E new synthetic cross-role stress. Frozen V3.6.5 only."""
import argparse,copy,hashlib,importlib.util,itertools,json,subprocess,sys
from pathlib import Path
from collections import Counter
import numpy as np
SHA='a5dcc2ec8caac7b99e383d6e70b168e8bbde14208114178bf6bfe500ca612ce4'
STATES=list(itertools.product([-4,0,4,8],repeat=2))
COND=['NOMINAL','LARGE','PLAN','UNRESOLVED','FUTURE','HIDDEN_TRANSFER','DECLARED_TRANSFER','MISSING_META','INCOMPLETE']
COORDS=[('s','micro','target'),('r','meso','control'),('d','macro','flux'),('a','macro','axis')]
VIEWS={'target':['s'],'redundant':['s','r'],'complement':['s','r','d'],'all':['s','r','d','a']}
def dump(p,o):Path(p).write_text(json.dumps(o,indent=2,sort_keys=True,allow_nan=False)+'\n')
def sha(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def load(path):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==SHA
    s=importlib.util.spec_from_file_location('s131e',path);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m);return m
def ident(x,y):return 'H'+str(STATES.index((x,y))).zfill(2)
def centers(x,y):return dict(s=x+y,r=2*(x+y),d=x-y,a=x)
def packet(v,rad=1,obs=False):
    p=dict(status='declared_bound',provenance='synthetic fixed box',bounds=[v-rad,v+rad])
    if obs:p.update(available_at_exclusive=64,resolution_declared=True,independence_declared=False)
    return p
def meta(basis='declared_model_box',support='grid'):return dict(basis=basis,unit='u',support=support,provenance='synthetic declarations')
def labels(x,y):return dict(x=str(x),y=str(y),relation='above' if x>y else 'below' if x<y else 'equal')
def classes(x,y):
    if (x,y)==STATES[7]:return None
    return [k for k,b in zip(['C1','C2','C3','C4','C5','C6'],[x<=0,x>=0,x==y,y>=0,x*y<0,y<=0]) if b]
def inverse_request(index,condition):
    x,y=STATES[index];truth=ident(x,y);obs=centers(x,y);alt=None
    if condition in ('HIDDEN_TRANSFER','DECLARED_TRANSFER'):
        opts=[z for z in STATES if z!=(x,y) and sum(z)==x+y]
        alt=opts[0] if opts else STATES[-1-index]
        vals=centers(*alt);obs.update(d=vals['d'],a=vals['a'])
    rad=9 if condition=='LARGE' else .5
    obs_p={k:packet(v,rad,True) for k,v in obs.items()}
    om={k:meta('instrument_interval') for k in obs}
    if condition in ('PLAN','UNRESOLVED','MISSING_META'):
        obs_p.pop('a');om.pop('a')
    if condition=='PLAN':obs_p.pop('d');om.pop('d')
    if condition=='UNRESOLVED':obs_p['d']['resolution_declared']=False
    if condition=='MISSING_META':om.pop('d')
    if condition=='FUTURE':
        for k in ('d','a'):obs_p[k].update(available_at_exclusive=65,bounds='FUTURE_PAYLOAD_PRIVATE')
    if condition=='DECLARED_TRANSFER':
        for k in ('d','a'):om[k]['support']='other-grid'
    hs=[];pm={};membership={}
    for xx,yy in STATES:
        hid=ident(xx,yy)
        if condition=='INCOMPLETE' and hid==truth:continue
        hs.append(dict(id=hid,labels=labels(xx,yy),predictions={k:packet(v) for k,v in centers(xx,yy).items()}));pm[hid]={k:meta() for k in obs};membership[hid]=classes(xx,yy)
    query=[]
    for v,c in zip(VIEWS,COORDS):
        k,scale,role=c
        query.append(dict(id='q_'+v,view=v,level=scale,scale=scale,role=role,question='relation',mode='noncausal_resampling',classes_by_hypothesis=membership))
    wr=[]
    for i,(vid,cs) in enumerate(VIEWS.items()):wr.append(dict(id=vid,coordinates=cs,extends=[list(VIEWS)[i-1]] if i else []))
    r=dict(schema='tlog-finite-inverse-v1',cutoff_exclusive=64,questions=['x','y','relation'],
           coordinates=[dict(id=k,level=sc,scale=sc,role=role,field=None,backend='external',quantity_type='synthetic_linear_observation',unit='u',kind='numeric',support='grid') for k,sc,role in COORDS],
           observations=obs_p,views=wr,catalog=dict(id='frozen-grid',provenance='synthetic complete grid before observation',available_at_exclusive=0,frozen_before_observation_declared=True,hypotheses=hs),
           acquisition_candidates=['d','a'],mc=dict(draws=5,seed=13105),
           class_mc=dict(schema='tlog-class-mc-v1',available_at_exclusive=0,draws=48,seed=13105,sampling='uniform_catalog_rows_with_replacement',catalog_scope_complete_declared=condition!='INCOMPLETE',provenance='arbitrary declared overlapping class labels',queries=query),
           uncertainty_contract=dict(schema='tlog-finite-inverse-uncertainty-v1',available_at_exclusive=0,provenance='synthetic measurement intervals',catalog_scope_complete_declared=condition!='INCOMPLETE',observation_metadata=om,prediction_metadata=pm))
    return r,truth,None if alt is None else ident(*alt)
def compact_inverse(z):
    v={}
    for key in VIEWS:
        a=z['views'][key];b=z['uncertainty']['views'][key];mc=z['class_mc']['queries']['q_'+key]
        v[key]=dict(legacy=a['not_excluded_ids'],legacy_unresolved=a['unresolved_not_excluded_ids'],legacy_status=a['status'],
                    possible=b['possible_ids'],robust=b['robust_contained_ids'],unresolved=b['unresolved_possible_ids'],outside=b['outside_ids'],status=b['status'],
                    mc=mc['not_excluded'],mc_status=mc['status'],mc_members=mc['by_class'],unknown=mc['unknown_class_membership'],
                    acquisition=z['acquisition_diagnostic']['views'][key]['candidates'])
    return dict(views=v,mc_sample=z['class_mc']['sampled_catalog_ids'],mc_subset=z['mc_diagnostic']['sampled_catalog_ids'],sha=sha(z),roles=z['candidate_meta_roles'],physical=z['physical_qualification'],causal=z['causal_inference'],independence_verified=z['independence_verified'])
def mono(x):
    return dict(schema='tlog-h8-v1',values=x.tolist(),axis=list(range(64)),axis_kind='time',axis_unit='s',value_unit='u',source='synthetic declared observation',order='ordered',backend='f3',expected_step=1,clock_provenance='synthetic sample slots',cutoff=64,windows=[dict(name='micro',start=16,stop=64),dict(name='macro',start=0,stop=64)])
def null_packet(series,exchange,wrong=False):
    return dict(model='external',hypothesis='IID draws under declared law',provenance='synthetic independently seeded reference',exchangeability_declared=exchange,series=[dict(values=x.tolist(),axis=list(range(1,65)) if wrong else list(range(64)),provenance='synthetic reference') for x in series])
def compact_h8(z):
    w=[]
    for wr in z['windows']:
        raw=wr['representations']['raw'];c=raw['classes'];f=raw['fields'];family=c['C7']['families']
        w.append(dict(name=wr.get('name',wr.get('window')),fields={k:{'value':u['value'],'status':u['status']} for k,u in f.items()},
                      classes={k:u['status'] for k,u in c.items()},nulls=[{**{k:u[k] for k in ('status','model','p_value_meaning','B_requested','B_generated','reasons','minimum_two_sided_rank_p')},'fields':{k:{j:v[j] for j in ('status','p_rank','p_holm','n_ge_observed','n_le_observed','n_available_nulls','rejection_certifies_physical')} for k,v in u['fields'].items()}} for u in family]))
    return dict(windows=w,multiplicity=z['multiplicity'],sha=sha(z),reference=z['references']['historical_reference']['value'],physical=z['physical_qualification'])
def multiflux(seed):
    rng=np.random.default_rng(seed);t=rng.normal(size=64).tolist();values={'axis':rng.normal(size=64).tolist(),'target':t,'control':t.copy(),'flux':rng.normal(size=64).tolist()}
    return dict(schema='tlog-h8-multiflux-v1',axis=list(range(64)),axis_kind='time',axis_unit='s',axis_provenance='synthetic slots',order='ordered',expected_step=1,cutoff=64,backend='f3',windows=[dict(name='micro',start=16,stop=64),dict(name='macro',start=0,stop=64)],roles={'axis':'axis','target':'target','controls':['control'],'fluxes':['flux']},group='synthetic group',members=[dict(name=k,values=v,axis=list(range(64)),axis_unit='s',axis_provenance='synthetic slots',source='synthetic roles',group='synthetic group',value_unit='u',available_at_exclusive=list(range(1,65))) for k,v in values.items()],profile_pairs=[dict(from_role='target',from_field='Higuchi',to_role='flux',to_field='TwoNN')])
def resp_packet():
    # New two-mode spectrum A=(3,5), control lambda=2,h=1,q=4.
    common=dict(available_at_exclusive=64,support='two-mode normalized trace',clock='declared slots',provenance='synthetic exact independent acquisitions')
    return dict(schema='tlog-h8-response-fluctuation-v1',available_at_exclusive=64,
        model=dict(common,acquisition_id='model',law='finite_linear_symmetric_psd_plus_positive_control',lambda_=2,h=1,time_unit='s',state_unit='V',k_fixed_declared=True,state_dimension=2,normalized_full_state_trace_declared=True),
        response=dict(common,acquisition_id='pulse',basis='independent_external_response_bounds',r0=['4/15','4/15'],r1=['17/225','17/225'],r0_unit='s',r1_unit='(s)^2',lambda_=2,full_time_integral_declared=True),
        fluctuations=dict(common,acquisition_id='stationary',basis='independent_external_variance_bounds',minus=['3/2','3/2'],center=['16/15','16/15'],plus=['5/6','5/6'],lambda_minus=1,lambda_center=2,lambda_plus=3,variance_unit='(V)^2',stationary_declared=True,independent_from_response_declared=True),
        noise=dict(common,acquisition_id='noise',basis='independent_external_noise_bounds',law='white_isotropic_covariance_2qI',q=[4,4],q_unit='(V)^2/(s)',fixed_across_controls_declared=True,independently_calibrated_declared=True))
def response():
    p=resp_packet()
    for key in ('model','response'):p[key]['lambda']=p[key].pop('lambda_')
    return p
def cli(core,route,req,path):
    path.write_text(json.dumps(req,sort_keys=True,allow_nan=False)+'\n')
    p=subprocess.run([str(sys.executable),str(core),route,'--input',str(path)],capture_output=True,text=True)
    assert p.returncode==0,p.stderr
    return json.loads(p.stdout)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--core',required=True,type=Path);ap.add_argument('--out',required=True,type=Path);a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=True);m=load(a.core)
    inv=[];reqs=[]
    for j in range(16):
        for c in COND:
            r,truth,alt=inverse_request(j,c);z=m.finite_inverse_catalog(r)
            assert 'FUTURE_PAYLOAD_PRIVATE' not in json.dumps(z)
            inv.append(dict(index=j,condition=c,truth=truth,alt=alt,result=compact_inverse(z)));reqs.append(r)
    nulls=[];examples={}
    for g in range(4):
        rng=np.random.default_rng(13105000+g);x=rng.normal(size=64);ar=rng.normal(size=64)
        for j in range(1,len(ar)):ar[j]=.85*ar[j-1]+np.sqrt(1-.85**2)*ar[j]
        refs=[rng.normal(size=64) for _ in range(3)]
        for case in ('IID_DECLARED','IID_NONEXCHANGEABLE','WRONG_AXIS','AR_PERM'):
            r=mono(ar if case=='AR_PERM' else x)
            r['nulls']=[dict(model='permutation',hypothesis='IID exchangeability (false under declared AR)',B=3,seed=13105+g)] if case=='AR_PERM' else [null_packet(refs,case=='IID_DECLARED',case=='WRONG_AXIS')]
            # Compare ordinary results to explicitly attached inverse with ambiguity.
            z=m.h8_analyze(r)
            if g==0 and case=='IID_DECLARED':
                examples['mono']=r
                rr=copy.deepcopy(r);rr['observability']=dict(schema='tlog-h8-observability-v1',inverse_catalog=inverse_request(5,'PLAN')[0]);zz=m.h8_analyze(rr)
                assert {k:v for k,v in zz.items() if k!='observability'}==z
                examples['mono_attached_equal']=True
            nulls.append(dict(group=g,case=case,result=compact_h8(z)))
    # Direct declarations have no availability; demonstrate caller responsibility.
    dr=mono(np.random.default_rng(13105999).normal(size=64));dr['direct_measures']=[dict(window='macro',rubric='C4',quantity='declared response',value=1,unit='s',provenance='caller supplied; availability unspecified')]
    z=m.h8_analyze(dr);dr2=copy.deepcopy(dr);dr2['direct_measures'][0]['value']=999;z2=m.h8_analyze(dr2)
    direct_changed=z!=z2
    rr=copy.deepcopy(dr);rr['direct_measures'][0]['available_at_exclusive']=65
    try:m.h8_analyze(rr);raises=False
    except ValueError:raises=True
    # Multiflux integration and response oracle.
    mf=multiflux(13105888);base=m.h8_analyze(mf);full=copy.deepcopy(mf)
    full['observability']=dict(schema='tlog-h8-observability-v1',inverse_catalog=inverse_request(5,'NOMINAL')[0],response_fluctuation=response())
    out=m.h8_analyze(full);match={k:v for k,v in out.items() if k!='observability'}==base
    rp=out['observability']['response_fluctuation'];future=copy.deepcopy(full);pp=future['observability']['response_fluctuation'];pp['noise'].update(available_at_exclusive=65,q='FUTURE_NOISE_PAYLOAD')
    zz=m.h8_analyze(future);future_res=zz['observability']['response_fluctuation'];assert 'FUTURE_NOISE_PAYLOAD' not in json.dumps(zz)
    suffix=copy.deepcopy(full);suffix['axis'].append('FUTURE_AXIS')
    for u in suffix['members']:
        u['axis'].append('FUTURE_AXIS');u['values'].append('FUTURE_VALUE');u['available_at_exclusive'].append('FUTURE_SLOT')
    suffix_eq=m.h8_analyze(suffix)==out
    tests={}
    for name,change in [('cutoff',lambda z:z['observability']['inverse_catalog'].__setitem__('cutoff_exclusive',63)),
            ('duplicate_role',lambda z:z['roles'].__setitem__('controls',['target'])),
            ('unit',lambda z:z['members'][3].__setitem__('axis_unit','wrong'))]:
        t=copy.deepcopy(full);change(t)
        try:rr=m.h8_analyze(t);tests[name]=rr['status']
        except (ValueError,TypeError,KeyError):tests[name]='REFUSED_BY_EXCEPTION'
    collision=copy.deepcopy(full);collision['observability']['response_fluctuation']['noise']['acquisition_id']='pulse'
    cr=m.h8_analyze(collision)['observability']['response_fluctuation']
    checks=dict(historical_match=match,member_fields=sum(len(w['representations']['raw']['fields']) for r in out['role_reports'].values() for w in r['analysis']['windows']),roles=len(out['role_reports']),signed_profiles=len(out['signed_profiles']),orientations=len(out['orientation_profiles']),alias=out['joint_support']['role_integrity_status'],suffix_equal=suffix_eq,response=rp,response_future=future_res,response_collision=cr,errors=tests,direct_external_value_changes=direct_changed,direct_availability_key_rejected=raises,mono_catalog_does_not_change_C7=examples['mono_attached_equal'])
    # actual API vs CLI; files are synthetic.
    cli_res={}
    for name,route,r,z in [('mono','--h8',examples['mono'],m.h8_analyze(examples['mono'])),('multi','--h8',full,out),('inverse','--inverse-catalog',reqs[5*len(COND)],m.finite_inverse_catalog(reqs[5*len(COND)]))]:
        c=cli(a.core,route,r,a.out/(name+'_request.json'));cli_res[name]=dict(exact=sha(c)==sha(z),sha=sha(c));assert sha(c)==sha(z)
    result=dict(registry=m.h8_registry(),inverse=inv,nulls=nulls,integration=checks,CLI=cli_res,source_sha=SHA)
    dump(a.out/'results.json',result)
if __name__=='__main__':main()
