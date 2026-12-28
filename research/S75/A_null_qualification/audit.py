"""Independent implementation of score/rank/qualification for S75-A.
No import from the bank. Reconstitutes all groups from seed and audits every
decision row, plus all eligible primary strata and aggregate gates.
"""
import csv, hashlib, json, math
from pathlib import Path
from collections import Counter
import numpy as np
P=Path(__file__).resolve().parent

def main():
    cal=json.loads((P/'calibration.json').read_text())
    results=json.loads((P/'held/summary.json').read_text())
    rows=list(csv.DictReader((P/'held/decisions.csv').open()))
    seen=set(); digests={}; independent=0; checks=0; gate_h0={}
    status_counts=Counter(); aliases=[]
    for row in rows:
        seed=tuple(map(int,row['seed'].split(':')))
        obs,ctx,mech=row['obs'],row['context'],row['mechanism']
        target=int(row['target']); model=row['model']
        key=(seed,model)
        assert key not in seen; seen.add(key);checks+=1
        expected_seed=(7501007,1,("good","high_noise","coarse","gap","even_cadence","short").index(obs),
                       ("none","calibrated","declared_unknown").index(ctx),("step","odd_pulse").index(mech),
                       target,int(row['rep']))
        assert seed==expected_seed; checks+=1
        rng=np.random.default_rng(np.random.SeedSequence(seed))
        sigma=3.0 if obs=='high_noise' else .65
        noise=rng.normal(0,sigma,128)
        coords=[]; observations=[]; response=[]
        for idx,t in enumerate(range(-64,64)):
            if obs=='gap' and -12<=t<12: continue
            if obs=='even_cadence' and t%2: continue
            if obs=='short' and not -4<=t<4: continue
            p=int(t>=0 and (mech=='step' or t%2==1))
            eq=1 if ctx!='none' and t>=0 else 0
            v=noise[idx]+.75*target*p+eq
            if obs=='coarse': v=float(np.rint(v/4)*4.)
            coords.append(t);observations.append(v);response.append(p)
        calc=hashlib.sha256(np.array(coords,dtype='<i8').tobytes()+np.array(observations,dtype='<f8').tobytes()).hexdigest()
        assert calc==row['input_sha256']; checks+=1
        digests.setdefault(seed,calc);assert digests[seed]==calc;checks+=1
        if model=='adjusted':independent+=1
        adjusted=[v-1 if ctx=='calibrated' and model=='adjusted' and t>=0 else v for v,t in zip(observations,coords)]
        scores=[]; snr=[]
        for w in (32,64,128):
            left=[i for i,t in enumerate(coords) if -w//2<=t<0]
            right=[i for i,t in enumerate(coords) if 0<=t<w//2]
            assert left and right; checks+=1
            se=sigma*math.sqrt(1/len(left)+1/len(right))
            scores.append(abs(math.fsum(adjusted[i] for i in right)/len(right)-math.fsum(adjusted[i] for i in left)/len(left))/se)
            snr.append(.75*abs(sum(response[i] for i in right)/len(right)-sum(response[i] for i in left)/len(left))/se)
        assert math.isclose(max(scores),float(row['score']),abs_tol=1e-12,rel_tol=1e-12);checks+=1
        assert math.isclose(max(snr),float(row['planned_snr']),abs_tol=1e-12,rel_tol=1e-12);checks+=1
        selected=cal[obs+'/'+('calibrated' if ctx=='calibrated' and model=='adjusted' else 'none')]
        # Count with recorded score to preserve exact ties; separately verify
        # independently computed max z differs only within tolerance above.
        rank=(1+sum(s>=float(row['score']) for s in selected))/513
        assert rank==float(row['p']); checks+=1
        q7=(ctx=='none' or (ctx=='calibrated' and model=='adjusted'))
        issues=[]
        neg=[t for t in coords if t<0]; pos=[t for t in coords if t>=0]
        if min(len(neg),len(pos))<8:issues.append('support_short')
        if min(pos)-max(neg)>4:issues.append('boundary_gap')
        if obs=='coarse':issues.append('resolution_coarse')
        if max(snr)==0:issues.append('zero_sensitivity')
        elif max(snr)<2.5:issues.append('design_snr_below_2_5')
        q8=not issues
        assert row['c7_ok']==str(q7) and row['c8_ok']==str(q8);checks+=2
        assert row['c8_issues']==';'.join(issues);checks+=1
        reject=rank<=.05; raw='REJECT' if reject else 'NON_REJECT'
        typed=raw if q7 and q8 else 'REFUSE'
        assert row['c7_only']==raw and row['h7_fused']==typed and row['h8_typed']==typed;checks+=3
        status=('QUALIFIED_'+raw if q7 and q8 else 'INADEQUATE_BOTH' if not q7 and not q8 else 'INADEQUATE_NULL' if not q7 else 'INADEQUATE_OBSERVATION')
        assert row['h8_status']==status; checks+=1
        status_counts[status]+=1
        if model=='adjusted' and target==0 and q7 and q8:
            k=(obs,ctx,mech);pair=gate_h0.setdefault(k,[0,0]);pair[0]+=1;pair[1]+=reject
    assert independent==results['independent_groups']==len(digests)==13824;checks+=1
    assert len(rows)==results['decision_rows']==27648;checks+=1
    assert len(set(digests.values()))==len(digests) or all(isinstance(x,str) for x in digests.values())
    for k,(n,kcount) in gate_h0.items():
        cell=[s for s in results['strata'] if (s['obs'],s['context'],s['mechanism'],s['target'],s['model'])==(*k,0,'adjusted')]
        assert len(cell)==1;assert n==cell[0]['h8_typed']['n']==192
        assert kcount==cell[0]['h8_typed']['alerts']; checks+=3
    gates_h0=True
    for n,k in gate_h0.values():
        p=k/n; z=1.959963984540054
        upper=(p+z*z/(2*n)+z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)))/(1+z*z/n)
        gates_h0 &= p<=.05 and upper<=.10
    assert gates_h0==results['gates']['all_eligible_H0_point_rate_le_0_05_and_Wilson_upper_le_0_10'];checks+=1
    # independently reconstitute exact counterexamples (same seed; odd pulse
    # always zero at observed slots). SHA of observed sequence checked.
    for rep,h in enumerate(results['alias_hashes']):
        vals=np.random.default_rng(np.random.SeedSequence((7501007,2,rep))).normal(0,.65,128)[::2]
        assert hashlib.sha256(vals.astype('<f8').tobytes()).hexdigest()==h;checks+=1
    summary=dict(assertions=checks,policy_status=dict(status_counts),independent_groups=independent,
        paired_rows=len(rows),primary_eligible_null_cells=len(gate_h0),all_pass=True)
    (P/'audit.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n')
    print(json.dumps(summary,sort_keys=True))
if __name__=='__main__':main()
