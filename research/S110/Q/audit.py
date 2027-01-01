"""Independent S110 QA; see frozen protocol.json. Run from any cwd."""
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
from decimal import Decimal
import ast, copy, hashlib, importlib.util, json, math, os, random, shutil, subprocess, sys, tempfile, xml.etree.ElementTree as ET
import numpy as np

ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT.parents[2]
PARENT = Path(os.environ.get('TLOG_QA_PARENT',str(WORKSPACE/'s104/E/TLog_V3_4_6_Universel_Candidate.py'))).resolve()
CAND = Path(sys.argv[1] if len(sys.argv)>1 else WORKSPACE/'s110/D/TLog_V3_5_0_Universel_Candidate.py').resolve()
OUT = Path(sys.argv[2] if len(sys.argv)>2 else ROOT/'audit_results.json')
PROTO = json.loads((ROOT/'protocol.json').read_text())
SEED = PROTO['seed']
counts = Counter()
failures=[]
details={}
def ck(name, cond, context=None):
    counts[name]+=1
    if not bool(cond):
        failures.append({"test":name, "context":str(context)[:2000]})
def sec(name, fn):
    try:
        fn()
    except Exception as exc:
        failures.append({"test":name,"exception":repr(exc)})
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def imp(path, name):
    spec=importlib.util.spec_from_file_location(name,path)
    mod=importlib.util.module_from_spec(spec)
    sys.modules[name]=mod
    spec.loader.exec_module(mod)
    return mod
def normalized(m,value):
    return json.loads(json.dumps(m.clean_json(value),allow_nan=False,sort_keys=True))
def stripversion(obj):
    if isinstance(obj,dict):return {k:stripversion(v) for k,v in obj.items() if k!='candidate'}
    if isinstance(obj,list):return [stripversion(x) for x in obj]
    return obj
m=imp(CAND,'candidate_s110_qa'); p=imp(PARENT,'parent_s110_qa')
ck("frozen_parent_sha",sha(PARENT)==PROTO['frozen_parent_sha256'])
def scalar(x):
    # test inputs use binary-denominator rational values exactly transcribed to decimal.
    if isinstance(x,F):
        # Exact finite-decimal conversion for denominators containing only 2 or 5.
        if x.denominator==1:return x.numerator
        from decimal import localcontext
        with localcontext() as ctx:
            ctx.prec=max(28, len(str(abs(x.numerator)))+len(str(x.denominator))+32)
            return str(Decimal(x.numerator)/Decimal(x.denominator))
    return x
def ratio(v):
    if isinstance(v,dict):
        return F(int(v['numerator']),int(v['denominator']))
    return F(v)
def bounds(v):
    return tuple(map(ratio,v))
def sign(lo,hi,h=F(0)):
    return "STRICTLY_POSITIVE" if lo>h else "STRICTLY_NEGATIVE" if hi<h else "EXACT_ZERO" if lo==hi==h else "AMBIGUOUS"
def envelope(points,qs,V,L=None,avail=96):
    req=dict(schema='tlog-h8-c8-envelope-v1',available_at_exclusive=avail,
        coordinate_definition='ln(b/b0) exact declared coordinate',coordinate_provenance='independent constructed coordinate',
        value_definition='ln(M/M0)-ln(R/R0) exact witness',value_provenance='declared constructed measurement',
        variation_bound=scalar(V),variation_provenance='external constructed variation certificate',
        variation_independence_declared=True,
        points=[{'t':scalar(t),'x':scalar(x)} for t,x in points],queries=[{'t':scalar(t),'threshold':scalar(h)} for t,h in qs])
    if L is not None:
        req.update(lipschitz_bound=scalar(L),lipschitz_provenance='external constructed slope certificate',lipschitz_independence_declared=True)
    return req
def parse_exact_case(r, k, outlo, outhi, threshold, first,last):
    ck('envelope_bounds_exact',bounds(r['bounds'])==(outlo,outhi),k)
    ck('threshold_cert_exact',r['threshold_sign']==sign(outlo,outhi,threshold),k)
    a=bounds(r['from_first']['bounds']); b=bounds(r['to_last']['bounds'])
    ck('first_orientation_exact',a==(outlo-first,outhi-first),k)
    ck('last_orientation_exact',b==(last-outhi,last-outlo),k)
    ck('orientation_sign_exact',r['from_first']['sign']==sign(*a) and r['to_last']['sign']==sign(*b),k)
