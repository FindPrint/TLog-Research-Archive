"""Independent checks: exact model responses, temporal causality, archived Brier scores/gates, representative F3."""
import argparse,collections,math,json,sys
from pathlib import Path
import numpy as np
from run import sha,CORE_SHA,PROTO_SHA,group_spec,make,load,FIELDS,KEYS,WORLDS,clean
import run
from sklearn.metrics import roc_auc_score
C=collections.Counter()
def check(k,v):
    assert bool(v),k
    C[k]+=1
def main():
    p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--measures',required=True);p.add_argument('--results',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    j=json.loads(Path(a.measures).read_text());rows=j['rows'];r=json.loads(Path(a.results).read_text())
    check('digest',j['core_sha256']==sha(a.core)==CORE_SHA and j['protocol_sha256']==sha(Path(__file__).parent/'PROTOCOL_S125_C_FR.md')==PROTO_SHA and r['input_sha256']==sha(a.measures))
    check('world_count',len(rows)==288)
    groups={s:set(z['group'] for z in rows if z['split']==s) for s in ('DEV','HELD','TRANSFER')}
    check('group_counts',list(map(len,groups.values()))==[32,24,16])
    check('groups_disjoint',not(groups['DEV']&groups['HELD'] or groups['DEV']&groups['TRANSFER'] or groups['HELD']&groups['TRANSFER']))
    check('transfer_model',set(z['model'] for z in rows if z['split']=='TRANSFER')=={'MIX'} and not any(z['model']=='MIX' for z in rows if z['split']!='TRANSFER'))
    check('train_CAL_counts',len({z['group'] for z in rows if z['split']=='DEV' and z['rep']<12})==24 and len({z['group'] for z in rows if z['split']=='DEV' and z['rep']>=12})==8)
    for i,sp in enumerate(group_spec()):
        batch=rows[4*i:4*i+4]
        check('allocation_balance',[x['y'] for x in batch]==[1,1,0,0] and [x['world'] for x in batch]==WORLDS)
        check('group_label',all((z['model'],z['split'],z['rep'])==sp for z in batch))
        for row in batch:
            lam0=row['response'][0]['lam']
            for v in row['response']:
                stage=v['stage'];lam=v['lam'];t=np.arange(128)
                check('slow_vs_fixed',lam==lam0/(2**stage) if row['y'] else lam==lam0)
                # Independent exact norm response for unit pulse in stated observable direction.
                norm=np.exp(-lam*t) if row['model']!='MIX' else np.sqrt((np.exp(-2*lam*t)+np.exp(-1.1*t))/2)
                last=np.flatnonzero(norm>1/math.e)[-1];dur=None if last==127 else int(last)+1
                rate=-math.log(norm[64]/norm[32])/32
                check('return_dated_definition',v['recovery']==dur)
                check('lambda_response_read',abs(v['rate_read']-rate)<2e-6)
                check('response_precision',v['response_error']<1e-12)
                check('true_state_dim',v['state_dim']==(1 if row['model']=='OU' else 2))
                for n in (128,48,80):
                    k=f'{stage}|{n}'
                    if k not in row['views']:continue
                    q=row['views'][k];dt=row['dt'];lo,hi=q['ids']
                    check('temporal_causality',(hi-lo)//dt+1==n and q['last_absolute_tick']==stage*512+hi<v['event'])
                    check('all_29_fields',set(q['fields'])==set(FIELDS))
                    for f in q['fields'].values():check('typed_slots',isinstance(f['status'],str) and 'value' in f and 'unit' in f)
            check('declared_d4_not_regime',all(v['state_dim']<4 for v in row['response']))
    # Independent sampled re-entry to frozen core and directly reconstruct passive benchmark.
    load(a.core)
    for spec in [('OU','DEV',1),('OU','HELD',2),('OSC','DEV',14),('OSC','HELD',3),('MIX','TRANSFER',5)]:
        rr=[z for z in rows if (z['model'],z['split'],z['rep'])==spec]
        for row,(world,records) in zip(rr,make(spec)):
            for stage,n in KEYS:
                v=row['views'][f'{stage}|{n}'];lo,hi=v['ids'];x=records[stage]['before'][lo:hi+1:row['dt']]
                b=run.M.s57_qualified_battery(np.ascontiguousarray(x),backend='f3',order='ordered_time',dt=float(row['dt']),clock_provenance='S125 synthetic declared physical tick')
                for f,t in b['fields'].items():
                    check('actual_29_fields',clean(t['value'])==v['fields'][f]['value'] and t['status']==v['fields'][f]['status'] and t['unit']==v['fields'][f]['unit'])
                check('direct_variance',abs(float(np.mean((x-x.mean())**2))-v['direct']['variance'])<1e-12)
                check('direct_lag1',abs(float(np.corrcoef(x[:-1],x[1:])[0,1])-v['direct']['lag1'])<1e-12)
    for split in ('HELD','TRANSFER'):
        test=[x for x in rows if x['split']==split];y=np.array([z['y'] for z in test]);g=np.array([z['group'] for z in test]);labels=sorted(set(g))
        for mode,o in r['models'].items():
            for typ in ('LR','ET'):
                q=o[typ][split];p0=np.asarray(q['probabilities'])
                check('prob_shape_range',len(p0)==len(y) and np.all((p0>=0)&(p0<=1)))
                check('Brier',abs(np.mean((p0-y)**2)-q['brier'])<1e-12)
                check('AUC',abs(roc_auc_score(y,p0)-q['auc'])<1e-12)
                check('Accuracy',np.mean((p0>=.5)==y)==q['accuracy'])
                for key,stats in q['contexts'].items():
                    attr,value=key.split('|');mask=np.array([str(z[attr])==value for z in test])
                    check('Context_Brier',abs(np.mean((p0[mask]-y[mask])**2)-stats['brier'])<1e-12)
        for pair in ('BASE->29','29->SIGN'):
            a0,b0=pair.split('->')
            for typ in ('LR','ET'):
                pa=np.asarray(r['models'][a0][typ][split]['probabilities']);pb=np.asarray(r['models'][b0][typ][split]['probabilities'])
                loss=(pa-y)**2-(pb-y)**2;per=np.array([np.mean(loss[g==k]) for k in labels]);rng=np.random.default_rng(12563027)
                re=per[rng.integers(len(per),size=(2000,len(per)))].mean(1);q=np.percentile(re,[100*.05/16,100*(1-.05/16)])
                o=r['gates'][pair][split][typ]
                check('gate_gain',abs(o['gain']-per.mean())<1e-12)
                check('gate_bounds',np.max(abs(q-o['bounds']))<1e-12)
                check('gate_pass',o['passes']==bool(q[0]>0))
    for typ in ('LR','ET'):
        winner=min((mode for mode in r['models'] if mode.startswith(('FAM_','IND_'))), key=lambda mode:(r['models'][mode][typ]['CAL']['brier'],mode))
        check('CAL_only',winner==r['CAL_exploratory_selection'][typ])
    # Current engine entry points on short finite input, missing/gap, constant, time order.
    tests={}
    for label,x in [('constant',np.ones(128)),('gap',np.r_[np.zeros(63),np.nan,np.zeros(64)]),('short',np.arange(4.))]:
        try:
            o=run.M.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=1.,clock_provenance='synthetic test')
            tests[label]={'status':o['status'],'available':sum(t['status'].startswith('AVAILABLE') for t in o['fields'].values())}
        except ValueError:tests[label]={'status':'ValueError','available':0}
        check('entrypoint_no_available',tests[label]['available']==0)
    result={'checks':dict(C),'total':sum(C.values()),'entrypoint_tests':tests,'source_measures_sha256':sha(a.measures),'source_results_sha256':sha(a.results)}
    Path(a.output).write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(result)
if __name__=='__main__':main()
