"""Group-level summaries and pre-gelled gates. Timings separate and non-reproducible."""
import argparse,json,collections,statistics
from pathlib import Path
import numpy as np
from run import POLICIES,STATES,sha,dump
def summarize(results):
    groups=results['groups'];out={}
    for split in ('DEV','HELD','STRESS'):
      for context in sorted({g['context'] for g in groups if g['split']==split}):
        ss=[g for g in groups if g['split']==split and g['context']==context]
        for policy in POLICIES:
          r=[q for g in ss for w in g['worlds'] for q in w['policies'] if q['policy']==policy]
          q=[z for z in r if z['status']!='REFUSED_C8']
          out[f'{split}|{context}|{policy}']={'n_worlds':len(r),'n_groups':len(ss),'qualified':len(q),'correct_unique':sum(z['correct_unique'] for z in q),'false_unique':sum(z['false_unique'] for z in q),
              'state_truth_retained':sum(z['state_truth_retained'] for z in q),'label_truth_retained':sum(z['label_truth_retained'] for z in q),'true_state_exists':sum(z['truth_state_exists'] for z in q),
              'no_witness':sum(not z['L'] for z in q),'empty_upper':sum(not z['U'] for z in q),'upper_single_label_without_witness':sum(z['upper_labels']==1 and not z['L'] for z in q),
              'L_eq_E_eq_U':sum(z['L']==z['E']==z['U'] for z in q),'mean_upper_labels':float(np.mean([z['upper_labels'] for z in q])) if q else None,
              'mean_L':float(np.mean([len(z['L']) for z in q])) if q else None,'mean_E':float(np.mean([len(z['E']) for z in q])) if q else None,'mean_U':float(np.mean([len(z['U']) for z in q])) if q else None,
              'pair_cost':sum(z['cost_pairs'] for z in q),'interval_row_evaluations':sum(z['interval_row_evaluations'] for z in q),'MC_draws':sum(z['draws'] for z in q)}
    held=[g for g in groups if g['split']=='HELD'];gates={}
    for p in ('MC8','FIX_MAIN','FIX_AUX'):
        per=[]
        for g in held:
            x=[next(q for q in w['policies'] if q['policy']==p)['correct_unique'] for w in g['worlds']]
            y=[next(q for q in w['policies'] if q['policy']=='EXACT')['correct_unique'] for w in g['worlds']]
            per.append(float(np.mean(np.asarray(x,int)-np.asarray(y,int))))
        rng=np.random.default_rng(12763020);z=np.array(per);draw=z[rng.integers(len(z),size=(2000,len(z)))].mean(1);bounds=np.quantile(draw,[.05/6,1-.05/6])
        valid=all(q['state_truth_retained'] and not q['false_unique'] for g in held for w in g['worlds'] for q in w['policies'] if q['policy'] in (p,'EXACT'))
        gates[p+'-EXACT']={'groups':len(z),'gain':float(np.mean(z)),'bounds':bounds.tolist(),'truth_retained_no_false_unique':valid,'passes':bool(valid and bounds[0]>0)}
    incomplete={}
    for split in ('DEV','HELD','STRESS'):
        for cx in sorted({g['context'] for g in groups if g['split']==split}):
            worlds=[w for g in groups if g['split']==split and g['context']==cx for w in g['worlds'] if w['incomplete'] is not None]
            inc=[w['incomplete']['ignored_declaration'] for w in worlds];block=[w['incomplete']['declared_incomplete'] for w in worlds]
            incomplete[f'{split}|{cx}']={'n':len(worlds),'ignored_false_unique':sum(q['false_unique'] for q in inc),'ignored_correct_unique':sum(q['correct_unique'] for q in inc),'true_label_retained':sum(q['label_truth_retained'] for q in inc),'true_state_retained':sum(q['state_truth_retained'] for q in inc),'empty':sum(not q['U'] for q in inc),'blocked':sum(q['blocked'] and q['answer'] is None for q in block),'unknown_retained':sum(w['incomplete']['explicit_OTHER']['unknown_retained'] for w in worlds)}
    # Compare approximate strategy choices under multiplicities vs explicit prior assumptions, not a posterior.
    perturb={}
    for split in ('HELD','DEV'):
      for cx in sorted({g['context'] for g in groups if g['split']==split}):
        rows=[{q['policy']:q for q in w['policies']} for g in groups if g['split']==split and g['context']==cx for w in g['worlds']]
        perturb[f'{split}|{cx}']={'n':len(rows),
          'MC_uniform_vs_prior_different_actions':sum(w['MC8']['actions']!=w['MC_PRIOR8']['actions'] for w in rows),
          'MC_uniform_vs_duplicate_different_actions':sum(w['MC8']['actions']!=w['MC_ROW_DUP8']['actions'] for w in rows)}
    return {'contexts':out,'gates':gates,'incomplete':incomplete,'prior_sampling_differences':perturb}
def timing_summary(path):
    rows=json.loads(Path(path).read_text())['records'];s={}
    for policy in POLICIES:
        arr=[r for r in rows if r['split']=='HELD' and r['policy']==policy]
        ms=[r['planning_ns']/1e6 for r in arr];u=[r['update_ns']/1e6 for r in arr]
        s[policy]={'n':len(arr),'planning_ms_median':float(np.median(ms)),'planning_ms_p95':float(np.percentile(ms,95)),'update_ms_median':float(np.median(u)),'row_evaluations_mean':float(np.mean([r['interval_row_evaluations'] for r in arr])),'draws_mean':float(np.mean([r['draws'] for r in arr]))}
    return {'scope':'observed wall planning/update on same host, not total acquisition cost; non-deterministic; exact duplicate checking overhead outside measured score computation except list creation','timings':s}
def main():
    p=argparse.ArgumentParser();p.add_argument('--results',required=True);p.add_argument('--timings',required=True);p.add_argument('--summary',required=True);p.add_argument('--timing-summary',required=True);a=p.parse_args()
    j=json.loads(Path(a.results).read_text());s=summarize(j);s['source_sha256']=sha(a.results);dump(a.summary,s);dump(a.timing_summary,timing_summary(a.timings));print(s['gates'])
if __name__=='__main__':main()
