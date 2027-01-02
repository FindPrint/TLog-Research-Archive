#!/usr/bin/env python3
"""Independent S120-A adversarial review, using Fraction/set oracle only."""
import os
for v in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']: os.environ[v]='1'
import argparse,collections,copy,hashlib,importlib.util,itertools,json,random,subprocess,sys,tempfile
from fractions import Fraction
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent.parent
PARENT=ROOT/'s117/E/public/TLog_V3_6_0_Universel_Candidate.py'
DEFAULT=ROOT/'s120/A/TLog_V3_6_1_Universel_Candidate.py'
FLAGS=['finite_catalog_scope_complete_declared','observation_bounds_valid_declared','exact_rectangular_predictions_declared','outer_envelopes_valid_declared','joint_cartesian_feasibility_declared']
CHECK=collections.Counter(); FAIL=[]; STATUSES=collections.Counter(); CASES=collections.Counter()
def ck(k,b,detail=None):
    CHECK[k]+=1
    if not b: FAIL.append({'test':k,'detail':detail})
def load(p,name):
    spec=importlib.util.spec_from_file_location(name,p); m=importlib.util.module_from_spec(spec); sys.modules[name]=m; spec.loader.exec_module(m); return m
def decl(): return {'schema':'tlog-finite-inverse-certificate-v1','scope':'DECLARED_FINITE_RECTANGULAR_CATALOG_ONLY','provenance':'independent review exact arithmetic fixture','scope_description':'finite mathematical Cartesian rectangle',**{f:True for f in FLAGS}}
def coord(k,kind='numeric'):
    return {'id':k,'level':'independent','scale':'declared','role':'probe','field':None,'backend':'external','quantity_type':'mathematical test','unit':'unitless','kind':kind,'support':'analytically declared finite rectangle'}
def packet(bounds,f='robust_exact',kind='numeric',outer=None):
    p={'status':'not_established' if f=='unexamined' else 'declared_bound','provenance':'separate exact construction','fidelity':f}
    key='bounds' if kind=='numeric' else 'categories'
    if bounds is not None:p[key]=bounds
    if outer is not None:p['outer_envelope']={'provenance':'outer construction',key:outer}
    return p
def obs(bounds,kind='numeric',at=20,res=True):
    p={'status':'declared_bound','provenance':'fixed exact fixture','available_at_exclusive':at,'resolution_declared':res,'independence_declared':False}
    p['bounds' if kind=='numeric' else 'categories']=bounds; return p
def make(states=('R','F','D','U'),labels=('a','a','b','a'),multi=False):
    # R exact overlap, F outer overlap, D exact disjoint, E outer disjoint, U unexamined.
    s={'R':packet([0,1],outer=[-1,2]),'F':packet([-1,2],'fast_outer_envelope'),'D':packet([2,3]),'E':packet([2,4],'fast_outer_envelope'),'U':packet(None,'unexamined')}
    rr=[{'id':str(i),'labels':{'q':labels[i],'mechanism':str(i)},'predictions':{'x':copy.deepcopy(s[z]),'category':packet(['c'] if i%2==0 else ['c','d'],kind='categorical'),'probe':packet([i,i+1])}} for i,z in enumerate(states)]
    out={'schema':'tlog-finite-inverse-v1','cutoff_exclusive':20,'certificate_contract':decl(),'catalog':{'id':'review','provenance':'controlled analytic','available_at_exclusive':0,'frozen_before_observation_declared':True,'hypotheses':rr},'coordinates':[coord('x'),coord('category','categorical'),coord('probe')],'observations':{'x':obs([1,1]),'category':obs(['c'],kind='categorical')},'questions':['mechanism','q'],'views':[{'id':'x','coordinates':['x'],'extends':[]},{'id':'both','coordinates':['category'],'extends':['x']},{'id':'local','coordinates':['category'],'extends':[]}], 'mc':{'seed':120041,'draws':1},'acquisition_candidates':['probe']}
    return out
