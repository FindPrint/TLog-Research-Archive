"""Independent rational E envelope, class-MC tally, interval margin and archive review."""
from pathlib import Path
from fractions import Fraction as F
import hashlib,json,zipfile,io,math,copy,sys,importlib.util
from collections import Counter
import numpy as np
S=Path(__file__).resolve().parents[2];E=S/'E';RUN=E/'private/run';CNT=Counter()
def ck(v,k):
    assert v,k
    CNT[k]+=1
def load(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def fr(x):return F.from_float(x) if isinstance(x,float) else F(x)
def val(x):return x['value'] if x['status'].startswith('AVAILABLE') else None
FAM=('periodic','rapid_ar','slow_ar','logistic')
CL={'periodic':'C1','rapid_ar':'C2','slow_ar':'C4','logistic':'C6'}
def compute():
    c=load(RUN/'calibration.json');s=load(RUN/'signatures.json');r=load(RUN/'results.json');margin=load(E/'private/margin.json')
    ck(sha(RUN/'calibration.json')==r['calibration_sha256'],'calibration_frozen')
    dev_all=set(str(q) for k,ls in c['seed_lists'].items() if k.endswith(':DEV') for q in ls)
    cal_all=set(str(q) for k,ls in c['seed_lists'].items() if k.endswith(':CAL') for q in ls)
    held_all={str(3000+100*i+j) for i in range(4) for j in range(6)}
    ck(len(dev_all)==24 and len(cal_all)==36 and len(held_all)==24 and not dev_all&cal_all and not held_all&(dev_all|cal_all),'disjoint_groups')
    ck(set(s)==dev_all|cal_all|held_all,'signature_support')
    # Independently reconstruct supports from DEV, CAL scores, exact rational range.
    trained={}
    for method,catalog in c['catalogs'].items():
        for h in catalog['hypotheses']:
            key=h['id'];dev=[s[str(i)] for i in c['seed_lists'][key+':DEV']];cal=[s[str(i)] for i in c['seed_lists'][key+':CAL']]
            sup={};omitted=[]
            for k,p in h['predictions'].items():
                vs=[val(x[k]) for x in dev]
                if None in vs:omitted.append(k);continue
                if dev[0][k]['kind']=='categorical':sup[k]=set(vs)
                else:sup[k]=(min(map(fr,vs)),max(map(fr,vs)))
            def nonconform(q):
                v=[]
                for k,b in sup.items():
                    x=val(q[k])
                    if x is None:return None
                    if isinstance(b,set):
                        if x not in b:return None
                    else:
                        lo,hi=b;x=fr(x)
                        exc=max(lo-x,x-hi,F(0))
                        if hi==lo:
                            if exc:return None
                        else:v.append(exc/(hi-lo))
                return max(v,default=F(0))
            scores=[nonconform(q) for q in cal];ordered=sorted(scores,key=lambda q:(q is None,q if q is not None else F(0)))
            radius=ordered[7];z=c['qualification'][method][key]
            ck(z['rank']==8 and z['CAL_groups']==9,'group_rank')
            ck(z['CAL_scores']==[str(x) if x is not None else None for x in scores],'CAL_scores')
            ck(z['q']==(str(radius) if radius is not None else None),'CAL_radius')
            ck(set(z['omitted_DEV'])==set(omitted) and z['support_count']==len(sup),'DEV_masks')
            for k,p in h['predictions'].items():
                b=sup.get(k)
                if b is None or radius is None:ck(p['status']=='not_established','unqualified_not_numeric')
                elif isinstance(b,set):ck(set(p['categories'])==b,'category_envelope')
                else:
                    lo,hi=b;span=hi-lo;a=lo-radius*span;d=hi+radius*span
                    ck(fr(p['bounds'][0])<=a<=d<=fr(p['bounds'][1]),'outward_envelope')
                    # no overexpansion beyond 1 ULP from mathematical bound
                    ck(fr(math.nextafter(p['bounds'][0],math.inf))>a and fr(math.nextafter(p['bounds'][1],-math.inf))<d,'outward_tightness')
            # Retain independent scorer for true family.
            trained[method,key]=(sup,radius)
    width={}
    for k,v in s[next(iter(dev_all))].items():
        vs=[fr(val(s[g][k])) for g in dev_all if val(s[g][k]) is not None and s[g][k]['kind']=='numeric']
        width[k]=max(vs)-min(vs) if vs else None
    margin_agg={};singleton_gap={}
    for method,records in r['records'].items():
        hs=c['catalogs'][method]['hypotheses'];md={x['group']:x for x in margin['records'][method]}
        stats=[];stats_gap=[]
        aggregate={k:Counter() for k in records[0]['views']}
        for row in records:
            g=row['group'];truth=FAM[(int(g)-3000)//100];ck(row['truth_family']==truth,'true_label_reattach')
            q=s[g];sup,radius=trained[method,truth];dist=F(0);infinite=False
            for k,b in sup.items():
                x=val(q[k])
                if x is None:infinite=True;break
                if isinstance(b,set):
                    if x not in b:infinite=True;break
                else:
                    lo,hi=b;x=fr(x);exc=max(lo-x,x-hi,F(0))
                    if hi==lo and exc:infinite=True;break
                    if hi>lo:dist=max(dist,exc/(hi-lo))
            ck(row['true_score']==(None if infinite else str(dist)),'true_score')
            ck(row['true_rank_covered']==(radius is None or (not infinite and dist<=radius)),'rank_coverage')
            for view,z in row['views'].items():
                ids=[];full=[]
                if view=='joint':choose=lambda k:True
                else:
                    role,scale=view.split('_');choose=lambda k:k.startswith(role+':'+scale+':')
                for h in hs:
                    exclude=False;unknown=False
                    for k,p in h['predictions'].items():
                        if not choose(k):continue
                        x=val(q[k])
                        if x is None or p['status']!='declared_bound':unknown=True;continue
                        if q[k]['kind']=='categorical':exclude|=x not in p['categories']
                        else:exclude|=not(p['bounds'][0]<=x<=p['bounds'][1])
                    if not exclude:ids.append(h['id']);full.extend([h['id']] if not unknown else [])
                ck(sorted(ids)==z['not_excluded'] and sorted(full)==z['fully_tested'],'exact_view_sets')
                a=aggregate[view];a['n']+=1;a['true_not_excluded']+=truth in ids;a['singleton_correct']+=ids==[truth];a['singleton_wrong']+=len(ids)==1 and ids!=[truth];a['empty']+=not ids;a['ambiguous']+=len(ids)>1;a['unresolved']+=z['status']=='ABSTAIN_INCOMPLETE_SUPPORT'
                if view=='joint':
                    mc=row['MC_joint'];sample=row['MC_sample_ids']
                    for clas in CL.values():
                        known=[f for f in ids if CL[f]==clas];tested=[f for f in full if CL[f]==clas]
                        block=mc['by_class'][clas]
                        for name,subset in [('known_member_not_excluded',known),('known_member_fully_tested',tested),('possible_member_with_unknown',known)]:
                            z1=block[name];nc=len(subset);sc=sum(v in subset for v in sample)
                            ck(z1['exact_count']==nc and z1['sample_count']==sc and z1['exact_denominator']==4 and z1['sample_denominator']==len(sample),'MC_exact_vs_sample')
                            d0=abs(F(nc,4)-F(sc,len(sample)));ck(F(z1['absolute_sampling_discrepancy']['numerator'],z1['absolute_sampling_discrepancy']['denominator'])==d0,'MC_discrepancy')
                    ck(mc['causal_effect_estimated'] is False and mc['unique_class_certified'] is False,'MC_not_causal_or_physical')
            # independent rectangular margin via gap and center margin (different formulation)
            rs=md[g]['radii']
            while len(stats)<len(rs):stats.append(Counter());stats_gap.append(Counter())
            prev_p=None;prev_g=None
            for i,z in enumerate(rs):
                f=F(z['radius_DEV_global_span_fraction']);poss=[];rob=[];unk=[]
                for h in hs:
                    unknown=False;disjoint=False;robust=True
                    n_unknown=n_disjoint=n_partial=0
                    for k,p in h['predictions'].items():
                        x=val(q[k])
                        if x is None or p['status']!='declared_bound':unknown=True;n_unknown+=1;continue
                        if q[k]['kind']=='categorical':
                            if x not in p['categories']:disjoint=True;n_disjoint+=1
                            continue
                        if width[k] is None:unknown=True;n_unknown+=1;continue
                        lo,hi=map(fr,p['bounds']);x=fr(x);rad=f*width[k]
                        center=min(x-lo,hi-x)
                        overlap=center>=-rad;contained=center>=rad
                        disjoint|=not overlap;robust&=contained;n_disjoint+=not overlap;n_partial+=not contained
                        f0=z['margins'][h['id']]['field_margins'][k]
                        ck(F(f0['center_signed_margin'])==center and F(f0['hypothetical_radius'])==rad,'rational_margin')
                        ck(f0['contained']==contained and f0['overlap']==overlap,'margin_classification')
                    zm=z['margins'][h['id']];ck((n_unknown,n_disjoint,n_partial)==(zm['unresolved_count'],zm['disjoint_count'],zm['partial_count']),'margin_counts')
                    if not disjoint:
                        poss.append(h['id'])
                        if unknown:unk.append(h['id'])
                        elif robust:rob.append(h['id'])
                ck(sorted(poss)==z['possible'] and sorted(rob)==z['contained'] and sorted(unk)==z['unknown'],'interval_sets')
                if i:
                    ck(set(prev_p)<=set(poss) and set(rob)<=set(prev_g),'monotonicity')
                else:ck(sorted(poss)==row['views']['joint']['not_excluded'],'zero_radius_exact')
                prev_p=poss;prev_g=rob
                st=stats[i];st['true_possible']+=truth in poss;st['true_contained']+=truth in rob;st['singleton_possible']+=len(poss)==1;st['ambiguous_possible']+=len(poss)>1;st['no_possible']+=not poss;st['unknown_support']+=bool(unk)
                gap=stats_gap[i];gap['singleton_possible_no_containment']+=len(poss)==1 and len(rob)==0
                gap['singleton_possible_wrong']+=len(poss)==1 and truth not in poss
        for v,z in aggregate.items():
            expected=r['aggregate'][method][v].copy();expected.pop('rank_covered',None)
            ck(all(z[k]==x for k,x in expected.items()),'view_aggregate')
        for i,z in enumerate(stats):
            want=margin['aggregate'][method][i]
            ck(all(z[k]==x for k,x in want.items() if k!='radius'),'margin_aggregate')
        margin_agg[method]=[dict(z) for z in stats];singleton_gap[method]=[dict(z) for z in stats_gap]
    # one live query, deliberately unreadable future field; true label not a compiler input.
    req=load(RUN/'example_query.json');out=load(RUN/'example_output.json')
    from inspect import signature
    bridge=E/'public/bridge.py'
    spec=importlib.util.spec_from_file_location('e_review_bridge',bridge);b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
    ck('family' not in signature(b.compile_query).parameters and 'truth' not in signature(b.compile_query).parameters,'compiler_no_truth_argument')
    core_path=S.parent/'s125/E/public/TLog_V3_6_3_Universel_Candidate.py'
    ck(sha(core_path)=='cdad29e3536431c08cfa080cf4b96793baf575ba41c575f4fe096720e7acc5d4','core_frozen')
    # Recreate all direct physical-observation surrogates from the stated synthetic generators.
    for split,base,size in [('DEV',1000,6),('CAL',2000,9),('HELD',3000,6)]:
        for i,fam in enumerate(FAM):
            for j in range(size):
                seed0=base+100*i+j
                for role in ('flux','control'):
                    yy=b.raw(fam,seed0,role)
                    for sc,n in [('micro',64),('macro',128)]:
                        x=yy[:n]
                        values={'Range':np.ptp(x),'Lag1':np.corrcoef(x[:-1],x[1:])[0,1],'MedianAbsDiff':np.median(abs(np.diff(x)))}
                        for k,v in values.items():
                            ck(s[str(seed0)][f'{role}:{sc}:{k}']['value']==float(v),'E_direct_synthetic_replay')
    core=b.load(core_path);orig=core.finite_inverse_catalog(req);ck(orig==out,'actual_core_example')
    future=copy.deepcopy(req);key=next(iter(future['observations']));future['observations'][key].update(available_at_exclusive=129,bounds='FUTURE_NS126_AUDIT')
    o=core.finite_inverse_catalog(future);ck('FUTURE_NS126_AUDIT' not in json.dumps(o),'future_not_decoded')
    seed=copy.deepcopy(req);seed['class_mc']['seed']=127;z=core.finite_inverse_catalog(seed)
    ck(z['views']==orig['views'],'MC_seed_not_prune_exact')
    return {'batteries':r['batteries'],'historical_fields_slots':r['historical_fields_slots'],'matrix':r['aggregate'],'calibration':{m:{k:{'support':v['support_count'],'finite':v['envelope_finite']} for k,v in f.items()} for m,f in c['qualification'].items()},'margin_aggregate':margin_agg,'singleton_gap':singleton_gap,'comparison_root':'Same rectangular overlap/inclusion identity center_margin >= -radius vs >= radius; root A union of prototypes containment sufficient per prototype only; E one rectangular envelope per declared family. Neither physical coverage guarantee.'}
def archives():
    out=[]
    def loader(p,name):
        sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
    a=loader(S/'A/public/generate.py','A_generator_perimeter').build()
    cc=loader(S/'C/public/run.py','C_generator_perimeter')
    ev=load(S/'C/public/evidence.json')
    for row in ev['groups']:
        cx,rho,x,y,opts=cc.group((row['split'],row['rep']))
        ck(cx==row['context'] and rho==row['rho'],'C_synthetic_context')
        ck(hashlib.sha256(np.column_stack((x,y)).astype('<f8').tobytes()).hexdigest()==row['baseline_sha256'],'C_synthetic_baseline')
        for n,v in opts.items():
            zz=row['evidence'][n]
            for k in ('delta','control','ideal'):
                ck(np.array_equal(v[k],zz[k]),'C_synthetic_arrays')
            ck(np.array_equal(v['response'],zz['responses']) and np.array_equal(v['source'],zz['source_observed']) and np.array_equal(v['target'],zz['target_observed']),'C_synthetic_arrays')
    for p in sorted(S.glob('*/*.zip')):
        with zipfile.ZipFile(p) as z:
            ns=z.namelist();ck(z.testzip() is None,'zip_crc');ck(len(ns)==len(set(ns)) and all(not n.startswith('/') and '..' not in Path(n).parts for n in ns),'zip_paths')
            if p.parent.name=='D':
                ck(not any(n.endswith(('.csv','.atr','.hea','.aux','.dat','.mat','.npz')) or 'detailed' in Path(n).name for n in ns),'D_no_raw_individual')
                for n in ns:
                    if Path(n).name.startswith(('results','audit')) and n.endswith('.json'):
                        obj=json.loads(z.read(n));ck('rows' not in obj and 'predictions' not in obj and 'subject' not in obj,'D_aggregate_only')
            if p.parent.name=='A':
                for n in ns:
                    if Path(n).name in ('raw.npz','raw_replay.npz'):
                        with np.load(io.BytesIO(z.read(n)),allow_pickle=False) as f:
                            ck(set(f.files)==set(a),'A_synthetic_keys')
                            for k in a:ck(f[k].dtype==a[k].dtype and f[k].shape==a[k].shape and f[k].tobytes()==a[k].tobytes(),'A_synthetic_arrays')
            if p.parent.name=='C':
                candidates=[n for n in ns if Path(n).name=='evidence.json']
                ck(all(z.read(n)==(S/'C/public/evidence.json').read_bytes() for n in candidates),'C_zip_evidence')
            if p.parent.name=='E':
                for n in ns:
                    if n.endswith('/signatures.json'):ck(z.read(n)==(RUN/'signatures.json').read_bytes(),'E_zip_synthetic_signatures')
                    if n.endswith('/margin.json'):ck(z.read(n)==(E/'private/margin.json').read_bytes(),'E_zip_margin')
            # Archive-level hashes and nested manifest.
            count=0
            for mf in [n for n in ns if 'SHA256SUMS' in Path(n).name]:
                for line in z.read(mf).decode().splitlines():
                    digest,rel=line.split(maxsplit=1);name=str(Path(mf).parent/rel.lstrip('*'))
                    ck(name in ns,'zip_manifest_path');ck(hashlib.sha256(z.read(name)).hexdigest()==digest,'zip_manifest_entry');count+=1
            out.append({'name':str(p.relative_to(S)),'members':len(ns),'manifest_entries':count,'sha256':sha(p)})
    return out
if __name__=='__main__':
    out={'E':compute(),'archives':archives(),'assertions':dict(CNT),'total_assertions':sum(CNT.values())}
    print(json.dumps(out,sort_keys=True,indent=2,default=lambda x:x.item()))
