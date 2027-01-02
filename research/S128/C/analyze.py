"""S128-C predeclared group-level comparisons and separate actual timing summary."""
import argparse,json,collections
from pathlib import Path
import numpy as np
from run import POLICIES,sha,dump
def summarize(j):
    groups=j['groups'];out={}
    for split in ('HELD','STRESS'):
      for cx in sorted({g['context'] for g in groups if g['split']==split}):
        ss=[g for g in groups if g['split']==split and g['context']==cx]
        for policy in POLICIES:
            q=[p for g in ss for w in g['worlds'] for p in w['policies'] if p['policy']==policy]
            out[f'{split}|{cx}|{policy}']={'n':len(q),'groups':len(ss),'correct_L':sum(p['correct_L'] for p in q),'false_L':sum(p['false_L'] for p in q),
              'correct_K':sum(p['correct_K'] for p in q),'false_K':sum(p['false_K'] for p in q),'true_states_retained':sum(p['truth_state_retained'] for p in q),
              'true_state_exists':sum(p['truth_state_exists'] for p in q),'true_labels_retained':sum(p['truth_label_retained'] for p in q),'unknown_retained':sum(p['unknown_retained'] for p in q),
              'empty_U':sum(not p['U'] for p in q),'empty_L':sum(not p['L'] for p in q),'empty_K':sum(not p['K'] for p in q),
              'U_label_singleton_no_K':sum(p['upper_labels']==1 and not p['K'] for p in q),'U_label_singleton_no_L':sum(p['upper_labels']==1 and not p['L'] for p in q),
              'mean_U_labels':float(np.mean([p['upper_labels'] for p in q])),'mean_L':float(np.mean([len(p['L']) for p in q])),'mean_K':float(np.mean([len(p['K']) for p in q])),
              'cost_readings':sum(p['cost_readings'] for p in q),'evaluations':sum(p['evaluations'] for p in q),'draws':sum(p['draws'] for p in q),'actions':dict(collections.Counter(a for p in q for a in p['actions']))}
    gates={};held=[g for g in groups if g['split']=='HELD']
    for pol in ('JOINT_EXACT','MC8_JOINT','FIX_MAIN','FIX_AUX'):
        per=[];safe=True
        for g in held:
            dif=[]
            for w in g['worlds']:
                p={q['policy']:q for q in w['policies']}
                dif.append(int(p[pol]['correct_K'])-int(p['EXACT_U']['correct_K']))
                safe &= all(p[t]['truth_state_retained'] and not p[t]['false_K'] and not p[t]['false_L'] for t in (pol,'EXACT_U'))
            per.append(float(np.mean(dif)))
        r=np.array(per);rng=np.random.default_rng(12863025);q=r[rng.integers(len(r),size=(2000,len(r)))].mean(1);bounds=np.quantile(q,[.05/8,1-.05/8])
        gates[pol+'-EXACT_U']={'gain':float(r.mean()),'bounds':bounds.tolist(),'n_groups':len(r),'qualified_safe':bool(safe),'passes':bool(safe and bounds[0]>0)}
    stats={}
    for split in ('CAL','HELD','STRESS'):
      for cx in sorted({g['context'] for g in groups if g['split']==split}):
        ss=[g for g in groups if g['split']==split and g['context']==cx]
        stats[f'{split}|{cx}']={'n_groups':len(ss),'groups_covered':sum(g['stat_group_covered'] for g in ss),'worlds':sum(len(g['worlds']) for g in ss),
             'worlds_covered':sum(g['stat_worlds_covered'] for g in ss),'worlds_contained_statistical_box':sum(g['stat_worlds_contained'] for g in ss)}
    diff={}
    for cx in CONTEXTS:
        ss=[{q['policy']:q for q in w['policies']} for g in held if g['context']==cx for w in g['worlds']]
        diff[cx]={'n':len(ss),'duplicate_weight_changed_plan':sum(z['MC_DUP8']['actions']!=z['MC8_JOINT']['actions'] for z in ss),'prior_changed_plan':sum(z['MC_PRIOR8']['actions']!=z['MC8_JOINT']['actions'] for z in ss)}
    return {'context_results':out,'primary_gates_K':gates,'calibration':j['calibration'],'statistical_coverage':stats,'prior_duplicate_sensitivity_common_uniform':diff}
CONTEXTS=('nominal','wide_aux','outer','missing')
def timing(path):
    rows=json.loads(Path(path).read_text())['records'];out={}
    for p in POLICIES:
        t=[r for r in rows if r['split']=='HELD' and r['policy']==p]
        ms=np.asarray([r['planning_ns']/1e6 for r in t]);out[p]={'n':len(t),'planning_ms_median':float(np.median(ms)),'planning_ms_p95':float(np.percentile(ms,95)),'update_ms_median':float(np.median([r['update_ns']/1e6 for r in t])),
             'evaluations_mean':float(np.mean([r['evaluations'] for r in t])),'draws_mean':float(np.mean([r['draws'] for r in t]))}
    return {'scope':'measured non-deterministic planning/update wall time, excludes precomputed common masks, measurement and qualification costs','timings':out}
def main():
    p=argparse.ArgumentParser();p.add_argument('--results',required=True);p.add_argument('--timing',required=True);p.add_argument('--summary',required=True);p.add_argument('--timing-summary',required=True);a=p.parse_args()
    j=json.loads(Path(a.results).read_text());out=summarize(j);out['source_sha256']=sha(a.results);dump(a.summary,out);dump(a.timing_summary,timing(a.timing));print(out['primary_gates_K'])
if __name__=='__main__':main()
