"""Independent checks of frozen outputs, signatures and descriptive summaries."""
import hashlib, json, pathlib, collections, itertools, math
import numpy as np
P=pathlib.Path(__file__).resolve().parent
def read(n):return json.loads((P/n).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
c=collections.Counter()
def check(k,p):
    if not p:raise AssertionError(k)
    c[k]+=1
for l in (P/'PRE_EXECUTION.sha256').read_text().splitlines():
    h,n=l.split('  ');check('freeze',sha(P/n)==h)
for name in ['HELD0','HELD1','SPECIAL','RESULTS','PRED','ATLAS','PHYSICAL_SCALE_ATLAS']:
    check('exact_replay',sha(P/(name+'.json'))==sha(P/(name+'_REPLAY.json')))
allrows=[]
for name,n in [('DEV',24),('CAL',12),('HELD0',12),('HELD1',12)]:
    rows=read(name+'.json');check('expected_size',len(rows)==n);allrows+=rows
    for r in rows:
        check('sha_independent',len(r['source_sha'])==64 and len(r['target_sha'])==64 and r['source_sha']!=r['target_sha'])
        if r['target']['status']=='AVAILABLE':
            check('target_ESS',min(r['target_meta']['ess'])>=30 and r['target_meta']['qualified'])
        check('windows',len(r['windows'])==3)
        for w in r['windows']:
            check('three_sources',len(w['fields'])==3)
            for a in w['fields']:
                check('29_fields',len(a)==29)
                for fk,v in a.items():check('typed_no_nan',set(v)=={'value','status','kind','unit','quantity_type','temporal_qualification'} and (v['value'] is None or isinstance(v['value'],str) or math.isfinite(v['value'])))
special=read('SPECIAL.json');check('special_fourD',set(r['D'] for r in special)=={2,3,4,5})
# Compare native/F3 technically same name and unit/type, not automatically equivalence.
ns=[];nuls=[];ac=[]
def num(v):return float(v['value']) if v['status'] in ('AVAILABLE_ZERO','AVAILABLE_POINT') and isinstance(v['value'],(int,float)) else None
for r in special:
    obs=r['acquisition']['observed']['fields']
    nat=r['native']['256']
    both=[k for k in nat if num(nat[k]) is not None and num(obs[k]) is not None]
    same_tag=[k for k in both if nat[k]['quantity_type']==obs[k]['quantity_type'] and nat[k]['unit']==obs[k]['unit']]
    ns.append({'D':r['D'],'numeric_shared_names':len(both),'same_estimand_label_unit':len(same_tag),'numeric_exact_equal_on_same_label':sum(num(nat[k])==num(obs[k]) for k in same_tag),'label_mismatches_numeric':len(both)-len(same_tag)})
    check('gap_refusal_all29',all(f['status']=='REFUSED_PREFLIGHT' for f in r['acquisition']['gap']['fields'].values()))
    for k,v in r['acquisition'].items():
        if k in ('observed','gap'):continue
        f=v['fields'];both=[l for l in obs if num(obs[l]) is not None and num(f[l]) is not None]
        changes=[l for l in both if not math.isclose(num(obs[l]),num(f[l]),rel_tol=1e-10,abs_tol=1e-12)]
        s0=[l for l in both if (num(obs[l])-4)*(num(f[l])-4)<0 and l!='SpectralRegime']
        ac.append({'D':r['D'],'operation':k,'numeric_comparable':len(both),'changed':len(changes),'status_changed':sum(obs[l]['status']!=f[l]['status'] for l in f),'raw_cross4_uninterpreted':len(s0),'catalogue_cross4_warning':'Only algebraic location across 4, not physical dimension/regime.'})
    qua=[v for v in r['iaaft'] if v['status'].startswith('QUALIFIED')]
    for v in qua:check('iaaft_numeric_qualification',v['cdf_exact'] and v['relative_spectral_error']<=.1)
    reports={}
    for k,v in obs.items():
        e=num(v)
        values=[num(q['fields'][k]) for q in qua]
        values=[v for v in values if v is not None]
        if e is not None and values:
            reports[k]={'n_comparable':len(values),'observed':e,'null_min':min(values),'null_max':max(values),'outside_min_max':bool(e<min(values) or e>max(values))}
    nuls.append({'D':r['D'],'n_surrogates_qualified':len(qua),'comparable_fields':len(reports),'outside_numeric_range':sum(v['outside_min_max'] for v in reports.values()),'descriptive_ranges':reports})
rs=read('RESULTS.json');pred=read('PRED.json')
for label,x in rs['models'].items():
    y=np.array(x['targets'])
    for k,p in pred[label].items():
        check('MAE',abs(np.mean(abs(np.array(p)-y))-x['scores'][k])<1e-13)
    for k,v in x['duels'].items():
        b=np.array(pred[label]['BASE|'+k.split('|')[-1]])
        t=np.array(pred[label][k]);d=abs(b-y)-abs(t-y)
        check('gain',abs(float(np.mean(d))-v['gain'])<1e-13)
        check('duel_gate',v['descriptive_gate']==(len(y)>=8 and v['relative_gain']>=.10 and v['CI99'][0]>0))
# Signed per-physical-size pairs: same role and each pair of fields, not causal.
pa=read('PHYSICAL_SCALE_ATLAS.json');check('phy_atlas_size',len(pa)==4*3*3*3*3*29)
held=[v for v in pa if v['part1']=='HELD']
gr=collections.defaultdict(list)
for a in held:gr[(a['D'],a['reg'],a['window'],a['flux'])].append(a)
counts=collections.Counter();agreement=collections.Counter();byfield=collections.defaultdict(collections.Counter)
for name,rr in gr.items():
    q=[v for v in rr if v['sign'] in (-1,1)]
    counts['qualified_nonzero_fields']+=len(q)
    for a,b in itertools.combinations(q,2):
        counts['descriptive_pairs']+=1
        counts['opposing_pairs']+=a['sign']!=b['sign']
    for a in q:
        if a['g4_sign'] in (-1,1):
            agreement['comparable']+=1
            agreement['same']+=a['sign']==a['g4_sign']
            agreement['opposite']+=a['sign']!=a['g4_sign']
            byfield[a['field']]['same']+=a['sign']==a['g4_sign'];byfield[a['field']]['opposite']+=a['sign']!=a['g4_sign']
    for a in rr:
        if a['delta'] is not None:check('signed_physical_delta',int(np.sign(a['delta']))==a['sign'])
ix=collections.defaultdict(list)
for a in held:
    if a['sign'] in (-1,1):ix[(a['D'],a['reg'],a['window'],a['field'])].append(a['sign'])
cross=collections.Counter()
for g in ix.values():
    for a,b in itertools.combinations(g,2):cross['same_field_cross_flux_pairs']+=1;cross['opposing']+=a!=b
summary={'checks':dict(c),'n_checks':sum(c.values()),'native_f3_macro':ns,'acquisition':ac,'iaaft':nuls,'physical_size_pair_counts':dict(counts),'physical_size_g4_sign_agreement':dict(agreement),'physical_size_g4_byfield':dict(byfield),'physical_size_cross_flux':dict(cross),'qualified_cells':{label:{'n':r['n_available'],'total':r['n_total']} for label,r in rs['models'].items()},'gates':rs['descriptive_joint_gates']}
(P/'AUDIT.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k not in ('iaaft','physical_size_g4_byfield')},indent=2,sort_keys=True))