def overlaps(a,b,k):
    """Independently parse exact JSON numbers; Fraction(float) is exact binary."""
    if k=='numeric': return max(Fraction(a[0]),Fraction(b[0]))<=min(Fraction(a[1]),Fraction(b[1]))
    return bool(set(a)&set(b))
def bound(p,k): return p['bounds' if k=='numeric' else 'categories']
def status_set(a,b,q,blocked=False):
    if blocked:return 'ABSTAIN_UNVALIDATED_DECLARATIONS',None
    if not b:return 'CONDITIONAL_CATALOG_REFUTED',None
    ql={q[h] for h in a}; qu={q[h] for h in b}
    if len(ql)>1:return 'CONDITIONAL_PROVEN_LABEL_AMBIGUITY',None
    if a and len(qu)==1:return 'CONDITIONAL_UNIQUE_LABEL',next(iter(qu))
    if not a: return 'NO_EXACT_COMPATIBILITY_WITNESS',None
    return 'CONDITIONAL_LABEL_UNDETERMINED',None
def oracle(r):
    flags=r['certificate_contract']; kind={c['id']:c['kind'] for c in r['coordinates']}; rows={x['id']:x for x in r['catalog']['hypotheses']}
    blocked=not all(flags[k] for k in FLAGS) or not r['catalog']['frozen_before_observation_declared']
    def included(v):
        d={x['id']:x for x in r['views']}; x=d[v]
        return set(x['coordinates']).union(*(included(k) for k in x['extends']))
    results={}
    for v in r['views']:
        vid=v['id']; L=set(); U=set(); details={}
        for h,row in rows.items():
            coords=included(vid); excluded=[]; unavailable=[]
            for c in coords:
                o=r['observations'].get(c); p=row['predictions'].get(c)
                if not o or o['available_at_exclusive']>r['cutoff_exclusive'] or not o['resolution_declared'] or o['status']!='declared_bound' or not p or p['status']!='declared_bound' or not flags[FLAGS[1]]:
                    unavailable.append(c); continue
                f=p['fidelity']
                if (f=='robust_exact' and not flags[FLAGS[2]]) or (f=='fast_outer_envelope' and not flags[FLAGS[3]]):
                    unavailable.append(c);continue
                if not overlaps(bound(o,kind[c]),bound(p,kind[c]),kind[c]):
                    excluded.append(c)
                elif f!='robust_exact' or not flags[FLAGS[4]]:
                    unavailable.append(c)
            if not excluded:
                U.add(h)
                if not unavailable:L.add(h)
            details[h]=(set(excluded),set(unavailable))
        qq={}
        for q in r['questions']:
            qmap={h:x['labels'][q] for h,x in rows.items()}
            lower={qmap[i] for i in L}; upper={qmap[i] for i in U}
            st,ans=status_set(L,U,qmap,blocked)
            qq[q]=(st,ans,lower,upper)
        results[vid]=(L,U,qq,details)
    return results
