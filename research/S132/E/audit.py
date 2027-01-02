"""Independent scope lineage, exact parent parity, S131-E witnesses and CLI."""
import argparse,copy,hashlib,importlib.util,json,math,subprocess,sys
from pathlib import Path
from fractions import Fraction
from collections import Counter
PARENT='a5dcc2ec8caac7b99e383d6e70b168e8bbde14208114178bf6bfe500ca612ce4'
CHECK=Counter()
def ck(name,v):
    assert bool(v),name;CHECK[name]+=1
def load(path,name):
    sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sys.modules[name]=m;sp.loader.exec_module(m);return m
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def strip_alignment(z):
    """Remove only explicitly new keys from exactly defined paths."""
    x=copy.deepcopy(z);x.pop('decision_scope_alignment',None)
    for key in ('mc_diagnostic','class_mc','acquisition_diagnostic'):
        d=x.get(key)
        if d is None:continue
        d.pop('scope_alignment',None)
        if key=='class_mc':
            for q in d.get('queries',{}).values():q.pop('scope_alignment',None)
        else:
            for v in d.get('views',{}).values():
                v.pop('scope_alignment',None)
                if key=='acquisition_diagnostic':
                    for c in v.get('candidates',[]):c.pop('scope_alignment',None)
    return x
def stable(z):
    if isinstance(z,dict):return {k:stable(v) for k,v in z.items() if k!='candidate'}
    if isinstance(z,list):return [stable(v) for v in z]
    return z
def canon(z):return json.loads(json.dumps(z,sort_keys=True,allow_nan=False))
def oracle(r):
    u=r['uncertainty'];out={}
    for vid,v in r['views'].items():
        old=set(v['not_excluded_ids']);old_u=set(v['unresolved_not_excluded_ids']);q=u['views'].get(vid)
        if q is None:
            status='UNCERTAINTY_CONTRACT_UNAVAILABLE';new=None;nu=None;robust=None;complete=None
        else:
            new=set(q['possible_ids']);nu=set(q['unresolved_possible_ids']);robust=q['robust_contained_ids'];complete=q['catalog_scope_qualified_declared_only']
            if old!=new or not nu<=old_u:status='DECLARED_SCOPE_CONFLICT'
            elif not complete:status='CATALOG_SCOPE_NOT_ESTABLISHED'
            elif nu or old_u:status='ABSTAIN_UNRESOLVED_DECLARED_SUPPORT'
            else:status='CONDITIONAL_SCOPE_CONCORDANT_NOT_CERTIFIED'
        out[vid]=dict(legacy_count=len(old),legacy_unresolved_count=len(old_u),
                     uncertainty_possible_count=None if new is None else len(new),
                     uncertainty_robust_contained_count=None if robust is None else len(robust),
                     uncertainty_unresolved_count=None if nu is None else len(nu),
                     legacy_only_ids=None if new is None else sorted(old-new),
                     uncertainty_only_ids=None if new is None else sorted(new-old),
                     additional_uncertainty_unresolved_ids=None if nu is None else sorted(nu-old_u),
                     set_agreement=None if new is None else old==new,
                     catalog_scope_qualified_declared_only=complete,decision_certified=False,status=status)
    return out
