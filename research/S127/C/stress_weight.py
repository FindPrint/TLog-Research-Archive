"""POST HOC common random numbers: isolate weighting/duplicate representation from seed variation."""
import argparse,json
from pathlib import Path
import numpy as np
from run import SEED,STATES,LABELS,ACTIONS,prediction,compat,worst,status
p=argparse.ArgumentParser();p.add_argument('--results',required=True);p.add_argument('--output',required=True);a=p.parse_args()
j=json.loads(Path(a.results).read_text());out=[]
for g in j['groups']:
    if g['split']!='HELD':continue
    c,bounds,eps=prediction(g['context'])
    # One fixed uniform matrix for all modes and all states in this group. No latent index enters the seed.
    rng=np.random.default_rng(np.random.SeedSequence([SEED,999,g['rep']]))
    u=rng.random((3,8))
    for w in g['worlds']:
        M=compat(w['observations'],c,bounds);row={}
        for policy in ('UNIFORM','DUPLICATED','EXPLICIT_PRIOR'):
            L=set(range(50));E=L.copy();U=L.copy();hist=[];samples=[]
            for k in range(3):
                cand=sorted(U);choices=[q for q in ACTIONS if q not in hist]
                weight=np.ones(len(cand)) if policy=='UNIFORM' else np.array([3 if STATES[i][2]==1 else 1 for i in cand],float) if policy=='DUPLICATED' else np.array([8 if STATES[i][:2]==(0,0) or STATES[i][2]==1 else 1 for i in cand],float)
                if cand:
                    cdf=np.cumsum(weight)/weight.sum();cdf[-1]=1.;sample=[cand[i] for i in np.searchsorted(cdf,u[k],side='right')]
                    scores={q:worst(sample,q,bounds,eps) for q in choices};a0=min(choices,key=lambda q:(scores[q],q))
                else:a0=choices[0];sample=[]
                samples.append(sample);hist.append(a0);ll,ee,uu=M[a0];L&=ll;E&=ee;U&=uu
                assert L<=E<=U
            row[policy]={'actions':hist,'samples':samples}|status(L,U,w['true_state'])
        out.append({'group':g['group'],'context':g['context'],'state':w['state_index'],'policies':row})
summary={}
for cx in sorted({r['context'] for r in out}):
    z=[r['policies'] for r in out if r['context']==cx]
    summary[cx]={p:{'unique_correct':sum(r[p]['correct_unique'] for r in z),'false_unique':sum(r[p]['false_unique'] for r in z)} for p in ('UNIFORM','DUPLICATED','EXPLICIT_PRIOR')}
    summary[cx]['n']=len(z)
    summary[cx]['different_path_duplicate_vs_uniform']=sum(r['DUPLICATED']['actions']!=r['UNIFORM']['actions'] for r in z)
    summary[cx]['different_path_prior_vs_uniform']=sum(r['EXPLICIT_PRIOR']['actions']!=r['UNIFORM']['actions'] for r in z)
Path(a.output).write_text(json.dumps({'scope':'POST_HOC: common group uniform draws; weighting isolated from RNG seed; no learned prior or posterior','summary':summary,'rows':out},sort_keys=True,separators=(',',':'))+'\n')
print(summary)