def evaluate(m,r,tag):
    CASES[tag]+=1
    o=oracle(r)
    try: got=m.finite_inverse_catalog(r)
    except Exception as e:
        ck('valid_catalog_executes',False,{'case':tag,'exception':str(e),'request':r}); return
    ck('valid_catalog_executes',True)
    ck('no_top_physical',got['physical_qualification']=='NOT_ESTABLISHED' and got['causal_inference']=='NOT_ESTABLISHED' and got['posterior_probability'] is None)
    ck('not_independently_verified',got['certificate_contract']['declarations_independently_verified'] is False)
    sampled=set(got.get('mc_diagnostic',{}).get('sampled_catalog_ids',[]))
    if 'mc' in r:
        expected=sorted(sorted([h['id'] for h in r['catalog']['hypotheses']],key=lambda h:(hashlib.sha256((str(r['mc']['seed'])+'\0'+h).encode()).hexdigest(),h))[:r['mc']['draws']])
        ck('deterministic_mc_rank',sorted(sampled)==expected)
        ck('MC_diagnostic_only',not got['mc_diagnostic']['used_to_prune'] and not got['mc_diagnostic']['probability_estimated'] and not got['mc_diagnostic']['certificate_uses_mc'])
    for vid,(l,u,qs,details) in o.items():
        w=got['views'][vid]
        ck('L_matches_oracle',set(w['fully_tested_compatible_ids'])==l,{'case':tag,'view':vid,'expected':sorted(l),'actual':w['fully_tested_compatible_ids']})
        ck('U_matches_oracle',set(w['not_excluded_ids'])==u,{'case':tag,'view':vid,'expected':sorted(u),'actual':w['not_excluded_ids']})
        ck('L_subset_U',l<=u)
        ck('view_counts',(w['finite_set_certificate']['lower_count'],w['finite_set_certificate']['upper_count'])==(len(l),len(u)))
        for q,(st,ans,lo,up) in qs.items():
            c=w['questions'][q]['conditional_certificate']; STATUSES[c['status']]+=1
            ck('logical_status',c['status']==st,{'case':tag,'view':vid,'question':q,'actual':c,'expected':st})
            ck('answer',c['answer']==ans)
            ck('projection',set(c['lower_labels'])==lo and set(c['upper_labels'])==up)
            ck('no_physical_causal_posterior',c['physical_certification'] is False and c['causal_certification'] is False and c['posterior_probability'] is None)
        for a in w['all_hypotheses']:
            ex,un=details[a['id']]
            ck('marginal_disjunction',set(a['disjoint_coordinates'])==ex)
            ck('unresolved_partition',{x['id'] for x in a['unresolved_coordinates']}==un)
        if 'mc' in r:
            mc=got['mc_diagnostic']['views'][vid]
            ck('MC_L_coverage',set(mc['sample_lower_robust_witness_ids'])==l&sampled and set(mc['missed_lower_robust_witness_ids'])==l-sampled)
            ck('MC_U_coverage',set(mc['sample_not_excluded_ids'])==u&sampled and set(mc['missed_exact_not_excluded_ids'])==u-sampled)
    return got
def must_refuse(m,r,tag):
    CASES['malformed']+=1
    try:
        m.finite_inverse_catalog(r); ck('invalid_refused',False,tag)
    except (ValueError,TypeError,KeyError,OverflowError):ck('invalid_refused',True)
    except Exception as e:ck('unexpected_exception',False,{'case':tag,'type':type(e).__name__,'message':str(e)})
def permute(r):
    r=copy.deepcopy(r)
    for key in ['coordinates','views','questions','acquisition_candidates']:r[key].reverse()
    r['catalog']['hypotheses'].reverse()
    for v in r['views']:
        v['coordinates'].reverse();v['extends'].reverse()
    return r
def legacy(r):
    q=copy.deepcopy(r);q.pop('certificate_contract')
    for row in q['catalog']['hypotheses']:
        for p in row['predictions'].values():p.pop('fidelity');p.pop('outer_envelope',None)
    return q