def validate(r,parent):
    ck('legacy_exact',strip_alignment(r)==parent)
    a=r['decision_scope_alignment'];ck('alignment_schema',a['schema']=='tlog-inverse-scope-alignment-v1');ck('not_certified',not a['decision_certified'] and not a['uncertainty_contract_applied_to_legacy'] and not a['legacy_decisions_changed'])
    v=oracle(r);ck('per_view_oracle',v==a['views'])
    for key in ('class_mc','mc_diagnostic','acquisition_diagnostic'):
        d=r.get(key)
        if d is None:continue
        m=d['scope_alignment'];ck('local_global_scope',m['conditioning_set']=='legacy_not_excluded_ids' and not m['uncertainty_contract_applied'] and not m['decision_certified'])
        seq=d.get('queries',{}).values() if key=='class_mc' else d.get('views',{}).values()
        for x in seq:
            s=x['scope_alignment'];vid=s['view']
            ck('local_status',s['decision_qualification']==v[vid]['status'] and s['conditioning_set']=='legacy_not_excluded_ids' and not s['uncertainty_contract_applied'] and not s['decision_certified'])
            if key=='acquisition_diagnostic':
                for c in x.get('candidates',[]):
                    s2=c['scope_alignment'];cid=c['coordinate']
                    # Oracle: extract observation vs prediction reason independently.
                    byview={uv_id:[w for h in uv['hypotheses'] for w in h['coordinates'] if w['coordinate']==cid] for uv_id,uv in r['uncertainty']['views'].items()}
                    source_views=sorted(k for k,vv in byview.items() if vv)
                    records=[w for vv in byview.values() for w in vv]
                    reasons=sorted({rr for row in records for rr in row['reasons'] if rr.startswith('OBS_') or rr.startswith('OBSERVATION_')})
                    qual='UNCERTAINTY_CONTRACT_UNAVAILABLE' if not r['uncertainty']['views'] else 'NOT_EVALUATED_IN_DECLARED_UNCERTAINTY_VIEW' if not records else 'UNRESOLVED_UNDER_UNCERTAINTY_METADATA' if reasons else 'DECLARED_OBSERVATION_CONDITIONAL_ONLY'
                    ck('acquisition_view_lineage',s2['uncertainty_observation_scope']=='ALL_DECLARED_UNCERTAINTY_VIEWS' and s2['uncertainty_observation_source_views']==source_views and s2['uncertainty_observation_evaluated_in_current_view']==(vid in source_views))
                    ck('acquisition_coordinate_scope',s2['uncertainty_observation_qualification']==qual and s2['uncertainty_observation_reasons']==reasons and s2['legacy_status_scope']=='BASE_INVERSE_DECLARATION_ONLY' and s2['conditioning_set']=='legacy_not_excluded_ids' and not s2['uncertainty_contract_applied'])
    return Counter(x['status'] for x in v.values())