def feasible(points,s,z,V,L):
    # independent constructive feasibility oracle, evaluate polygonal witness directly
    knots=dict(points)
    if s in knots and z!=knots[s]:return False
    knots[s]=z
    refined=sorted(knots.items())
    steps=[(u[0]-t[0],abs(u[1]-t[1])) for t,u in zip(refined,refined[1:])]
    return sum(d for t,d in steps)<=V and (L is None or all(d<=L*t for t,d in steps))
def envelopes():
    rng=random.Random(SEED)
    for i in range(160):
        points=list(zip(map(F,(0,4,8,12)),[F(rng.randint(-6,6),2) for k in range(4)]))
        V=sum(abs(b[1]-a[1]) for a,b in zip(points,points[1:]))+F(rng.randrange(9),2)
        L=None if i%2==0 else max(abs(b[1]-a[1])/(b[0]-a[0]) for a,b in zip(points,points[1:]))+F(rng.randrange(3),8)
        qs=[(F(0),F(rng.randrange(-4,5),2)),(F(rng.randrange(1,4)),F(rng.randrange(-4,5),2)),(F(rng.randrange(5,8)),F(rng.randrange(-4,5),2)),(F(rng.randrange(9,13)),F(rng.randrange(-4,5),2))]
        r=m._h8_c8_envelope(envelope(points,qs,V,L),cutoff=96)
        ck('envelope_valid_conditional',r.get('status')=='QUALIFIED_CONDITIONAL_ONLY',(i,r.get('status')))
        if r.get('status')!='QUALIFIED_CONDITIONAL_ONLY':continue
        for j,(s,h) in enumerate(qs):
            # Exhaust feasible rational candidate values over full range. All tested
            # extrema lie on this grid; check immediately exterior points explicitly.
            low=int((min(x for t,x in points)-V)*8);high=int((max(x for t,x in points)+V)*8)
            ok=[F(k,8) for k in range(low,high+1) if feasible(points,s,F(k,8),V,L)]
            assert ok
            lo,hi=min(ok),max(ok)
            parse_exact_case(r['queries'][j],(i,j),lo,hi,h,points[0][1],points[-1][1])
            ck('oracle_exterior_infeasible',not feasible(points,s,lo-F(1,16),V,L) and not feasible(points,s,hi+F(1,16),V,L))
    # off-grid decimal offsets: exact equality and immediately adjacent thresholds.
    for i in range(24):
        q=F(1,10**(i%12+1))
        pts=[(F(0),q),(F(2),2*q)]
        V=q
        qs=[(F(1),h) for h in (q,2*q,q-F(1,10**20),2*q+F(1,10**20))]
        r=m._h8_c8_envelope(envelope(pts,qs,V),cutoff=96)
        ck('off_grid_envelope_qualified',r['status']=='QUALIFIED_CONDITIONAL_ONLY',i)
        for j,(_,h) in enumerate(qs):
            parse_exact_case(r['queries'][j],('offgrid',i,j),q,2*q,h,q,2*q)
    # Affine transformation of the same exact witness: t shifts/cadence scale
    # and x offset do not alter feasible tension increments when L is transformed.
    points=[(F(0), F(1)),(F(4),F(3)),(F(8),F(1))]
    V=F(6); L=F(2)
    queries=[(F(1),F(2)),(F(6),F(1))]
    baseline=m._h8_c8_envelope(envelope(points,queries,V,L),cutoff=96)
    for exp in [10,60,200,600]:
        offset=2**exp
        a=F(3,2)
        transformed=m._h8_c8_envelope(envelope([(a*t+offset,x+offset) for t,x in points],[(a*t+offset,h+offset) for t,h in queries],V,None),cutoff=96)
        unbounded=m._h8_c8_envelope(envelope(points,queries,V,None),cutoff=96)
        if transformed['status']=='QUALIFIED_CONDITIONAL_ONLY':
            for u,v in zip(unbounded['queries'],transformed['queries']):
                ck('large_exact_translation_invariance',tuple(z-offset for z in bounds(v['bounds']))==bounds(u['bounds']))
                ck('large_exact_tension_invariance',v['from_first']==u['from_first'] and v['to_last']==u['to_last'])
        else:
            ck('large_exact_translation_refused_safely',not transformed['queries'])
    # Binary64 exact interpretation of actual decoded numbers; no decimal inference.
    raw=envelope([(F(0),F(0)),(F(2),F(0))],[(F(1),F(0))],F(0))
    tiny=math.nextafter(0.0,1.0)
    raw['points'][1]['x']=tiny;raw['variation_bound']=tiny
    r=m._h8_c8_envelope(raw,cutoff=96)
    ck('subnormal_no_erasure',r['status']=='QUALIFIED_CONDITIONAL_ONLY' and bounds(r['queries'][0]['bounds'])==(F(0),F.from_float(tiny)))
    # No guessed variation if external source absent, high-precision arithmetic preserved,
    # and invalid support/availability packet should deny or raise typed validation error.
    valid=envelope([(F(0),F(0)),(F(2),F(1))],[(F(1),F(0))],F(1),F(1))
    bads=[
        ('variation_bool',lambda x:x.__setitem__('variation_bound',True)),
        ('variation_nan',lambda x:x.__setitem__('variation_bound',float('nan'))),
        ('variation_negative',lambda x:x.__setitem__('variation_bound',-1)),
        ('variation_too_small',lambda x:x.__setitem__('variation_bound','0.99')),
        ('lip_too_small',lambda x:x.__setitem__('lipschitz_bound','0.49')),
        ('future',lambda x:x.__setitem__('available_at_exclusive',97)),
        ('bool_avail',lambda x:x.__setitem__('available_at_exclusive',True)),
        ('no_independence',lambda x:x.__setitem__('variation_independence_declared',False)),
        ('no_lip_independence',lambda x:x.__setitem__('lipschitz_independence_declared',False)),
        ('schema',lambda x:x.__setitem__('schema','wrong')),
        ('unresolved_bound',lambda x:x.pop('variation_bound')),
        ('unknown',lambda x:x.__setitem__('unknown',42)),
        ('x_bool',lambda x:x['points'][0].__setitem__('x',True)),
        ('query_outside',lambda x:x['queries'][0].__setitem__('t','3')),
        ('order',lambda x:x['points'][0].__setitem__('t','3')),
        ('dup_t',lambda x:x['points'][0].__setitem__('t','2')),
        ('uncertain_point',lambda x:x['points'][0].__setitem__('x',{'lower':0,'upper':1})),
        ('provenance_empty',lambda x:x.__setitem__('variation_provenance',' ')),
        ('huge_exponent',lambda x:x.__setitem__('variation_bound','1e1000000')),
    ]
    for name, mutate in bads:
        req=copy.deepcopy(valid);mutate(req)
        rejected('envelope_invalid_'+name,lambda:m._h8_c8_envelope(req,cutoff=96))
    # Future marker is never emitted, even when invalid scalars would otherwise error.
    fut=copy.deepcopy(valid);fut['available_at_exclusive']=97;fut['points'][0]['x']='FUTURE_SECRET_X'
    try:
        r=m._h8_c8_envelope(fut,cutoff=96)
        ck('future_values_not_echoed_envelope','FUTURE_SECRET_X' not in json.dumps(r) and r.get('status')=='REFUSED')
    except (ValueError,TypeError,KeyError,OverflowError) as exc:
        ck('future_values_not_echoed_envelope','FUTURE_SECRET_X' not in str(exc))
