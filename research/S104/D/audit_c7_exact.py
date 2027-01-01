#!/usr/bin/env python3
"""Post-hoc exact finite-randomization audit on previously inspected nominal schedules.
No new reserved draws. This checks the theoretical probability conditional on
each outcome schedule, not a second empirical confirmation."""
from s104_d import *
def main():
    p=argparse.ArgumentParser();p.add_argument("--records",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    records=json.loads(a.records.read_text())
    ma,ia,mc,ic,wa,wc,rows=assignment_matrices()
    rng=np.random.default_rng(10407031); output={}
    for scenario in SCENARIOS7[:2]:
        p_list=[]; realized=[]; count_check=0
        for w in range(600):
            z=rng.normal(size=16);E=rng.normal(size=(16,6));idx=int(rng.integers(len(rows)))
            rr=records[SCENARIOS7.index(scenario)*600+w]
            assert tuple(rr["assignment"])==rows[idx]
            y=z[:,None]*SIGNS+.7*E
            if scenario=="null_strata": y[8:]+=3*SIGNS
            y[:8]-=y[:8].mean(0); y[8:]-=y[8:].mean(0)
            stat=np.abs(wc@(y/np.sqrt(np.mean(y*y,axis=0))))
            maxstat=stat.max(1); rank=len(stat)-np.searchsorted(np.sort(maxstat),maxstat-1e-12,side="left")
            reject=rank/len(rank)<=.05
            assert reject.sum()<=int(len(rank)*.05)
            decision=bool(reject[idx]);assert decision==any(rr["decisions"]["conditional_maxT"])
            p_list.append(float(reject.mean()));realized.append(decision);count_check+=len(rank)
        # exact independent Bernoulli convolution conditional on outcome schedules
        pmf=np.array([1.])
        for p0 in p_list: pmf=np.convolve(pmf,[1-p0,p0])
        k=sum(realized);output[scenario]={"all_assignments_audited":count_check,"per_schedule_max_level":max(p_list),"average_exact_conditional_level":float(np.mean(p_list)),"expected_rejections":float(sum(p_list)),"observed_rejections":k,"conditional_upper_tail_probability":float(pmf[k:].sum()),"conditional_lower_tail_probability":float(pmf[:k+1].sum()),"sum_probability":float(pmf.sum())}
    writej(a.output,output)
if __name__=="__main__":main()
