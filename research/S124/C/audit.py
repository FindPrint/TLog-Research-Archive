#!/usr/bin/env python3
"""Independent summary audit from acquisition ledgers. Does not import campaign code."""
import argparse,json,math
from pathlib import Path
from collections import defaultdict,Counter
import numpy as np
CONTEXTS=('nominal','transfer','attrition','hidden_orientation')
TARGETS=('P','S');HS=(1,4,16)
POLICIES=('repeat','stationary_ind','stationary_corr','comobile','mixed','fixed_catalogue','adaptive_greedy','adaptive_catalogue','MC12','retrospective_F')
NAMES={'X0','T1','T2','A1','A2','A_cor','B1','B2','L','F'}
def main(r,rows):
    checks={}
    def ck(b,k):
        assert b,k
        checks[k]=checks.get(k,0)+1
    def near(a,b,k):ck(math.isclose(a,b,rel_tol=3e-12,abs_tol=3e-12),k)
    seen=set();group=defaultdict(list);facts={}
    fixed={'repeat':['T1','T2'],'stationary_ind':['A1','A2'],'stationary_corr':['A1','A_cor'],'comobile':['B1','B2']}
    for z in rows:
      k=(z['condition'],z['group'],z['h'],z['target'],z['policy'])
      ck(k not in seen,'unique_case_policy');seen.add(k)
      a,b,t,p=z['condition'],z['h'],z['target'],z['policy']
      ck(a in CONTEXTS and b in HS and t in TARGETS and p in POLICIES and 0<=z['group']<60,'scope')
      key=(a,b,t,z['group']);fact=(z['truth'],z['cue'])
      if key in facts:ck(facts[key]==fact,'paired_truth');elseNoop=0
      else:facts[key]=fact
      ck(len(z['used'])==3 and z['used'][0]=='X0' and len(set(z['used']))==3,'equal_attempt_cost')
      ck(set(z['used'])<=NAMES,'menu')
      ck(set(z['valid'])<=set(z['used']) and z['valid'][0]=='X0','acquired_only')
      ck(len(z['valid'])+z['fails']==3,'attrition_accounting')
      if p!='retrospective_F':ck('F' not in z['used'],'causal_menu')
      if a!='attrition':ck(z['fails']==0,'declared_support')
      if p in fixed:ck(z['used'][1:]==fixed[p],'fixed_plan')
      if p=='mixed':ck(z['used'][1:]==['T1','A1' if t=='P' else 'B1'],'semantic_plan')
      if p=='fixed_catalogue':ck(z['evaluations']==28,'static_enumeration')
      if p=='adaptive_greedy':ck(z['evaluations']==15,'greedy_count')
      if p in ('adaptive_catalogue','MC12'):ck(z['evaluations']==35,'causal_enumeration')
      if p=='retrospective_F':ck(z['evaluations']==44,'noncausal_enumeration')
      ck(z['var']>0 and math.isfinite(z['var']) and math.isfinite(z['pred']),'finite_estimate')
      lim=1.96*math.sqrt(z['var']);near(z['lo'],z['pred']-lim,'interval');near(z['hi'],z['pred']+lim,'interval')
      ck(z['sign']==(1 if z['lo']>0 else -1 if z['hi']<0 else 0),'strict_sign_gate')
      for hh in (b,'all'):group[a,t,hh,p].append(z)
    ck(len(rows)==len(seen)==240*3*2*10,'complete_ledger')
    ck(len(group)==len(r['summaries'])==4*2*4*10,'summary_keys')
    for z in r['summaries']:
      rr=group[z['condition'],z['target'],z['h'],z['policy']]
      n=len(rr);err=[x['pred']-x['truth'] for x in rr];keep=[x for x in rr if x['sign']]
      ck(z['n']==n,'n')
      near(z['mse'],math.fsum(x*x for x in err)/n,'mse');near(z['mae'],math.fsum(map(abs,err))/n,'mae');near(z['bias'],math.fsum(err)/n,'bias')
      near(z['nominal_interval_coverage'],sum(x['lo']<=x['truth']<=x['hi'] for x in rr)/n,'coverage')
      near(z['sign_coverage'],len(keep)/n,'sign_coverage')
      ck(z['false_signs']==sum(x['sign']!=(1 if x['truth']>0 else -1 if x['truth']<0 else 0) for x in keep),'false_signs')
      ck(z['failed_attempts']==sum(x['fails'] for x in rr),'failed_attempts')
      ck(z['any_failure']==sum(x['fails']>0 for x in rr),'fail_group')
      ck(z['future_used']==sum('F'in x['used'] for x in rr),'future_used')
      near(z['mean_plan_evaluations'],sum(x['evaluations'] for x in rr)/n,'evaluations')
      ck(z['plan_counts']==dict(Counter('+'.join(x['used'][1:]) for x in rr)),'plan_count')
    # paired bootstrap: recompute differences by group using a second aggregation.
    pairs=defaultdict(lambda:[None]*3)
    for z in rows:
        key=(z['condition'],z['target'],z['policy'],z['group'])
        pairs[key][HS.index(z['h'])]=(z['pred']-z['truth'])**2
    rb=np.random.default_rng(1240731)
    for z in r['paired_contrasts']:
        c,t,p,q=z['condition'],z['target'],z['candidate'],z['base']
        a=[math.fsum(pairs[c,t,p,i])/3 for i in range(60)];b=[math.fsum(pairs[c,t,q,i])/3 for i in range(60)]
        d=np.array(b)-a;gain=math.fsum(d)/60;relative=gain/(math.fsum(b)/60)
        near(z['gain'],gain,'paired_gain');near(z['relative_gain'],relative,'paired_relative')
        ind=rb.integers(0,60,(2500,60));ci=np.quantile(d[ind].mean(axis=1),[.025,.975])
        near(z['ci95_group_bootstrap'][0],ci[0],'paired_ci');near(z['ci95_group_bootstrap'][1],ci[1],'paired_ci')
        ck(z['positive_and_5pct']==bool(ci[0]>0 and relative>=.05),'gate')
    ck(len(r['paired_contrasts'])==48,'number_contrasts')
    g1=[z['positive_and_5pct'] for z in r['paired_contrasts'] if z['candidate']=='adaptive_catalogue' and z['base']=='fixed_catalogue' and z['condition']=='nominal']
    g2=[z['positive_and_5pct'] for z in r['paired_contrasts'] if z['candidate']=='MC12' and z['base']=='adaptive_catalogue' and z['condition']=='nominal']
    ck(len(g1)==len(g2)==2,'both_estimands')
    ck(r['gates']['G1_adaptive_both']==all(g1) and r['gates']['G2_MC_both']==all(g2),'primary_gates')
    return {'assertions':sum(checks.values()),'checks':checks,'scope':'independent ledger and paired summaries; no model re-training or latent access claim beyond inspection of policy signature'}
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('result',type=Path);a.add_argument('rows',type=Path);a.add_argument('out',type=Path);args=a.parse_args()
 z=main(json.loads(args.result.read_text()),json.loads(args.rows.read_text()));args.out.write_text(json.dumps(z,sort_keys=True,indent=2)+'\n');print(z['assertions'])