def rejected(name,fn):
    try:
        r=fn()
        ck(name,not str(r.get('status','')).startswith(('AVAILABLE','QUALIFIED','CERTIFIED')),r)
    except (ValueError,TypeError,KeyError,OverflowError) as exc:ck(name,True,type(exc).__name__)
def packet(lo,hi,kind='dimension',provenance='sensor A',anchor=False):
    r=dict(kind=kind,estimand='declared geometry',unit='dimensionless',provenance=provenance,bound_status='declared_external_bound',lower=scalar(lo),upper=scalar(hi),available_at_exclusive=96)
    if anchor:r['independence_declared']=True
    return r
def reference(d,r,s='free_log_scale_coefficient'):
    return {'schema':'tlog-h8-reference-identifiability-v1','model_structure':s,'model_provenance':'declared symbolic construction','dimension':d,'anchor':r}
def references():
    rng=random.Random(SEED+1)
    for i in range(144):
        a,b=sorted([F(rng.randrange(0,20),4), F(rng.randrange(0,20),4)])
        c,d=sorted([F(rng.randrange(0,20),4), F(rng.randrange(0,20),4)])
        req=reference(packet(a,b),packet(c,d,anchor=True,provenance='separate B'))
        r=m._h8_c8_reference(req,cutoff=96)
        # Adapter for final output to be checked below.
        if i==0:
            details['reference_example']=r
        audit_reference_result(r,(a,b),(c,d),i)
    valid=reference(packet(F(3),F(4)),packet(F(5),F(6),anchor=True,provenance='separate B'))
    for name,mutate in [
        ('future',lambda x:x['anchor'].__setitem__('available_at_exclusive',97)),
        ('bound_bool',lambda x:x['anchor'].__setitem__('lower',True)),
        ('bound_nan',lambda x:x['anchor'].__setitem__('lower',float('nan'))),
        ('huge',lambda x:x['anchor'].__setitem__('lower','1e1000000')),
        ('lower_upper_inverted',lambda x:x['anchor'].__setitem__('lower',7)),
        ('negative_dimension',lambda x:x['dimension'].__setitem__('lower',-1)),
        ('schema',lambda x:x.__setitem__('schema','other')),
        ('unknown',lambda x:x.__setitem__('junk',True)),
        ('wrong_structure',lambda x:x.__setitem__('model_structure','arbitrary')),
        ('availability_bool',lambda x:x['anchor'].__setitem__('available_at_exclusive',True)),
    ]:
        req=copy.deepcopy(valid);mutate(req)
        try:
            r=m._h8_c8_reference(req,cutoff=96)
            ck('reference_invalid_'+name,not qualified_calibration(r),r)
        except (ValueError,TypeError,KeyError,OverflowError):ck('reference_invalid_'+name,True)
    for name,mutate in [
        ('no_independence',lambda x:x['anchor'].__setitem__('independence_declared',False)),
        ('same_provenance',lambda x:x['anchor'].__setitem__('provenance',x['dimension']['provenance'])),
        ('estimand_mismatch',lambda x:x['anchor'].__setitem__('estimand','different object')),
        ('unit_mismatch',lambda x:x['anchor'].__setitem__('unit','meters')),
        ('kind_mismatch',lambda x:x['anchor'].__setitem__('kind','log_scale_exponent')),
    ]:
        req=copy.deepcopy(valid);mutate(req)
        try:
            r=m._h8_c8_reference(req,cutoff=96)
            ck('reference_no_calibration_'+name,not qualified_calibration(r),r)
        except (ValueError,TypeError,KeyError,OverflowError):ck('reference_no_calibration_'+name,True)
    for structure, expected in [('fixed_scale_free_intercept','REFERENCE_NON_IDENTIFIABLE'),('fixed_log_scale_coefficient','REFERENCE_IDENTIFIABILITY_NOT_ESTABLISHED'),('unspecified','REFERENCE_IDENTIFIABILITY_NOT_ESTABLISHED')]:
        x=m._h8_c8_reference({'schema':'tlog-h8-reference-identifiability-v1','model_structure':structure,'model_provenance':'external model declaration'},cutoff=96)
        ck('other_reference_structure',x['alias']['status']==expected and not qualified_calibration(x),structure)
    # Algebraic reparameterization verified independently of calibration.
    for R in range(2,7):
        for S in range(2,7):
            for D in [F(1,7),F(4),F(13,5)]:
                for ell in [F(-3), F(0), F(2,7)]:
                    a,c=F(5,4),F(7,3)
                    ck('alias_reparameterization_exact',a*(D-R)*ell+c*ell==a*(D-S)*ell+(c+a*(S-R))*ell)
    req=copy.deepcopy(valid);req['anchor']['available_at_exclusive']=97;req['anchor']['lower']='FUTURE_SECRET_R'
    try:
        r=m._h8_c8_reference(req,cutoff=96)
        ck('future_values_not_echoed_reference','FUTURE_SECRET_R' not in json.dumps(r) and not qualified_calibration(r))
    except (ValueError,TypeError,KeyError,OverflowError) as exc:ck('future_values_not_echoed_reference','FUTURE_SECRET_R' not in str(exc))