def cli(path,route,req,file):
    file.write_text(json.dumps(req,sort_keys=True,allow_nan=False)+'\n')
    c=subprocess.run([sys.executable,str(path),route,'--input',str(file)],capture_output=True,text=True)
    ck('CLI_rc',c.returncode==0)
    return json.loads(c.stdout)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--parent',type=Path,required=True);ap.add_argument('--candidate',type=Path,required=True);ap.add_argument('--s131-run',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--examples',type=Path,required=True);a=ap.parse_args()
    ck('parent_frozen_SHA',sha(a.parent)==PARENT);old=load(a.parent,'scope_parent');new=load(a.candidate,'scope_candidate');s131=load(a.s131_run,'scope_s131_fixture')
    ck('29_registry',old.h8_registry()==new.h8_registry())
    status=Counter()
    for j in range(16):
        for condition in s131.COND:
            req,_,_=s131.inverse_request(j,condition);p=old.finite_inverse_catalog(req);z=new.finite_inverse_catalog(req);status.update(validate(z,p))
            ck('replay_determinism',z==new.finite_inverse_catalog(req))
            b={k:v for k,v in req.items() if k!='uncertainty_contract'};ck('inactive_exact',new.finite_inverse_catalog(b)==old.finite_inverse_catalog(b))
    # Existing S131 strongest witness: same observations, qualified set expanded.
    r,_,_=s131.inverse_request(5,'DECLARED_TRANSFER');z=new.finite_inverse_catalog(r)
    ck('S131_legacy_singleton_preserved',z['views']['all']['not_excluded_ids']==['H02'])
    ck('S131_new_scope',z['decision_scope_alignment']['views']['all']['uncertainty_only_ids']==['H05','H08'])
    ck('S131_local_no_silent_decision',z['class_mc']['queries']['q_all']['status']=='CONDITIONAL_SINGLE_COMBINATION_NOT_CERTIFIED' and z['class_mc']['queries']['q_all']['scope_alignment']['decision_qualification']=='DECLARED_SCOPE_CONFLICT')
    for q in z['acquisition_diagnostic']['views']['all']['candidates']:
        ck('S131_C10_label',q['status']=='ALREADY_QUALIFIED_OBSERVATION' and q['scope_alignment']['uncertainty_observation_qualification']=='UNRESOLVED_UNDER_UNCERTAINTY_METADATA')
    # Future uncertainty global: exercise unavailable path despite present legacy.
    f=copy.deepcopy(r);f['uncertainty_contract'].update(available_at_exclusive=65,observation_metadata='FUTURE_SECRET_SCOPE')
    z=new.finite_inverse_catalog(f);validate(z,old.finite_inverse_catalog(f));ck('future_global_not_decoded','FUTURE_SECRET_SCOPE' not in json.dumps(z));ck('future_no_false_agreement',all(v['set_agreement'] is None and v['status']=='UNCERTAINTY_CONTRACT_UNAVAILABLE' for v in z['decision_scope_alignment']['views'].values()))
    # Incompleteness despite agreement; unresolved common; additional metadata unknown without set difference.
    for base,mod,expect in [('NOMINAL',lambda q:q['uncertainty_contract'].__setitem__('catalog_scope_complete_declared',False),'CATALOG_SCOPE_NOT_ESTABLISHED'),
                            ('PLAN',lambda q:None,'ABSTAIN_UNRESOLVED_DECLARED_SUPPORT'),
                            ('NOMINAL',lambda q:q['uncertainty_contract']['observation_metadata']['a'].__setitem__('basis','unknown'),'DECLARED_SCOPE_CONFLICT')]:
        q=s131.inverse_request(5,base)[0];mod(q);z=new.finite_inverse_catalog(q);validate(z,old.finite_inverse_catalog(q));ck('edge_status',z['decision_scope_alignment']['views']['all']['status']==expect)
    # A candidate coordinate not in any view is not magically qualified by C9.
    q=s131.inverse_request(5,'PLAN')[0];q['views']=q['views'][:2];q['class_mc']['queries']=q['class_mc']['queries'][:2]
    z=new.finite_inverse_catalog(q);validate(z,old.finite_inverse_catalog(q))
    ck('unseen_acquisition',all(c['scope_alignment']['uncertainty_observation_qualification']=='NOT_EVALUATED_IN_DECLARED_UNCERTAINTY_VIEW' for c in z['acquisition_diagnostic']['views']['redundant']['candidates']))
    # Disjoint views: a measured acquisition coordinate assessed only in the
    # other view must not be presented as locally evaluated in current view.
    q=s131.inverse_request(5,'NOMINAL')[0]
    q['views']=[dict(id='target',coordinates=['s'],extends=[]),dict(id='other',coordinates=['d'],extends=[])]
    q['class_mc']['queries']=q['class_mc']['queries'][:1]
    z=new.finite_inverse_catalog(q);validate(z,old.finite_inverse_catalog(q))
    a1=next(c for c in z['acquisition_diagnostic']['views']['target']['candidates'] if c['coordinate']=='d')['scope_alignment']
    a2=next(c for c in z['acquisition_diagnostic']['views']['other']['candidates'] if c['coordinate']=='d')['scope_alignment']
    ck('disjoint_view_lineage',a1['uncertainty_observation_source_views']==['other'] and not a1['uncertainty_observation_evaluated_in_current_view'] and a2['uncertainty_observation_evaluated_in_current_view'])
    # Qualify observation but prediction metadata inconsistent: C9 cannot test hypothesis;
    # acquisition stamp must not claim the observation itself is bad.
    q=s131.inverse_request(5,'NOMINAL')[0];q['uncertainty_contract']['prediction_metadata']['H05']['d']['unit']='wrong'
    z=new.finite_inverse_catalog(q);validate(z,old.finite_inverse_catalog(q))
    ck('prediction_not_observation_failure',next(c for c in z['acquisition_diagnostic']['views']['all']['candidates'] if c['coordinate']=='d')['scope_alignment']['uncertainty_observation_qualification']=='DECLARED_OBSERVATION_CONDITIONAL_ONLY')
    # Exact rational independent geometry: independently derive intersections and
    # containment from decimal strings/binary floats, then check lineage only.
    q=s131.inverse_request(5,'NOMINAL')[0];q['views']=q['views'][:1];q['class_mc']['queries']=q['class_mc']['queries'][:1]
    fr=lambda v:Fraction.from_float(v) if type(v) is float else Fraction(v)
    for i,obs in enumerate([['0.1','0.1'],[.1,.1],['-1e-100','0'],[2**53,2**53+1],['1e100','1e100'],[0,1]]):
        for pred in [['0.1','0.1'],[.1,.1],['0','1e100'],[2**53,2**53+1],['-1e-100','0']]:
            g=copy.deepcopy(q);g['observations']['s']['bounds']=obs;g['catalog']['hypotheses'][0]['predictions']['s']['bounds']=pred
            z=new.finite_inverse_catalog(g);validate(z,old.finite_inverse_catalog(g))
            a1,a2=map(fr,obs);b1,b2=map(fr,pred);geo=z['uncertainty']['views']['target']['hypotheses'][0]['coordinates'][0]['geometric_observation_vs_prediction']
            ck('rational_overlap',geo['closed_intersection']==(max(a1,b1)<=min(a2,b2)))
            ck('rational_containment',geo['observation_contained']==(b1<=a1<=a2<=b2))
    # Work cap for uncertainty but not the legacy finite inverse.
    q=s131.inverse_request(5,'NOMINAL')[0];q.pop('class_mc');q.pop('acquisition_candidates');q.pop('mc');q['views']=[dict(id='v',coordinates=[f'x{i:03}' for i in range(128)],extends=[])]
    ex=q['coordinates'][0];q['coordinates']=[dict(ex,id=f'x{i:03}') for i in range(128)];q['observations']={};q['catalog']['hypotheses']=[dict(id=f'Q{i:03}',labels={'x':'x','y':'y','relation':'eq'},predictions={}) for i in range(129)]
    q['uncertainty_contract']['observation_metadata']={};q['uncertainty_contract']['prediction_metadata']={}
    z=new.finite_inverse_catalog(q);validate(z,old.finite_inverse_catalog(q));ck('budget_unavailable',z['uncertainty']['status']=='REFUSED_UNCERTAINTY_WORK_BUDGET' and z['decision_scope_alignment']['views']['v']['status']=='UNCERTAINTY_CONTRACT_UNAVAILABLE')
    # Direct CLI and H8 integration, same report outside the new scope.
    a.examples.mkdir(parents=True,exist_ok=True)
    r=s131.inverse_request(5,'DECLARED_TRANSFER')[0]
    z=cli(a.candidate,'--inverse-catalog',r,a.examples/'inverse_request.json');ck('inverse_cli_parity',z==canon(new.finite_inverse_catalog(r)))
    (a.examples/'inverse_result.json').write_text(json.dumps(z,sort_keys=True,indent=2,allow_nan=False)+'\n')
    import numpy as np
    mono=s131.mono(np.random.default_rng(13205000).normal(size=64));multi=s131.multiflux(13205001)
    for name,b in [('mono',mono),('multi',multi)]:
        ck('H8_inactive_exact',stable(new.h8_analyze(b))==stable(old.h8_analyze(b)))
        h=copy.deepcopy(b);h['observability']=dict(schema='tlog-h8-observability-v1',inverse_catalog=r,response_fluctuation=s131.response())
        p=old.h8_analyze(h);z=new.h8_analyze(h);w=copy.deepcopy(z);w['observability']['inverse_catalog']=strip_alignment(w['observability']['inverse_catalog'])
        ck('H8_response_and_legacy_exact',stable(p)==stable(w))
        c=cli(a.candidate,'--h8',h,a.examples/(name+'_request.json'));ck('H8_cli_parity',c==canon(z))
        suffix=copy.deepcopy(h);suffix['axis'].append('FUTURE_INVALID')
        if name=='mono':suffix['values'].append('FUTURE_INVALID')
        else:
            for v in suffix['members']:v['axis'].append('FUTURE_INVALID');v['values'].append('FUTURE_INVALID');v['available_at_exclusive'].append('FUTURE_INVALID')
        ck('H8_prefix_exact',new.h8_analyze(suffix)==z)
    bad=copy.deepcopy(r);bad['uncertainty_contract']['available_at_exclusive']=True
    fn=a.examples/'invalid_request.json';fn.write_text(json.dumps(bad,sort_keys=True))
    c=subprocess.run([sys.executable,str(a.candidate),'--inverse-catalog','--input',str(fn)],capture_output=True,text=True)
    ck('invalid_cli_no_partial_JSON',c.returncode!=0 and not c.stdout.strip())
    a.out.write_text(json.dumps(dict(assertions=sum(CHECK.values()),checks=dict(CHECK),S131_status_counts=status,parent_sha256=sha(a.parent),candidate_sha256=sha(a.candidate),scope='No changed legacy sets, counts, physical promises or new reference.'),sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
