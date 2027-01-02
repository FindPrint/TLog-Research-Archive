"""Exploratory, not pre-gelled: common seeds independent of latent world, same observation and catalog."""
import argparse,collections,json
from pathlib import Path
import numpy as np
from run import ACTIONS,STATES,SEED,clique_masks,update,outcome
p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--output',required=True);a=p.parse_args()
groups=json.loads(Path(a.evidence).read_text())['groups'];out=[];checks=0
for g in groups:
 if g['split']=='DEV' or g['context']=='invalid_declared':continue
 opts={k:{'ideal':np.array(o['ideal']),'response':np.array(o['responses']),'eps':o['eps']} for k,o in g['evidence'].items()}
 masks={k:clique_masks(v,k) for k,v in opts.items()}
 for policy in ('MC4','MC16','RANDOM'):
    for state in range(9):
        # The exact same seed is assigned to all nine counterfactual worlds in each group.
        # Future random draws may differ when observed feasible sets differ (which is legitimate).
        rng=np.random.default_rng(np.random.SeedSequence([SEED,987,('DEV','HELD','STRESS').index(g['split']),g['rep'],('MC4','MC16','RANDOM').index(policy)]))
        candidates=list(range(9));history=[]
        for step in range(2):
            remaining=[aa for aa in ACTIONS if aa not in history]
            if policy=='RANDOM':action=str(rng.choice(remaining))
            elif not candidates:action=remaining[0]
            else:
                sample=rng.choice(candidates,4 if policy=='MC4' else 16,replace=True).tolist()
                score={aa:max(sum(q>>s&1 for s in sample) for q in masks[aa]) for aa in remaining}
                action=min(remaining,key=lambda aa:(score[aa],aa))
            history.append(action)
            before=candidates
            candidates=update(candidates,action,state,g['context'],opts)
            # Reflect all predicted & observed effects; absolute errors and candidates unchanged.
            reflected={k:{'ideal':-v['ideal'],'response':-v['response'],'eps':v['eps']} for k,v in opts.items()}
            assert candidates==update(before,action,state,g['context'],reflected);checks+=1
        out.append({'group':g['group'],'context':g['context'],'split':g['split'],'state':state,'policy':policy}|outcome(candidates,state,history))
    batch=[r for r in out if r['group']==g['group'] and r['policy']==policy]
    assert len({r['actions'][0] for r in batch})==1;checks+=1
summary={}
for cx in sorted({r['context'] for r in out}):
 for policy in ('MC4','MC16','RANDOM'):
    r=[z for z in out if z['context']==cx and z['policy']==policy]
    summary[cx+'|'+policy]={'n':len(r),'correct_unique':sum(z['correct_unique'] for z in r),'false_unique':sum(z['false_unique'] for z in r),'retained':sum(z['retained'] for z in r),'mean_cardinality':float(np.mean([len(z['remaining']) for z in r]))}
Path(a.output).write_text(json.dumps({'scope':'POST HOC: seed group/common policy only, not latent world; primary unchanged; sign reflection algebra verified','checks':checks,'summary':summary,'rows':out},sort_keys=True,indent=2)+'\n')
print(summary)