def fixture(joint=False,missing=False,suffix=False):
    N=96
    backend='f3' if os.environ.get('S110_QA_BACKEND')=='f3' else 'native'
    vals=np.random.default_rng(SEED).normal(size=(4,N))
    axis=[2**53+i for i in range(N)]
    windows=[{'name':name,'start':start,'stop':N} for name,start in [('micro',48),('meso',24),('macro',0)]]
    if joint:
        names=('x','target','control','flux')
        rows=[{'name':name,'values':v.tolist(),'axis':axis.copy(),'axis_unit':'s','axis_provenance':'clock witness','value_unit':'V','source':'software fixture '+name,'group':'g','available_at_exclusive':list(range(1,N+1))} for name,v in zip(names,vals)]
        if missing:rows[3]['values'][2]=None
        if suffix:
            for row in rows: row['axis'].append('FUTURE_AXIS');row['values'].append('FUTURE_VALUE');row['available_at_exclusive'].append('FUTURE_AVAIL')
        return {'schema':'tlog-h8-multiflux-v1','axis':axis+(['FUTURE_AXIS'] if suffix else []),'axis_kind':'time','axis_unit':'s','axis_provenance':'clock witness','group':'g','order':'ordered','expected_step':1,'backend':backend,'cutoff':N,'windows':windows,'roles':{'axis':'x','target':'target','controls':['control'],'fluxes':['flux']},'members':rows,
            'profile_pairs':[{'from_role':'x','from_field':'DFA_Dim','to_role':'x','to_field':'Hurst'},{'from_role':'x','from_field':'Hurst','to_role':'x','to_field':'DFA_Dim'},{'from_role':'x','from_field':'Hurst','to_role':'flux','to_field':'Hurst'}]}
    v=vals[0].tolist()
    if missing:v[2]=None
    if suffix:v+=['FUTURE_VALUE'];axis+=['FUTURE_AXIS']
    return {'schema':'tlog-h8-v1','values':v,'axis':axis,'axis_kind':'time','axis_unit':'s','value_unit':'V','source':'software fixture','order':'ordered','expected_step':1,'clock_provenance':'clock witness','backend':backend,'cutoff':N,'windows':windows,'proxies':True}
