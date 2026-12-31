"""D4 L20 transport: no fitting on either held size. Primary and supplementary A kept separate."""
import csv, sys, json, math
from pathlib import Path
import numpy as np
import analyze as b
HERE=Path(__file__).resolve().parent
def score(primary,ext,model):
    L=np.array([12.,14.,16.,18.])
    y=np.asarray(primary,float)
    p,bound=b.fit1(model,L[1:3],y[1:3],12,y[0],18)
    q=np.array([18.,20.])
    if model=='marginal_signed' and p<0 and 1+p*math.log(20/12)/math.log(18/12)<=0:
        return dict(loss18=None,loss20=None,mean_loss=None,status='NON_ESTIMABLE_DENOMINATOR')
    pred=b.zpredict(model,p,q,12,y[0],math.log(18/12))
    err=np.abs(pred-np.log([y[-1],ext]))
    a=float(math.expm1(p)) if model=='marginal' else None
    return dict(loss18=float(err[0]),loss20=float(err[1]),mean_loss=float(np.mean(err)),pred18=float(math.exp(pred[0])),pred20=float(math.exp(pred[1])),true18=float(y[-1]),true20=float(ext),parameter=float(p),boundary=bool(bound),a=a,status='EVALUATED_CONDITIONAL')
def run(ap,ep,out):
    ehash=b.sha(HERE/'EXTENSION_PROTOCOL.md');assert ehash==(HERE/'EXTENSION_PRE_EXECUTION.sha256').read_text().split()[0]
    old=Path('s99/A/PLAN.csv')
    p,ex=b.verify_plan(ap/'PLAN.csv',old);cells,ag=b.load(p,ap/'summary.csv',ap/'aggregate.csv');qual,obs,qc=b.qualify(cells,ag)
    epplan=b.csvrows(ep/'PLAN.csv')
    assert len(epplan)>=4 and all(r['split']=='HELD' and float(r['beta_ratio'])==1. and int(r['D'])==4 and int(r['L'])==20 for r in epplan)
    es=[int(r['seed']) for r in epplan]
    assert len(es)==len(set(es)) and not set(es)&{int(r['seed']) for r in p+b.csvrows(old)}
    extcells,extag=b.load(epplan,ep/'summary_HELD.csv',ep/'aggregate_HELD.csv');eq,eo,eqc=b.qualify(extcells,extag)
    L=[12,14,16,18];keys=[(1.,4,l) for l in L];e=(1.,4,20)
    metrics=['U','Z','g4']+['r'+str(r) for r in b.EXPS]
    ext={}
    for x in metrics:
        if not all(qual[k][x] for k in keys) or not eq[e][x]:ext[x]=dict(status='NON_ESTIMABLE_SUPPORT');continue
        v=[obs[k][x] for k in keys];y=eo[e][x]
        ext[x]=dict(status='EVALUATED_CONDITIONAL',models={m:score(v,y,m) for m in b.MODELS})
    active=[x for x in ext if ext[x]['status']=='EVALUATED_CONDITIONAL']
    boot={x:dict(a=[],valid=0,gain={m:[] for m in b.MODELS if m!='marginal'}) for x in active}
    rng=np.random.default_rng(1000890)
    allc={**{k:cells[k] for k in keys},e:extcells[e]}
    for i in range(100):
        draw={}
        for k,rs in allc.items():
            draw[k]=b.moments(k,[rs[int(j)] for j in rng.integers(len(rs),size=len(rs))])
        for x in active:
            v=[draw[k][x] for k in keys];y=draw[e][x]
            if not all(b.positive(z) for z in v+[y]):continue
            s={m:score(v,y,m) for m in b.MODELS};base=s['marginal'];r=boot[x];r['valid']+=1;r['a'].append(base['a'])
            for m in r['gain']:
                if s[m]['mean_loss'] is not None:r['gain'][m].append(s[m]['mean_loss']-base['mean_loss'])
    for x in active:
        r=boot[x];v=ext[x]['models'];m=v['marginal'];ci=b.ci(r['a']);g={'positive_a':bool(m['a']>0 and not m['boundary'] and ci and ci[0]>0)}
        for name in b.BASES:
            if name=='marginal':continue
            c=b.ci(r['gain'][name]);z=v[name]
            g['beat_'+name]=bool(c and c[0]>0 and all(m[k]<=.9*z[k] for k in ('loss18','loss20','mean_loss')))
        g['passed']=all(g.values())
        ext[x]['gate_two_sizes']=g;ext[x]['bootstrap']=dict(valid=r['valid'],a95=ci,gain95=b.gain_stats(r['gain']))
    result=dict(protocol_sha256=ehash,extension_cell=eqc,metrics=ext,primary_protocol_sha=b.sha(HERE/'PROTOCOL.md'),source_sha256={str(p):b.sha(p) for p in [ap/'summary.csv',ap/'aggregate.csv',ep/'PLAN.csv',ep/'summary_HELD.csv',ep/'aggregate_HELD.csv']},no_refit_on_L18_L20=True)
    out.write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n')
if __name__=='__main__':run(*(Path(x) for x in sys.argv[1:]))
