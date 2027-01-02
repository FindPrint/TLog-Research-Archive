#!/usr/bin/env python3
"""Designed adversarial common-gain witnesses, external catalogue."""
from pathlib import Path
import argparse,json
import numpy as np
from bench import Lab,heldworlds,devworlds,run_policy,cardinal
from generators import GENERATORS
H=Path(__file__).resolve().parent
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=H/'gain_bias.json');args=ap.parse_args()
    rr={}
    for name,Gen in GENERATORS.items():
        g=Gen();lab=Lab(g);d,_,rng=devworlds(g);heldix=rng.choice(np.setdiff1d(np.arange(g.N),d),96,replace=False)
        forbidden=set(map(int,d))|set(map(int,heldix));seed=g.seed+71;rng=np.random.default_rng(seed)
        ia=g.names.index('A');ig=g.names.index('gain');ai=ia;gi=ig
        elig=[i for i,t in enumerate(g.params) if i not in forbidden and t[ai]==t[gi]==.8 and (t[0]=='RELAX' and t[3]==0. if name=='G1' else t[0]=='MONO')]
        ix=rng.choice(elig,24,replace=False)
        dev=json.loads((H/(name+'_DEV.json')).read_text());conf=dev['choices']['0.5']['selected'];budget=dev['budgets']['0.5']
        count={'worlds':0,'nonempty_oracle':0,'nonempty_fast':0,'true_state_excluded':0,'wrong_amplitude_singleton':0,'wrong_gain_singleton':0,'true_gain_measurement_refutes':0,'fast_full_equal_oracle':0,'fast_complete':0}
        wc=[];checks=0;max_alias=0.
        for idx in ix:
            t=g.params[idx];alternate=list(t);alternate[ai]=alternate[gi]=1.2;alternate=tuple(alternate)
            true=g.direct(t)
            if name=='G1':scale=g.t/31
            else:scale=g.t/3
            drift=np.r_[t[-2]*scale,(t[-2]+t[-1])*scale]
            hidden=2.25*(true-drift)+drift
            err=float(np.max(np.abs(hidden-g.direct(alternate))));assert err<1e-10;checks+=1;max_alias=max(max_alias,err)
            obs=hidden+rng.uniform(-.03,.03,64)
            oracle=run_policy(lab,'EXACT',obs,0,lab.strat,None);fast=run_policy(lab,'FAST_ROBUST',obs,budget,lab.strat,conf)
            e=oracle['safe']['all'];s=fast['safe']['all'];assert np.all(~e|s);checks+=1
            pa={g.params[j][ai] for j in np.flatnonzero(e)};pg={g.params[j][gi] for j in np.flatnonzero(e)}
            independent_gain=t[gi]+rng.uniform(-.03,.03)
            gainok=np.abs(np.array([tt[gi] for tt in g.params])-independent_gain)<=.03+1e-10
            count['worlds']+=1;count['nonempty_oracle']+=int(e.any());count['nonempty_fast']+=int(s.any());count['true_state_excluded']+=int(not e[idx]);count['wrong_amplitude_singleton']+=int(len(pa)==1 and t[ai] not in pa);count['wrong_gain_singleton']+=int(len(pg)==1 and t[gi] not in pg);count['true_gain_measurement_refutes']+=int(not np.any(e&gainok));count['fast_full_equal_oracle']+=int(np.array_equal(s,e));count['fast_complete']+=int(not np.any(s&~fast['complete']))
            if len(wc)<3:wc.append({'nominal':t,'alternate':alternate,'amplitude_candidates':sorted(pa),'gain_candidates':sorted(pg),'oracle_count':int(e.sum()),'independent_gain_count':int(np.sum(e&gainok))})
        rr[name]={'checks':checks,'max_alias_float_error':max_alias,'counts':count,'witness_examples':wc,'disjoint_primary_base_states':True}
    args.output.write_text(json.dumps(rr,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n');print(json.dumps(rr,indent=2))
if __name__=='__main__':main()
