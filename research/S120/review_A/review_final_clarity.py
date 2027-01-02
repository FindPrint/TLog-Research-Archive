#!/usr/bin/env python3
"""Final R1 wording and joint-label consistency audit, separate from frozen oracle."""
import argparse,copy,hashlib,json
from pathlib import Path
import test_review as tr
def main():
    p=argparse.ArgumentParser();p.add_argument('--candidate',type=Path,required=True);p.add_argument('--output',type=Path,default=tr.HERE/'clarity.json'); a=p.parse_args()
    m=tr.load(a.candidate,'r1_joint_review'); checks={}
    def check(k,b):checks[k]=bool(b);assert b,k
    r=tr.make(('R','R','F','D'),('red','blue','red','blue'))
    for j,h in enumerate(r['catalog']['hypotheses']):h['labels']['mechanism']='X' if j in (0,2) else 'Y'
    x=m.finite_inverse_catalog(r)
    check('scope_no_exact_E_misstatement',x['scope']=='CONDITIONAL_LOWER_UPPER_COMPATIBILITY_IN_DECLARED_FINITE_CATALOG')
    check('joint_labels_documented', 'Marginal labels are not a Cartesian product' in x['certificate_contract']['joint_labels'])
    for name,view in x['views'].items():
        ids=set(view['not_excluded_ids']);rows={h['id']:h['labels'] for h in r['catalog']['hypotheses']}
        for q in r['questions']:
            expected={}
            for h in ids:expected.setdefault(rows[h][q],set()).add(h)
            observed={k:set(v) for k,v in view['questions'][q]['label_members'].items()}
            check(name+'_'+q+'_membership_exact',observed==expected)
        join={(q,m) for q,hs in view['questions']['q']['label_members'].items() for m,ms in view['questions']['mechanism']['label_members'].items() if set(hs)&set(ms)}
        check(name+'_joint_tuple_no_cartesian_fabrication',join=={(rows[h]['q'],rows[h]['mechanism']) for h in ids})
    for f in tr.FLAGS:
        t=copy.deepcopy(r);t['certificate_contract'][f]=False;v=m.finite_inverse_catalog(t);d=v['acquisition_diagnostic']
        check(f+'_blocked_no_exact_retention','exact_compatibility_retained' not in d and d['conditional_bounds_retained'] and d['status']=='ABSTAIN_UNVALIDATED_DECLARATIONS')
    d=x['acquisition_diagnostic']
    check('qualified_acquisition_conditional_not_exact','exact_compatibility_retained' not in d and d['conditional_bounds_retained'])
    out={'candidate_sha256':hashlib.sha256(a.candidate.read_bytes()).hexdigest(),'checks':checks,'assertions':len(checks),'all_passed':True}
    a.output.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('PASS',len(checks))
if __name__=='__main__':main()
