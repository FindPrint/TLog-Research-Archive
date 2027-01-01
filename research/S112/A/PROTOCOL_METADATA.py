"""S112-A: pre-acquisition design; no sensor observations or predictions."""
from hashlib import sha256
import json
from pathlib import Path
import sys

SEED = 'TLog-S112-A-meta-v1-2027-01-01'
HEALTHY = ["K001","K002","K003","K004","K005","K006"]
ARTIFICIAL_OR = ["KA01","KA03","KA05","KA06","KA07","KA08","KA09"]
ARTIFICIAL_IR = ["KI01","KI03","KI05","KI07","KI08"]
LIFETIME_OR = ["KA04","KA15","KA16","KA22","KA30"]
LIFETIME_IR = ["KI04","KI14","KI16","KI17","KI18","KI21"]
LIFETIME_MIXED = ["KB23","KB24","KB27"]
STRATA = dict(healthy=HEALTHY, artificial_or=ARTIFICIAL_OR,
              artificial_ir=ARTIFICIAL_IR,lifetime_or=LIFETIME_OR,
              lifetime_ir=LIFETIME_IR,lifetime_mixed=LIFETIME_MIXED)
# Metadata-only, stratified split: allocate 1/3 each per stratum, with
# remainder alternated prospectively to avoid an undersized reserve.
ALLOC = dict(healthy=[2,2,2], artificial_or=[3,2,2], artificial_ir=[1,2,2],
             lifetime_or=[2,1,2], lifetime_ir=[2,2,2], lifetime_mixed=[1,1,1])
SETTINGS = dict(N15_M07_F10=[1500,0.7,1000],
                N09_M07_F10=[900,0.7,1000],
                N15_M01_F10=[1500,0.1,1000],
                N15_M07_F04=[1500,0.7,400])
def make_plan():
    groups={k:[] for k in ('DEV','CAL','HELD')}
    for stratum, ids in STRATA.items():
        ids=sorted(ids,key=lambda x:sha256((SEED+'|'+x).encode()).hexdigest())
        a,b,c=ALLOC[stratum]
        assert a+b+c==len(ids)
        for key, sel in zip(groups,(ids[:a], ids[a:a+b], ids[a+b:])):
            groups[key].extend(dict(bearing=i, stratum=stratum) for i in sel)
    counts={part:dict(total=len(rows),healthy=sum(r['stratum']=='healthy' for r in rows),
                       damaged=sum(r['stratum']!='healthy' for r in rows))
            for part,rows in groups.items()}
    return dict(schema='s112-a-metadata-plan-v1',mode='DESCRIPTIVE_IF_ACCESS_RESTORED',
                seed=SEED,groups=groups,group_counts=counts,
                context_settings_rpm_Nm_N=SETTINGS,fit_settings=list(SETTINGS)[:3],
                held_shift_setting=list(SETTINGS)[3], nominal_repeats_per_setting=20,
                nominal_duration_s=4, nominal_total_records=32*4*20,
                nominal_current_and_vibration_rate_hz=64000,
                acquired_record_count=0, actual_qualified_groups=0, actual_held_groups=0,
                qualified_measurements=0, scored_groups=0,
                ci95_upper_fpr_zero_events_held_healthy=1-0.05**(1/counts['HELD']['healthy']),
                ci95_upper_fpr_zero_events_all_healthy=1-0.05**(1/len(HEALTHY)),
                source_status='BLOCKED_OFFICIAL_DOWNLOAD_503',
                target='healthy_vs_damage_already_present; not incident/event onset',
                context='measured rpm, torque, radial load only as shared context slot; metadata setting separately declared',
                reporting='class-balanced Brier grouped by bearing; no pooled frame inference; actual channels and units to be qualified before any score')
def test(plan):
    groups=plan['groups']
    ids=[[r['bearing'] for r in rows] for rows in groups.values()]
    assert len(set(sum(ids,[])))==32
    assert all(not set(ids[i]).intersection(ids[j]) for i in range(3) for j in range(i))
    assert all(plan['group_counts'][key]['healthy']==2 for key in groups)
    assert plan['nominal_total_records']==2560
    assert plan['actual_qualified_groups']==plan['actual_held_groups']==0
    assert set(plan['fit_settings']).isdisjoint([plan['held_shift_setting']])
    assert 0.77<plan['ci95_upper_fpr_zero_events_held_healthy']<0.78
    assert 0.39<plan['ci95_upper_fpr_zero_events_all_healthy']<0.40
if __name__=='__main__':
    p=make_plan(); test(p)
    output=json.dumps(p,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n'
    if len(sys.argv)!=2: raise SystemExit('usage: PROTOCOL_METADATA.py output.json')
    Path(sys.argv[1]).write_text(output,encoding='utf-8')