def run(candidate,output):
    m=load(candidate,'s120_independent_candidate'); old=load(PARENT,'s120_independent_parent')
    ck('parent_hash',hashlib.sha256(PARENT.read_bytes()).hexdigest()=='4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a')
    for s in itertools.product('RFDEU',repeat=4):
        for labels in [('a','a','a','a'),('a','a','b','b'),('a','b','c','d')]:
            evaluate(m,make(s,labels),'exhaustive_fidelities')
    # Exact signed affine and discrete polynomial convolution rectangle fixtures; full E generated separately.
    rng=random.Random(120041)
    for family in ('affine','convolution'):
        for repeat in range(96):
            r=make(); states=[]; full={}
            # Each coordinate is an independent parameter interval, not a shared nuisance.
            for i,h in enumerate(r['catalog']['hypotheses']):
                k=rng.randint(-3,3); d=rng.randint(-2,2)
                if family=='affine': x=2*k-3*d
                else:x=sum(a*b for a,b in zip([1,k,d], [d,-2,3]))
                exact=[x,x+rng.randint(0,3)]
                cat=['c' if (x+i)%2 else 'd']; full[h['id']]={'x':exact,'category':cat}
                typ=rng.choice(['robust_exact','fast_outer_envelope','unexamined'])
                h['predictions']['x']=packet(exact if typ=='robust_exact' else [exact[0]-1,exact[1]+1] if typ=='fast_outer_envelope' else None,typ)
                h['predictions']['category']=packet(cat,kind='categorical')
            y=rng.randint(-5,5);r['observations']['x']=obs([y,y+1])
            got=evaluate(m,r,family)
            if got:
                for vid in ['x','both','local']:
                    dims={'x':['x'],'both':['x','category'],'local':['category']}[vid]
                    E={h for h,x in full.items() if all(overlaps(x[c],bound(r['observations'][c],'numeric' if c=='x' else 'categorical'),'numeric' if c=='x' else 'categorical') for c in dims)}
                    v=got['views'][vid]; L=set(v['fully_tested_compatible_ids']);U=set(v['not_excluded_ids']);ck('actual_E_sandwich',L<=E<=U)
                    for question in r['questions']:
                        cert=v['questions'][question]['conditional_certificate']; qmap={h['id']:h['labels'][question] for h in r['catalog']['hypotheses']}; image={qmap[h] for h in E}
                        if cert['status']=='CONDITIONAL_UNIQUE_LABEL':ck('actual_E_unique',image=={cert['answer']})
                        if cert['status']=='CONDITIONAL_PROVEN_LABEL_AMBIGUITY':ck('actual_E_ambiguous',len(image)>=2)
                        if cert['status']=='CONDITIONAL_CATALOG_REFUTED':ck('actual_E_refuted',not E)
    for mask in itertools.product([False,True],repeat=5):
        r=make(('R','F','D','E'));r['certificate_contract'].update(zip(FLAGS,mask))
        for freeze in (True,False):
            r['catalog']['frozen_before_observation_declared']=freeze
            evaluate(m,r,'declaration_mask')
    r=make(('R','F','D','E'));r['observations']['category']=obs({'malformed_future':'DO_NOT_ECHO'},kind='categorical',at=21)
    a=evaluate(m,r,'future');r['observations']['category']['categories']={'different':'future'};b=evaluate(m,r,'future')
    ck('future_payload_noninterference',a==b)
    r['observations']['category']=obs(['d'],kind='categorical',res=False);evaluate(m,r,'resolution')
    r['observations'].pop('category');evaluate(m,r,'missing_obs')
    r=make(('R','R','R','R'),('a','a','b','a'));r['catalog']['hypotheses'][0]['predictions'].pop('category');evaluate(m,r,'missing_pred')
    # Decimal vs binary: decimal "0.1" != binary JSON 0.1, exact closed equality.
    r=make(('R','R','R','R'))
    r['observations']['x']=obs(['0.1','0.1'])
    for i,p in enumerate([['0.1','0.1'],[0.1,0.1],['0.099999999999999999999','0.1'],['0.100000000000000000001','0.2']]):
        r['catalog']['hypotheses'][i]['predictions']['x']=packet(p)
    ex=evaluate(m,r,'exact_fraction')
    ck('exact_closed_endpoints',ex['views']['x']['not_excluded_ids']==['0','2'])
    # Marginals can overlap while shared nuisance disallows joint observation; declared false protects.
    r=make(('R','R','R','R'),('yes','yes','yes','yes'))
    r['certificate_contract'][FLAGS[4]]=False
    r['coordinates'][1]=coord('category');r['observations']['category']=obs([1,1])
    for h in r['catalog']['hypotheses']:h['predictions']['category']=packet([0,1])
    ex=evaluate(m,r,'joint_shared_nuisance');ck('no_joint_witness',not ex['views']['both']['fully_tested_compatible_ids'])
    # Disjoint marginal still excludes despite false Cartesian declaration.
    r['observations']['x']=obs([9,10]);ex=evaluate(m,r,'joint_disjoint');ck('marginal_exclusion_retained',not ex['views']['both']['not_excluded_ids'])
    # Malformed contract/packet and duplicate names.
    b=make()
    variants=[]
    for f in FLAGS:
        for val in [1,'true',None]:
            x=copy.deepcopy(b);x['certificate_contract'][f]=val;variants.append((f+repr(val),x))
    for v in [False,0,'true',None]:
        if v is not False:
            x=copy.deepcopy(b);x['catalog']['frozen_before_observation_declared']=v;variants.append(('frozen'+repr(v),x))
    for attr,val in [('schema','other'),('scope','physical'),('provenance',''),('scope_description',None)]:
        x=copy.deepcopy(b);x['certificate_contract'][attr]=val;variants.append((attr,x))
    for pred in [packet([0,1],outer=[0,.9]),packet(['c'],kind='categorical',outer=['d']),packet([1,0]),packet([float('nan'),1]),packet([True,1]),packet([0,1],'unexamined'),packet(None,'robust_exact')]:
        x=copy.deepcopy(b);cid='category' if 'categories' in pred else 'x';x['catalog']['hypotheses'][0]['predictions'][cid]=pred;variants.append(('invalid packet '+str(pred),x))
    x=copy.deepcopy(b);x['catalog']['hypotheses'][0]['predictions']['x'].pop('fidelity');variants.append(('missing fidelity',x))
    x=legacy(b);x['catalog']['hypotheses'][0]['predictions']['x']['fidelity']='robust_exact';variants.append(('fidelity outside optin',x))
    x=copy.deepcopy(b);x['catalog']['hypotheses'].append(x['catalog']['hypotheses'][0]);variants.append(('duplicate hypothesis',x))
    x=copy.deepcopy(b);x['coordinates'].append(x['coordinates'][0]);variants.append(('duplicate coordinate',x))
    x=copy.deepcopy(b);x['views'].append(x['views'][0]);variants.append(('duplicate view',x))
    x=copy.deepcopy(b);x['questions'].append('q');variants.append(('duplicate question',x))
    x=copy.deepcopy(b);x['catalog']['hypotheses'][0]['predictions']['category']=packet(['c','c'],kind='categorical');variants.append(('duplicate category',x))
    x=copy.deepcopy(b);x['catalog']['available_at_exclusive']=21;variants.append(('future catalog',x))
    x=copy.deepcopy(b);x['observations']['x']['resolution_declared']='yes';variants.append(('truthy resolution',x))
    x=copy.deepcopy(b);x['coordinates'][0].update(field='Higuchi',backend='native',kind='categorical');variants.append(('wrong historical kind',x))
    # Output budget over 131072, before decoding 8193 rows. One view/16 questions.
    x=copy.deepcopy(b);x['questions']=[str(i) for i in range(16)];x['views']=x['views'][:1];x['catalog']['hypotheses']=[{'id':str(i),'labels':{q:'x' for q in x['questions']},'predictions':{}} for i in range(8193)];variants.append(('certificate output budget',x))
    for tag,r in variants:must_refuse(m,r,tag)
    r=make();a=evaluate(m,r,'permutation');b=evaluate(m,permute(r),'permutation');ck('input_order_invariance',a==b)
    r['mc']['seed']+=1;c=evaluate(m,r,'MC_seed_change')
    ck('MC_not_changes_logical_views',a['views']==c['views'])
    # Acquisition disjoint counts against independent arithmetic, qualified observations omitted.
    r=make(('R','R','F','U'),('a','b','a','b'))
    r['catalog']['hypotheses'][0]['predictions']['probe']=packet([0,0])
    r['catalog']['hypotheses'][1]['predictions']['probe']=packet([1,2],'fast_outer_envelope')
    r['catalog']['hypotheses'][2]['predictions']['probe']=packet([0,1],'fast_outer_envelope')
    r['catalog']['hypotheses'][3]['predictions'].pop('probe')
    g=evaluate(m,r,'acquisition');d=g['acquisition_diagnostic']['views']['x']['candidates'][0]
    ck('acquisition_pairwise_no_overlap_claim',d['candidate_pairs']==6 and d['disjoint_pairs']==1 and d['unresolved_pairs']==3,d)
    # Legacy API and CLI exact. H8 includes version metadata, compare inverse report and rest except version field.
    legacy_cases=[legacy(make(s)) for s in [('R','F','D','E'),('D','D','D','D'),('U','U','U','U')]]
    for r in legacy_cases:ck('legacy_API_exact',old.finite_inverse_catalog(r)==m.finite_inverse_catalog(r))
    def cli(p,raw,route='--inverse-catalog'):
        with tempfile.TemporaryDirectory(dir=HERE) as d:
            f=Path(d)/'in.json'; f.write_text(raw)
            return subprocess.run([sys.executable,str(p),route,'--input',str(f)],capture_output=True,timeout=120)
    raw=json.dumps(legacy_cases[0]);p=cli(PARENT,raw);q=cli(candidate,raw)
    ck('legacy_cli_exact',p.returncode==q.returncode==0 and p.stdout==q.stdout)
    raw=json.dumps(make()); p=cli(candidate,raw)
    ck('optin_cli_equals_API',p.returncode==0 and json.loads(p.stdout)==m.finite_inverse_catalog(make()))
    raw=raw.replace('"scope": "DECLARED_FINITE_RECTANGULAR_CATALOG_ONLY"','"scope": "PHYSICAL", "scope": "DECLARED_FINITE_RECTANGULAR_CATALOG_ONLY"')
    ck('CLI_duplicate_JSON_refused',cli(candidate,raw).returncode!=0)
    raw=json.dumps(make()).replace('"bounds": [0, 1]','"bounds": [NaN, 1]',1)
    ck('CLI_nonfinite_JSON_refused',cli(candidate,raw).returncode!=0)
    h8=json.loads((ROOT/'s120/C/public/integration/h8.json').read_text())
    a=old.h8_analyze(h8);b=m.h8_analyze(h8)
    ck('H8_legacy_inverse_exact',a['observability']['inverse_catalog']==b['observability']['inverse_catalog'])
    # actual coupled H8 support + opt-in same standalone output
    r=make(); r['cutoff_exclusive']=h8['cutoff']
    for o in r['observations'].values():o['available_at_exclusive']=h8['cutoff']
    h8['observability']['inverse_catalog']=r
    b=m.h8_analyze(h8)
    ck('H8_optin_equal_standalone',b['observability']['inverse_catalog']==m.finite_inverse_catalog(r))
    # Exact result summary and witness failures. 
    res={'candidate_sha256':hashlib.sha256(candidate.read_bytes()).hexdigest(),'checks':dict(CHECK),'total':sum(CHECK.values()),'failures':FAIL,'n_failed':len(FAIL),'status_counts':dict(STATUSES),'cases':dict(CASES),'note':'Conditional mathematical finite rectangle only; no physical/causal certification.'}
    output.write_text(json.dumps(res,indent=2,sort_keys=True)+'\n')
    print('TOTAL',res['total'],'FAILED',res['n_failed'],'cases',dict(CASES),'statuses',dict(STATUSES))
    if FAIL:print(json.dumps(FAIL[:3],indent=2)[:4000])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--candidate',type=Path,default=DEFAULT);p.add_argument('--output',type=Path,default=HERE/'results.json');a=p.parse_args();run(a.candidate.resolve(),a.output)