def optin(joint=False):
    d=packet(F(3),F(4));a=packet(F(4),F(5),anchor=True,provenance='another declared witness')
    atlas={'schema':'tlog-h8-response-atlas-v1'}
    if joint: atlas['complementary_pairs']=[{'roles':['x','flux'],'basis':'declared distinct sources, external independence unverified'}]
    return {'schema':'tlog-h8-observability-v1',
        'envelope':envelope([(F(0),F(1)),(F(2),F(2)),(F(4),F(0))],[(F(1),F(3,2)),(F(3),F(2)),(F(4),F(0))],F(4),F(2)),
        'reference':reference(d,a),
        'atlas':atlas}
def ast_check():
    pa=ast.parse(PARENT.read_text());ca=ast.parse(CAND.read_text())
    def defs(t):
        return {s.name:ast.dump(s,include_attributes=False) for s in t.body if isinstance(s,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
    a,b=defs(pa),defs(ca)
    removed=sorted(set(a)-set(b))
    changed=sorted(k for k in a.keys()&b.keys() if a[k]!=b[k])
    added=sorted(set(b)-set(a))
    details['ast']={'parent_defs':len(a),'candidate_defs':len(b),'removed':removed,'changed':changed,'added':added}
    ck('old_top_level_definitions_not_removed',not removed,removed)
    allowed=lambda x:x.startswith(('_h8_','h8_')) or x in {'self_test','selftest','_run_unified_selftest','_v33_unified_selftest','main','unified_selftest','unified_cli','capabilities','_unified_capabilities','_unified_help','_unified_main'}
    unexpected=[x for x in changed if not allowed(x)]
    if unexpected:details['unexpected_old_ast_changes_requiring_explanation']=unexpected
    for name in ('THEORY_ORIGINAL','THEORY_V24','THEORY_SHA256_V14_REF','THEORY_SHA256_PROVIDED','V25_BATTERY_NAMES','V25_BATTERY_CLASSES','H8_THEORY_REFERENCE_SHA256'):
        ck('theory_and_field_contract_bytes_'+name, getattr(p,name)==getattr(m,name),name)
    for name in ('_h8_battery','_h8_window_report','_h8_null_family','_h8_internal_support','_h8_joint_signed_profiles','_h8_axis_support','_h8_representation'):
        ck('core_estimator_and_qualification_ast_unchanged',a.get(name)==b.get(name),name)
    ck('registry_all_fields_exact',p.h8_registry()==m.h8_registry() and len(m.h8_registry()['fields'])==29)
def run_cli(args, cwd, timeout=180):
    return subprocess.run([sys.executable,str(CAND),*args],cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
def test_atlas(report,old,joint):
    obs=report['observability']
    atlas=obs['atlas']
    ck('atlas_report_schema',atlas['schema']=='tlog-h8-response-atlas-result-v1',atlas.get('schema'))
    profiles=atlas['profiles']
    details['atlas_joint_sample' if joint else 'atlas_single_sample']={k:v for k,v in atlas.items() if k not in ('profiles','field_registry','cross_field_profiles','roles','orientation_profiles','all_role_sign_vectors')}
    if profiles:details['atlas_joint_profile' if joint else 'atlas_single_profile']=profiles[0]
    ck('atlas_retains_data',len(profiles)>0)
    if joint:
        oldpf=old['signed_profiles']
        def key(x):return tuple(x.get(k) for k in ('role_name','from_window','to_window','representation','field'))
        indexed={key(x):x for x in oldpf}
        ck('atlas_joint_profile_count',len(profiles)==len(oldpf))
        for rec in profiles:
            ref=indexed.get(key(rec))
            if not ref:
                ck('atlas_matched_source_profile',False,rec);continue
            ck('atlas_matched_source_profile',all(rec.get(k)==ref.get(k) for k in ('sign','delta','values','unit','status','statuses','h8_class')),key(rec))
            signval=rec.get('sign')
            if signval is not None and rec['delta'] is not None:
                ck('atlas_direction',signval==((rec['delta']>0)-(rec['delta']<0)),key(rec))
            ck('atlas_no_fixed_estimand',rec.get('fixed_internal_estimand_certified',False) is False)
            ck('atlas_endpoint_mask_count',len(rec.get('endpoints',[]))==2)
        pairs=atlas.get('cross_field_profiles',[])
        ck('atlas_explicit_pair_count',len(pairs)==len(old['explicit_cross_field_profiles']))
        for rec in pairs:
            ref=next((r for r in old['explicit_cross_field_profiles'] if all(rec.get(k)==r.get(k) for k in ('from_role','to_role','from_field','to_field','from_window','to_window','representation'))),None)
            ck('atlas_cross_field_signs_unchanged',ref is not None and rec['signs']==ref['signs'],rec)
        comp=atlas.get('complementary_pairs',[])
        ck('complementarity_not_inferred',len(comp)==1 and not comp[0].get('verified',False),comp)
    else:
        win={w['name']:w for w in old['windows']}
        for rec in profiles:
            x=win[rec['from_window']]['representations'][rec['representation']]['fields'][rec['field']]
            y=win[rec['to_window']]['representations'][rec['representation']]['fields'][rec['field']]
            ck('atlas_single_typed_source_values',rec['values']==[x['value'],y['value']] and rec['statuses']==[x['status'],y['status']],rec['field'])
            if rec.get('sign') is not None and rec.get('delta') is not None:
                ck('atlas_single_sign_exact',rec['sign']==((rec['delta']>0)-(rec['delta']<0)),rec['field'])
    ck('atlas_reference_4_fixed',atlas.get('reference_4_unchanged') is True)
def integration():
    for joint in (False,True):
        req=fixture(joint=joint)
        op=normalized(p,p.h8_analyze(req))
        oc=normalized(m,m.h8_analyze(req))
        ck('old_route_nonregression',stripversion(op)==stripversion(oc),joint)
        augmented={**req,'observability':optin(joint)}
        r=normalized(m,m.h8_analyze(augmented))
        # Preserve old result unchanged, not only existing estimators.
        copyr={k:v for k,v in r.items() if k!='observability'}
        ck('optin_preserves_legacy_report',copyr==oc,joint)
        ck('new_contract_in_result','observability' in r,joint)
        if 'observability' in r:
            test_atlas(r,oc,joint)
            suffix={**fixture(joint=joint,suffix=True),'observability':optin(joint)}
            rr=normalized(m,m.h8_analyze(suffix))
            ck('suffix_ignored_new_contract',rr==r,joint)
            # New observability must never change the legacy reference value.
            if not joint:ck('historical_reference_still_4',r['references']['historical_reference']['value']==4)
            else:ck('historical_reference_still_4',all(q['analysis']['references']['historical_reference']['value']==4 for q in r['role_reports'].values()))
    # Unordered cross-section cannot acquire chronology or qualified native deltas
    # from row order; preserve descriptions and unavailable fields separately.
    req=fixture()
    req.update(axis_kind='unordered',order='unordered',axis_unit='declared unordered coordinate')
    req.pop('expected_step');req.pop('clock_provenance')
    req['observability']={'schema':'tlog-h8-observability-v1','atlas':{'schema':'tlog-h8-response-atlas-v1'}}
    ur=normalized(m,m.h8_analyze(req))
    atlas=ur['observability']['atlas']
    ck('unordered_never_chronology_inferred',atlas['chronology_inferred'] is False and atlas['temporal_lead_estimated'] is False and atlas['delay_estimated'] is False)
    ck('unordered_mask_preserved',all(x.get('qualified_native_delta') is None for x in atlas['profiles']))
    for x in atlas['profiles']:
        ck('unordered_no_temporal_lead',x['temporal_lead_estimated'] is False and x['direction_meaning']=='DECLARED_WINDOW_ORDER_ONLY_NOT_LEAD_OR_CAUSALITY')
    # Explicit C7 null on a separate old report; opt-in must preserve numeric null
    # outcomes exactly, while never promoting them to pairwise calibration.
    nr=fixture();nr['nulls']=[{'model':'permutation','hypothesis':'declared software fixture only','B':2,'seed':7}]
    prior=normalized(m,m.h8_analyze(nr))
    nr['observability']={'schema':'tlog-h8-observability-v1','atlas':{'schema':'tlog-h8-response-atlas-v1'}}
    actual=normalized(m,m.h8_analyze(nr))
    ck('old_C7_nonempty_null_unchanged',{k:v for k,v in actual.items() if k!='observability'}==prior)
    at=actual['observability']['atlas']
    ck('no_pair_null_inferred',at['pair_null_calibrated'] is False)
    for x in at['profiles']:
        ck('existing_per_field_null_status_copied',all(len(v['C7']['families'])==1 and v['C7']['families'][0]['model']=='permutation' for v in x['endpoints']),x['field'])
    # Missing explicit cutoff should not permit external stale assertions.
    req=fixture(); req.pop('cutoff');req['observability']=optin()
    try:
        r=m.h8_analyze(req)
        ck('observability_cutoff_required',r['observability'].get('status')=='REFUSED',r['observability'])
    except ValueError:ck('observability_cutoff_required',True)
    # Refused joint support must not be revived by atlas.
    req={**fixture(joint=True,missing=True),'observability':optin(True)}
    r=normalized(m,m.h8_analyze(req))
    ck('missing_not_revived',r.get('status')!='AVAILABLE_JOINT_DESCRIPTIVE_ONLY',r.get('status'))
    if 'observability' in r:
        atlas=r['observability'].get('atlas',{})
        ck('missing_atlas_not_revived',not atlas.get('profiles'),atlas.get('status'))
def cli():
    with tempfile.TemporaryDirectory(prefix='s110qa-') as tmp:
        root=Path(tmp);standalone=root/'standalone';standalone.mkdir()
        local=standalone/CAND.name;shutil.copyfile(CAND,local)
        req={**fixture(),'observability':optin()}
        config=root/'request.json';config.write_text(json.dumps(req))
        result=subprocess.run([sys.executable,str(local),'--h8','--input',str(config),'--figures-dir',str(root/'fig1')],cwd=standalone,capture_output=True,timeout=180)
        ck('standalone_cli_success',result.returncode==0,result.stderr.decode()[-1000:])
        if result.returncode!=0:return
        report=json.loads(result.stdout)
        ck('cli_json_strict',json.dumps(report,allow_nan=False) is not None)
        figures=root/'fig1'
        manifest=json.loads((figures/'MANIFEST.json').read_text())
        snapshot=normalized(m,m.h8_analyze(req))
        # H8 stdout JSON canonical semantics, exact repeat.
        ck('cli_stdout_matches_api',report==snapshot)
        payload=json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False,sort_keys=True)+'\n'
        ck('render_manifest_json_hash',manifest['report_sha256']==hashlib.sha256(payload.encode()).hexdigest())
        for f in manifest['files']:
            path=figures/f['name']
            ck('render_name_safe',Path(f['name']).name==f['name'] and path.is_file(),f)
            ck('render_manifest_integrity',sha(path)==f['sha256'] and path.stat().st_size==f['bytes'],f)
            parsed=ET.parse(path)
            ck('svg_xml_valid',parsed.getroot().tag.endswith('svg'))
            ck('svg_no_link_or_script',not any(z.tag.split('}')[-1] in {'script','foreignObject','image','a'} or any('href' in k.lower() for k in z.attrib) for z in parsed.getroot().iter()))
        ck('observability_figures_added',len(manifest['files'])>len(p._h8_svg_pages(p.h8_analyze(fixture()))),[x['name'] for x in manifest['files']])
        again=run_cli(['--h8','--input',str(config),'--figures-dir',str(root/'fig2')],root)
        ck('svg_replay_cli_success',again.returncode==0,again.stderr.decode()[-1000:])
        if again.returncode==0:
            ck('svg_byte_replay',all((root/'fig2'/f.name).read_bytes()==f.read_bytes() for f in figures.iterdir()))
            ck('svg_stdout_replay',again.stdout==result.stdout)
        original=config.read_bytes()
        out=root/'existing.json';out.write_bytes(b'keep me')
        symlink=root/'link';symlink.symlink_to(figures,target_is_directory=True)
        for name,args in [
            ('input_alias',['--output',str(config)]),
            ('existing_output',['--output',str(out)]),
            ('existing_figures',['--figures-dir',str(figures)]),
            ('symlink_parent',['--figures-dir',str(symlink/'new')]),
            ('traversal',['--figures-dir',str(root/'fig1'/'..'/'new')]),
            ('json_inside_svg',['--output',str(root/'newfig'/'report.json'),'--figures-dir',str(root/'newfig')]),
        ]:
            res=run_cli(['--h8','--input',str(config),*args],root)
            ck('cli_path_protection_'+name,res.returncode!=0,res.stdout[:500])
            ck('cli_input_unchanged',config.read_bytes()==original)
            ck('cli_existing_output_unchanged',out.read_bytes()==b'keep me')
        # Strict CLI --verify check performed in standalone directory.
        vr=subprocess.run([sys.executable,str(local),'--verify'],cwd=standalone,capture_output=True,timeout=180)
        ck('standalone_verify_success',vr.returncode==0,vr.stderr.decode()[-1000:])
        try: details['verify']=json.loads(vr.stdout)
        except ValueError:details['verify_stdout']=vr.stdout.decode()[-2000:]
        ck('verify_json',isinstance(details.get('verify'),dict))
def qualified_calibration(r):
    return r.get('independent_calibration',{}).get('status')=='CONDITIONAL_ON_DECLARED_BOUNDS'
def audit_reference_result(r,D,R,i):
    d0,d1=D;r0,r1=R
    ck('reference_conditional_only',r['status']=='AVAILABLE_CONDITIONAL' and qualified_calibration(r),i)
    ck('reference_alias_exact_declared',r['alias']['status']=='REFERENCE_NON_IDENTIFIABLE' and r['alias']['all_real_references_aliased'] is True,i)
    ck('reference_original_unchanged',r['historical_reference']['value']==4 and r['reference_4_unchanged'] and not r['automatic_substitution_of_4'] and not r['automatic_calibration_on_target'])
    ck('reference_no_physical_certificate',r['physical_qualification']=='NOT_ESTABLISHED' and r['causal_inference']=='NOT_ESTABLISHED' and r['prediction_validated'] is False)
    ck('reference_declarations_unverified',not any(v for k,v in r['C8'].items() if k.endswith('_verified')))
    for ref in r['fixed_reference_comparisons']:
        vals=[d-ref['reference'] for d in D]
        actual=tuple(map(F,ref['slope_interval']))
        ck('fixed_reference_exact',actual==(min(vals),max(vals)),(i,ref))
        ck('fixed_reference_sign',ref['sign_if_log_scale_positive']==refsign(*actual),ref)
    anchor=r['independent_calibration']
    corners=[x-y for x in D for y in R];target=(min(corners),max(corners))
    actual=tuple(map(F,anchor['slope_interval']))
    ck('calibration_corner_exact',actual==target,(i,actual,target))
    ck('calibration_sign_exact',anchor['sign_if_log_scale_positive']==refsign(*target) and anchor['sign_if_log_scale_negative']==refsign(-target[1],-target[0]),anchor)
    ck('reference_no_selection',anchor['candidate_intersections']==[r for r in range(2,7) if r0<=r<=r1] and anchor['anchor_selected'] is None and not anchor['automatic_substitution_of_4'])
def refsign(lo,hi):
    return 'POSITIVE' if lo>0 else 'NEGATIVE' if hi<0 else 'ZERO' if hi==lo==0 else 'INDETERMINATE'

# Main stages independent of output format; every failure retained in JSON.
STAGES=[('ast',ast_check),('envelopes',envelopes),('references',references),('integration',integration),('cli',cli)]
mode=os.environ.get('S110_QA_MODE','all')
if mode=='math':STAGES=STAGES[:3]
elif mode=='integration':STAGES=STAGES[3:]
elif mode!='all':raise ValueError('Unknown S110_QA_MODE')
for name,fn in STAGES:
    sec(name,fn)
    print('stage',name,'checks',sum(counts.values()),'failures',len(failures),file=sys.stderr,flush=True)
result={'candidate_sha256':sha(CAND),'parent_sha256':sha(PARENT),'protocol_sha256':sha(ROOT/'protocol.json'),'total_assertions':sum(counts.values()),'checks':dict(sorted(counts.items())),'failures':failures,'details':details,'status':'PASS' if not failures else 'FAIL'}
OUT.write_text(json.dumps(result,indent=2,ensure_ascii=False,sort_keys=True)+'\n')
print(json.dumps({'candidate_sha256':result['candidate_sha256'],'total_assertions':result['total_assertions'],'status':result['status'],'failures':failures[:16]},indent=2))
if failures:sys.exit(1)
