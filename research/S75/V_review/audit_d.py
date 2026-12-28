"""Independent S75-D structural/gate/physical-reference audit, no monolith execution."""
import argparse, hashlib, json, math, zipfile
from pathlib import Path
from collections import defaultdict
import numpy as np

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sign(v,r):return None if v is None else (v>r+.25)-(v<r-.25)
def val(x,e):return x['estimates'][e]['value']
def eq(a,b):
    if a is None or b is None:assert a is b
    else:assert math.isclose(a,b,rel_tol=1e-13,abs_tol=1e-13),(a,b)
def load(p):return json.loads(p.read_text())

def audit(folder):
    checkpoint=folder/'S75_D_PREHELD.zip'
    assert sha(checkpoint)=='ff7f6803ffac8082e53ac5540cd07140aca7c87ed69d4cda7fd2d83ed5a9f742'
    with zipfile.ZipFile(checkpoint) as z:
        assert z.testzip() is None
        for n in ('FROZEN.sha256','SOURCE.sha256','protocol.json','run_s75d.py'):assert (folder/n).read_bytes()==z.read(n)
    for m in ('FROZEN.sha256','SOURCE.sha256'):
        for line in (folder/m).read_text().splitlines():
            h,n=line.split(maxsplit=1);assert sha(folder/n)==h
    p=load(folder/'protocol.json');s=load(folder/'held/summary.json');rows=load(folder/'held/estimates.json');bats=load(folder/'held/batteries.json');phy=load(folder/'held/physical_modes.json')
    ix={(r['D'],r['d'],r['g'],r['topology'],r['source'],r['view']):r for r in rows}
    groups={(r['D'],r['d'],r['g']) for r in rows};assert len(groups)==s['groups']==72 and len(rows)==len(ix)==s['rows']==4536
    assert len(bats)==s['batteries']==54 and sum(len(b['qualified']['fields']) for b in bats)==s['battery_fields']==1566
    assert len(phy)==s['physical_mode_rows']==54
    for r in s['sign_accuracy']:
        d=r['d'];e=r['estimator'];n=0;v=[]
        for D,g_d,g in groups:
            if g_d==d:
                n+=1;v.append(val(ix[(D,d,g,r['topology'],r['source'],'base')],e))
        available=[w for w in v if w is not None];correct=sum(sign(w,r['reference'])==sign(d,r['reference']) for w in v)
        assert [n,len(available),correct]==[r['groups'],r['available'],r['correct']]
        eq(len(available)/n,r['coverage']);eq(correct/n,r['accuracy_all'])
        eq(float(np.median([abs(w-d)for w in available])) if available else None,r['median_abs_error'])
    for r in s['measurement_stability']:
        e=r['estimator']; comp=0; flips=0; by=defaultdict(lambda:[0,0,0])
        for G in groups:
            d=G[1];key=G+(r['topology'],r['source']);a=val(ix[key+('base',)],e);b=val(ix[key+(r['view'],)],e);by[str(d)][0]+=1
            if a is not None and b is not None:
                diff=sign(a,r['reference'])!=sign(b,r['reference']);comp+=1;flips+=diff;by[str(d)][1]+=1;by[str(d)][2]+=diff
        assert comp==r['comparable'] and flips==r['flips'] and by==r['by_d'];eq(comp/len(groups),r['coverage']);eq(flips/comp if comp else None,r['flip_rate'])
    rank_config=defaultdict(dict)
    for r in s['paired_ranking']:
        values=[];fn=r['function']
        for G in groups:
            a=ix[G+(r['confined_topology'],r['source'],r['view'])];b=ix[G+('free',r['source'],r['view'])]
            assert a['L']==b['L'] and a['n']==b['n'];v=val(a,r['estimator']);w=val(b,r['estimator'])
            if v is None or w is None:continue
            # identity: shared positive factor preserves ordering for n>1.
            if fn=='tlog_L' and a['L']==1:values.append(.5)
            elif fn=='tlog_L' and a['L']<1:values.append(1 if v>w else .5 if v==w else 0)
            else:values.append(1 if v<w else .5 if v==w else 0)
        assert len(values)==r['comparable'];eq(sum(values)/len(values) if values else None,r['paired_ranking_accuracy'])
        rank_config[(r['estimator'],r['source'],r['confined_topology'],r['reference'],r['view'])][fn]=r['paired_ranking_accuracy']
    for d in rank_config.values():assert len({d[t] for t in ('d_minus_r','tlog_n','tsqrt_n','tlinear_n')})==1
    assert len(rank_config)==s['ranking_identity_checks']==192
    for r in s['unit_invariance']:
        deltas=[];missing=0;e=r['estimator']
        for G in groups:
            k=G+(r['topology'],r['source']);a=val(ix[k+('base',)],e);b=val(ix[k+(r['view'],)],e)
            if a is not None and b is not None:deltas.append(abs(a-b))
            elif (a is None)!=(b is None):missing+=1
        assert len(deltas)==r['comparable'] and missing==r['unavailability_mismatch'];eq(max(deltas) if deltas else None,r['max_abs_diff'])
    for r in s['delay_geometry']:
        values=[];comp=0;flips=0;e=r['estimator']
        for G in groups:
            k=G+(r['topology'],'scalar_delay');a=val(ix[k+('m8_tau2',)],e);b=val(ix[k+(f'm{r["m"]}_tau{r["tau"]}',)],e)
            if b is not None:values.append(b)
            if a is not None and b is not None:comp+=1;flips+=sign(a,4)!=sign(b,4)
        assert comp==r['comparable'] and flips==r['r4sign_flips_from_base'] and len(values)==r['available'];eq(float(np.median(values)) if values else None,r['median'])
    gate_info=[]
    for e in ('TwoNN','LevinaBickel'):
        r4=[x for x in s['sign_accuracy'] if x['estimator']==e and x['source']=='iid_direct' and x['reference']==4]
        st=[x for x in s['measurement_stability'] if x['estimator']==e and x['reference']==4]
        rank=[x for x in s['paired_ranking'] if x['estimator']==e and x['reference']==4 and x['function']=='tlog_n' and x['view']=='base']
        delay=[x for x in s['delay_geometry'] if x['estimator']==e]
        original_gates=dict(estimator=e,iid_ref4=all(x['accuracy_all']>=.8 and x['coverage']>=.8 for x in r4),measurement_stability=all(x['coverage']>=.9 and x['flip_rate'] is not None and x['flip_rate']<=.05 for x in st),confinement_pair=all(x['comparable']/x['groups']>=.9 and x['paired_ranking_accuracy'] is not None and x['paired_ranking_accuracy']>=.7 for x in rank))
        assert original_gates==next(x for x in s['gates'] if x['estimator']==e)
        delay_pass=all(x['comparable']/x['groups']>=.9 and x['r4sign_flips_from_base']/x['comparable']<=.05 for x in delay if x['comparable']) and all(x['comparable']>0 for x in delay)
        gate_info.append(dict(implemented=original_gates,delay_additional_stability_control=delay_pass,full_n_w_m_tau_stability=original_gates['measurement_stability'] and delay_pass,periodic_m4_vs_m8=next(x for x in delay if x['topology']=='periodic' and x['m']==4 and x['tau']==2)))
    max_se=0.
    for r in phy:
        if r['topology']=='free':assert r['rate'] is None;expected=r['d']*r['t']
        else:
            rate=math.pi**2/(2*r['L']**2)*(4 if r['topology']=='periodic' else 1)
            eq(rate,r['rate']);expected=math.exp(-rate*r['t'])
        eq(expected,r['expected']);eq((r['estimated']-expected)/r['SE'],r['standardized_error']);max_se=max(max_se,abs(r['standardized_error']))
    for e in s['analytic_exact']:
        a=e['d']-e['r'];assert a==e['d_minus_r'] and e['same_exact_score_both_topologies'];eq(a*math.log(e['n']),e['Tlog']);eq(a*math.log(e['L']),e['Tlog_L'])
    for n in ('estimates.json','batteries.json','physical_modes.json','summary.json'):assert (folder/'held'/n).read_bytes()==(folder/'replay'/n).read_bytes()
    return dict(status='PASS_RECOMPUTATION',groups=72,views=len(rows),batteries=54,ranking_cells=len(s['paired_ranking']),common_factor_rank_identities=len(rank_config),sign_accuracy_cells=len(s['sign_accuracy']),measurement_stability_cells=len(s['measurement_stability']),delay_cells=len(s['delay_geometry']),unit_cells=len(s['unit_invariance']),analytic_rows=len(s['analytic_exact']),physical_reference_cells=54,max_abs_mc_se=max_se,gates=gate_info,replay_files_byte_exact=4,protocol_note='The implemented measurement_stability gate is n,w-only; the frozen primary-controls description also mentions m,tau, which are separately reported. Appending those delay controls leaves both estimates failed; the frozen gate definition and result are unchanged.',checkpoint_sha256=sha(checkpoint),checkpoint_remote_commit='f59bc0a8935048de6b2c01fedf5862b6f1fbf3fd',checkpoint_remote_readback='byte exact (root verified before GO)')
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    args.output.write_text(json.dumps(audit(args.root/'d'),sort_keys=True,indent=2,allow_nan=False)+'\n');print('PASS S75-D independent summary/gate/reference audit')
