"""Independent checks of synthetic support, Brier/bootstraps, representative real estimator calls."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
import argparse,json,math,hashlib,importlib.util,sys,warnings
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
def main():
    p=argparse.ArgumentParser();p.add_argument('--result',required=True);p.add_argument('--derived',required=True);p.add_argument('--raw',required=True);p.add_argument('--core',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    r=json.load(open(a.result));d=json.load(open(a.derived));raw=np.load(a.raw)['raw'];rows=d['rows'];ck=Counter()
    assert len(rows)==384 and raw.shape==(384,96,2)
    groups=defaultdict(list)
    for i,row in enumerate(rows):
        groups[row['group']].append(row);assert row['split']==('DEV' if row['group']<24 else 'HELD')
        assert row['constant']==2 and row['tiny'] in (0,.001) and row['tiny_status']=='below_resolution_by_declared_support'
        assert row['constant_status']=='exact_constant';ck['distinct_constant_below_resolution']+=1
        c=row['context'];q=row['q'];rawq=row['qraw']
        if c=='missing':assert q is None and rawq is None and row['q_status']=='support_missing'
        elif c=='quantized':assert q is None and row['resolution']==2. and row['q_status']=='resolution_inadequate'
        else:
            v=(rawq-row['offset'])/row['gain'];assert row['resolution']==.01 and abs(v-q)<=.005 and q in (0,1)
            assert q==row['target'] if c=='nominal' else q==1-row['target']
        ck['measurement_status_recomputed']+=1
        for j,f in enumerate(('X','Y')):
            arr=raw[i,:,j];assert abs(arr.std()-row['base'][f+'_sd'])<1e-14;ck['raw_SD_recomputed']+=1
    assert len(groups)==48
    for g,v in groups.items():
        assert len(v)==8 and sum(x['target'] for x in v)==(1 if g<24 else 2)
        assert len({x['context'] for x in v})==1;ck['group_split_prevalence']+=1
    dev=[row for row in rows if row['split']=='DEV'];held=[row for row in rows if row['split']=='HELD']
    for k in ('q_old','constant','tiny'):
        z=np.array([x[k] for x in dev]);assert float(np.quantile(z,.75)-np.quantile(z,.25))==r['DEV_iqr'][k];ck['IQR_independent']+=1
    qg={str(v):len({x['group'] for x in dev if x['q']==v}) for v in (0.,1.)}
    assert qg==r['DEV_qualified_rare_support_groups']
    y=np.array([x['target'] for x in held]);g=np.array([x['group'] for x in held]);ctx=np.array([x['context'] for x in held]);pred=d['predictions']
    for key,predicted in pred.items():
        q=np.array(predicted);record=r['model_results'][key]
        assert abs(float(np.mean((y-q)**2))-record['brier'])<1e-14
        assert abs(float(np.mean((q>=.5)==y))-record['accuracy'])<1e-14;ck['model_metrics']+=1
        for c in set(ctx):
            mask=ctx==c;assert abs(float(np.mean((y[mask]-q[mask])**2))-record['by_context'][c]['brier'])<1e-14;ck['context_metric']+=1
    for key,v in r['primary_gates'].items():
        pair,c=key.split('|');aa,bb=pair.split('->');mask=np.ones(len(ctx),bool) if c=='all' else ctx==c
        for t in ('LR','ET'):
            pa=np.array(pred[aa+'|'+t]);pb=np.array(pred[bb+'|'+t]);e=(y[mask]-pa[mask])**2-(y[mask]-pb[mask])**2;gg=g[mask]
            per=np.array([e[gg==i].mean() for i in sorted(set(gg))])
            rng=np.random.default_rng(1220124);sample=per[rng.integers(len(per),size=(2000,len(per)))].mean(axis=1)
            ci=np.quantile(sample,[.05/12,1-.05/12])
            assert abs(float(per.mean())-v[t]['gain'])<1e-14 and np.allclose(ci,v[t]['ci_simultaneous'],atol=1e-14,rtol=0);ck['group_bootstrap_recomputed']+=1
    for c in set(ctx):
        q=[x for x in held if x['context']==c];valid=[x for x in q if x['q'] is not None]
        assert r['rule'][c]=={'n':len(q),'covered':len(valid),'correct':sum(x['q']==x['target'] for x in valid),'false_positive':sum(x['q']==1 and x['target']==0 for x in valid)};ck['rule_abstention_recomputed']+=1
    s=importlib.util.spec_from_file_location('s122_core_audit',a.core);core=importlib.util.module_from_spec(s);sys.modules[s.name]=core;s.loader.exec_module(core)
    for i in (0,192,200,208,216):
        for j,f in enumerate(('X','Y')):
            with warnings.catch_warnings():
                warnings.simplefilter('ignore');b=core.s57_qualified_battery(raw[i,:,j],backend='f3',order='ordered_time',dt=1.,clock_provenance='audit actual synthetic dt1')
            for n,v in b['fields'].items():
                val=v['value'] if v['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY') else None
                assert val==rows[i]['features'][f+'_'+n];ck['actual_F3_field_recomputed']+=1
    Path(a.output).write_text(json.dumps({'checks':dict(ck),'raw_sha256':hashlib.sha256(Path(a.raw).read_bytes()).hexdigest(),'scope':'independent measurement, group scores, bootstrap and representative F3 checks, no refitting'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
