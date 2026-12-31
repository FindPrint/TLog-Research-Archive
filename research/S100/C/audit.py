import hashlib,json,collections,itertools,math
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
def read(n):return json.loads((P/n).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
c=collections.Counter()
def check(k,ok):
    if not ok:raise AssertionError(k)
    c[k]+=1
for n in ['PRE_EXECUTION.sha256','FREEZE.sha256','EXTENSION_FREEZE.sha256']:
    for l in (P/n).read_text().splitlines():
        h,p=l.split('  ');check('freeze',sha(P/p)==h)
for n in ['HELD','SPECIAL','RESULTS','PRED','ATLAS','PHYSICAL_SCALE_ATLAS']:
    check('exact_replay',sha(P/(n+'.json'))==sha(P/(n+'_REPLAY.json')))
rowsets={}
for name,n in [('DEV',24),('CAL',12),('HELD',12)]:
    r=read(name+'.json');rowsets[name]=r
    check('expected_size',len(r)==n)
    check('independent_chains',len({a[k] for a in r for k in ['source_sha','target_sha']})==2*n)
    for a in r:
        check('source_target_sep',a['source_sha']!=a['target_sha'])
        for target,status in a['target']['target_status'].items():
            if status=='AVAILABLE':check('target_ESS',min(a['target_meta']['ess'])>=30 and math.isfinite(a['target'][target]))
            check('target_status',status in ('AVAILABLE','REFUSED_NUMERIC_OR_ESS'))
        for w in a['windows']:
            check('three_fluxes',len(w['fields'])==3)
            for f in w['fields']:
                check('29_fields',len(f)==29)
                for k,v in f.items():check('typed_no_nan',set(v)=={'value','status','kind','unit','quantity_type','temporal_qualification'} and (v['value'] is None or isinstance(v['value'],str) or math.isfinite(v['value'])))
# No reused bytes between splits, including source and targets.
for n,m in itertools.combinations(rowsets,2):
    a={a[k] for a in rowsets[n] for k in ['source_sha','target_sha']};b={a[k] for a in rowsets[m] for k in ['source_sha','target_sha']}
    check('split_disjoint_sha',not(a&b))
def cid(r):return f"D{r['D']}_L{r['L']}_{r['reg']}"
def rid(r):return f'{cid(r)}_P{r["pair"]}'
def groups(rows,err):
    rr=collections.defaultdict(list)
    for r,e in zip(rows,err):rr[cid(r)].append(float(e))
    return {k:float(np.mean(v)) for k,v in sorted(rr.items())}
def avg(g):return float(np.mean(list(g.values()))) if g else None
def score_audit(rs,pred,rowsets,extension=False):
    gates={}
    for field,d in rs.items():
        gates[field]={}
        for name,x in d.get('sets',{}).items():
            rows={rid(r):r for r in rowsets[name]};rr=[rows[k] for k in x['ids']];y=np.array(x['targets'])
            check('target_values',all(r['target'][field]==v for r,v in zip(rr,y)))
            for mod,p in pred[field][name].items():
                check('MAE',abs(avg(groups(rr,abs(np.array(p)-y)))-x['scores'][mod])<1e-12)
            for mod,v in x['duels'].items():
                kind=mod.split('|')[-1]
                e0=abs(np.array(pred[field][name]['BASE|'+kind])-y);e1=abs(np.array(pred[field][name][mod])-y)
                e=e0-e1;a=groups(rr,e);b=avg(a)
                check('cell_paired_losses',a==v['cell_gains'] and abs(b-v['gain'])<1e-12)
                gate=bool(name=='HELD' and len(rr)>=9 and len(a)>=3 and v['relative_gain'] is not None and v['relative_gain']>=.1 and all(p['n_cells']>=3 and p['gain'] is not None and p['gain']>0 for p in v['per_pair'].values()))
                check('gate',gate==v['descriptive_gate'])
            for kind,t in x['simple'].items():
                sel=[i for i,r in enumerate(rr) if rid(r) in t['ids']]
                value=np.array([rr[i]['windows'][-1]['coupling'][field] for i in sel],float)
                check('simple_values',value.tolist()==t['direct_values'])
                if len(value):
                    check('simple_MAE',abs(avg(groups([rr[i] for i in sel],abs(value-y[sel])))-t['direct_MAE'])<1e-12)
            if name=='HELD':
                for k,v in d['gates'].items():check('joint_gate',v==all(x['duels'][k+'|'+kind]['descriptive_gate'] for kind in ['RIDGE','ET']))
        gates[field]={k:v for k,v in d.get('gates',{}).items() if v}
    return gates
gates=score_audit(read('RESULTS.json'),read('PRED.json'),rowsets)
extension=False
if (P/'EXTENSION_D4_L20.json').exists():
    extension=True
    for n in ['EXTENSION_D4_L20','EXTENSION_RESULTS','EXTENSION_PRED']:
        check('extension_exact_replay',sha(P/(n+'.json'))==sha(P/(n+'_REPLAY.json')))
    rr=read('EXTENSION_D4_L20.json')
    check('extension_three_pairs',len(rr)==3 and all(r['D']==4 and r['L']==20 for r in rr))
    score_audit(read('EXTENSION_RESULTS.json'),read('EXTENSION_PRED.json'),{'EXTENSION_D4_L20':rr},True)
special=read('SPECIAL.json');check('four_dimensions',set(r['D'] for r in special)=={2,3,4,5})
def num(v):return float(v['value']) if v['status'] in ('AVAILABLE_ZERO','AVAILABLE_POINT') and isinstance(v['value'],(int,float)) else None
ns=[];ac=[];nulls=[]
for r in special:
    obs=r['acquisition']['observed']['fields'];nat=r['native']['512']
    both=[k for k in nat if num(nat[k]) is not None and num(obs[k]) is not None]
    same=[k for k in both if nat[k]['quantity_type']==obs[k]['quantity_type'] and nat[k]['unit']==obs[k]['unit']]
    ns.append({'D':r['D'],'numeric_shared_names':len(both),'same_label_unit':len(same),'same_numeric_exact':sum(num(obs[k])==num(nat[k]) for k in same)})
    check('gap_refusal_all29',all(f['status']=='REFUSED_PREFLIGHT' for f in r['acquisition']['gap']['fields'].values()))
    for op,x in r['acquisition'].items():
        if op in ('observed','gap'):continue
        f=x['fields'];both=[k for k in f if num(f[k]) is not None and num(obs[k]) is not None]
        ac.append({'D':r['D'],'operation':op,'n_numeric':len(both),'changed':sum(not math.isclose(num(f[k]),num(obs[k]),rel_tol=1e-10,abs_tol=1e-12) for k in both),'status_changes':sum(obs[k]['status']!=f[k]['status'] for k in f)})
    n=[v for v in r['iaaft'] if v['status'].startswith('QUALIFIED')]
    rr={}
    for q in n:check('iaaft_numeric_qualification',q['cdf_exact'] and q['relative_spectral_error']<=.1)
    for k,v in obs.items():
        x=num(v);vv=[num(q['fields'][k]) for q in n];vv=[a for a in vv if a is not None]
        if x is not None and vv:
            rr[k]={'n':len(vv),'obs':x,'min':min(vv),'max':max(vv),'exceed':bool(x<min(vv) or x>max(vv))}
    nulls.append({'D':r['D'],'n_qualified':len(n),'comparable_fields':len(rr),'outside_range':sum(v['exceed'] for v in rr.values()),'fields':rr})
pa=read('PHYSICAL_SCALE_ATLAS.json');check('atlas_size',len(pa)==4*3*3*3*3*29)
held=[v for v in pa if v['part1']=='HELD'];gr=collections.defaultdict(list);gx=collections.defaultdict(list)
for a in held:
    gr[(a['D'],a['pair'],a['window'],a['flux'])].append(a)
    if a['sign'] in (-1,1):gx[(a['D'],a['pair'],a['window'],a['field'])].append(a['sign'])
pairs=collections.Counter();agree={t:collections.Counter() for t in ['U','xi_over_L','log_g4']};byfield={t:collections.defaultdict(collections.Counter) for t in agree}
for rr in gr.values():
    q=[v for v in rr if v['sign'] in (-1,1)]
    for a,b in itertools.combinations(q,2):pairs['pairs']+=1;pairs['opposite']+=a['sign']!=b['sign']
    for a in q:
        check('signed_delta',int(np.sign(a['delta']))==a['sign'])
        for t,cnt in agree.items():
            if a['target_signs'][t] in (-1,1):
                cnt['comparable']+=1;cnt['same']+=a['sign']==a['target_signs'][t]
                byfield[t][a['field']]['same']+=a['sign']==a['target_signs'][t];byfield[t][a['field']]['opposite']+=a['sign']!=a['target_signs'][t]
cross=collections.Counter()
for rr in gx.values():
    for a,b in itertools.combinations(rr,2):cross['pairs']+=1;cross['opposite']+=a!=b
out={'checks':c,'total':sum(c.values()),'gates_nonempty':gates,'extension_replayed':extension,'acquisition':ac,'iaaft':nulls,'native_f3':ns,'physical_field_pairs':pairs,'physical_same_field_cross_flux':cross,'target_sign_agreement':agree,'target_sign_byfield':byfield}
(P/'AUDIT.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:v for k,v in out.items() if k not in ['iaaft','target_sign_byfield']},indent=2))
