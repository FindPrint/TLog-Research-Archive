"""Independent output audit without importing B's analysis or fit code."""
from pathlib import Path
import json, math, hashlib, csv, sys
R=Path(__file__).resolve().parent
A=Path(sys.argv[1]);old=Path(sys.argv[2]);extpath=Path(sys.argv[3]) if len(sys.argv)>3 else None
res=json.loads((R/'RESULTS.json').read_text())
ct=0
def check(x,msg):
    global ct
    assert x,msg
    ct+=1
def eq(x,y,tol=1e-10):return math.isclose(x,y,rel_tol=tol,abs_tol=tol)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
for n,p in [('plan',A/'PLAN.csv'),('summary',A/'summary.csv'),('aggregate',A/'aggregate.csv'),('old_plan',old)]:
    check(sha(p)==res['input_sha256'][n],n+' sha')
allr=rows(A/'aggregate.csv');chains=rows(A/'summary.csv');plan=rows(A/'PLAN.csv')
check(len(chains)==len(plan)==res['n_chains'],'all chains')
check({r['seed'] for r in chains}=={r['seed'] for r in plan},'seeds exact')
check(len(set(r['seed'] for r in chains))==len(chains),'independent seeds')
def get(reg,d,L,raw):return next(r for r in raw if float(r['beta_ratio'])==reg and int(r['D'])==d and int(r['L'])==L)
def truth(r,metric):
    if metric=='g4':return float(r['g4'])
    if metric=='U':return float(r['binder'])
    if metric=='Z':return float(r['xi_over_L'])
    return 3*float(r['binder'])*float(r['xi_over_L'])**(-int(metric[1:]))
for q in res['cell_qualification']:
    r=get(q['regime'],q['D'],q['L'],allr)
    check(q['qualified_A']==bool(int(r['qualified'])),'A gate')
    for name,v in q['observations'].items():
        if v is not None:
            check(eq(v,truth(r,name)),'observation exact')
for reg,rr in res['regimes'].items():
    g=float(reg);ex=res['expected'][reg]
    for t,z in rr['univariate'].items():
        d,metric=t.split(':',1);d=int(d)
        if z['status']!='EVALUATED_CONDITIONAL':continue
        a=get(g,d,ex[str(d)][-1],allr);c=get(g,d,ex[str(d)][2],allr)
        for m,v in z['models'].items():
            check(eq(v['held_true'],truth(a,metric)),'held source')
            check(eq(v['loss_held'],abs(math.log(v['pred_held']/v['held_true']))),'loss')
            check(eq(v['CAL_loss'],abs(math.log(v['CAL_pred']/truth(c,metric)))),'CAL')
        check(z['gates']['passed']==all(v for k,v in z['gates'].items() if k!='passed'),'gates')
        check(0<=z['bootstrap']['valid']<=100,'bootstrap n')
    for d,z in rr['coupling_decomposition'].items():
        if z is None:continue
        i=get(g,int(d),ex[d][0],allr);j=get(g,int(d),ex[d][-1],allr);r=z['nominal']
        check(eq(r['log_U_change'],math.log(float(j['binder'])/float(i['binder']))),'U term')
        check(eq(r['minus_D_log_Z_change'],-int(d)*math.log(float(j['xi_over_L'])/float(i['xi_over_L']))),'Z term')
        check(eq(r['log_g4_change'],r['log_U_change']+r['minus_D_log_Z_change']),'identity')
    sh=rr['shared_flow']
    if sh['status']=='EVALUATED_CONDITIONAL':
        for m,v in sh['models'].items():
            if 'HELD' in v and v['HELD'] is not None:
                pp=v['HELD']['predictions'];loss=[]
                for p in pp:
                    r=get(g,p['D'],p['L'],allr);check(r['split']=='HELD','shared split')
                    check(eq(p['true'],float(r['g4'])),'shared held')
                    loss.append(abs(math.log(p['pred']/p['true'])))
                check(eq(v['loss_held'],sum(loss)/len(loss)),'shared loss')
        check(sh['gates']['passed']==all(v for k,v in sh['gates'].items() if k!='passed'),'shared gate')
if extpath:
    er=json.loads((R/'EXTENSION.json').read_text())
    erows=rows(extpath/'aggregate_HELD.csv');check(len(erows)==1,'extension one cell')
    for path,h in er['source_sha256'].items():check(sha(Path(path))==h,'extension hash')
    check(er['no_refit_on_L18_L20'],'no refit flag')
    q=er['extension_cell'][0];check(q['qualified_A']==bool(int(erows[0]['qualified'])),'extension gate A')
    for m,v in q['observations'].items():check(eq(v,truth(erows[0],m)),'extension observation')
    if not q['convergence']:
        check(q['minimum_ess']<30 or q['rhat_max']>1.1,'extension convergence reason')
        for m,z in er['metrics'].items():check(z['status']=='NON_ESTIMABLE_SUPPORT' and not q['qualified'][m],'extension refusal')
    held18=get(1.,4,18,allr);held20=erows[0]
    for m,z in er['metrics'].items():
        if z['status']!='EVALUATED_CONDITIONAL':continue
        for mod,v in z['models'].items():
            if v['status']!='EVALUATED_CONDITIONAL':continue
            check(eq(v['true18'],truth(held18,m)) and eq(v['true20'],truth(held20,m)),'extension truth')
            check(eq(v['loss18'],abs(math.log(v['pred18']/v['true18']))) and eq(v['loss20'],abs(math.log(v['pred20']/v['true20']))),'extension losses')
            check(eq(v['mean_loss'],(v['loss18']+v['loss20'])/2),'two size loss')
            # exact no refit: primary predictions agree for L18.
            p=res['regimes']['1.0']['univariate']['4:'+m]['models'][mod]
            check(eq(v['pred18'],p['pred_held']),'no refit')
        g=z['gate_two_sizes'];check(g['passed']==all(v for k,v in g.items() if k!='passed'),'extension gate')
print(json.dumps(dict(assertions=ct,status='PASS',n_chains=len(chains),n_cells=len(allr),extension_audited=bool(extpath),results_sha256=sha(R/'RESULTS.json')),indent=2))
