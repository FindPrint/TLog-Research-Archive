#!/usr/bin/env python3
"""Offline deterministic metadata audit; no experimental input is synthesized."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent

def audit(root=ROOT):
    m=json.loads((root/'source_metadata.json').read_text())
    d=m['dryad']
    files=m['files']
    assert d['identifier']=='doi:10.5061/dryad.p2481134'
    assert d['visibility']=='public'
    assert d['license'].endswith('CC0-1.0.html')
    assert d['versionNumber']==1
    assert len(files)==7
    assert sum(x['size'] for x in files)==d['storageSize']==484538
    assert all(x['digestType']=='md5' and len(x['digest'])==32 for x in files)
    assert len({x['path'] for x in files})==len(files)
    assert m['retrieval']['dryad_readme_http']==401
    assert m['retrieval']['raw_file_count_verified']==0
    # Source paper Fig.3 caption: ≥46 replicate populations and five days.
    # Four intra-culture adjacent transitions, not 230 consecutive days.
    replication={'cultures_per_condition_min_reported':46,'days_per_culture_reported':5,
                 'adjacent_pairs_per_culture':4,'minimum_population_day_measurements_if_complete':46*5,
                 'minimum_within_population_pairs_if_complete':46*4,
                 'f3_min_points_per_temporal_trace_protocol':40,
                 'qualified_29_estimator_temporal_traces_on_reported_fluctuation_support':0,
                 'independent_groups_verified_from_raw':None}
    assert replication['days_per_culture_reported']<replication['f3_min_points_per_temporal_trace_protocol']
    return {
        'status':'BLOCKED_AUTHENTICATED_RAW_DATA_AND_SHORT_REPORTED_TEMPORAL_SUPPORT',
        'metadata_file_count':len(files),
        'metadata_reported_bytes':sum(x['size'] for x in files),
        'raw_file_count_verified':m['retrieval']['raw_file_count_verified'],
        'protocol_sha256':hashlib.sha256((root/'PROTOCOL_S115_A.md').read_bytes()).hexdigest(),
        'paper_reported_support_and_arithmetic_only':replication,
        'source_reported_not_recomputed':{
            'salt_shock_NaCl_g_L':30,'shock_day':5,'shock_duration_days':1,
            'conditions_dilution_factors_saltshock':[250,500,750,825],
            'population_fluctuations_cv_increase':'more than fourfold',
            'population_fluctuations_sd_increase':'more than twofold',
            'autocorrelation_time_change_days':'less than 2 to more than 7',
            'skewness_systematic_change':'not reported',
            'bistability_dilution_factors_reported':[500,1600],
            'bifurcation_dilution_factor_count_reported':8,
            'direct_relaxation':'authors report increasing fitted exponential return time (Supplementary Fig S5)'
        },
        'primary_independent_numeric_validation':None,
        'temporal_battery_29_executed':False,
        'cross_sectional_battery_executed':False,
        'C1':['paper-reported return/extinction responses; individual endpoints not verified'],
        'C2':'REFUSE_29_TEMPORAL_SUPPORT',
        'C3':'REFUSE_29_TEMPORAL_SUPPORT',
        'C4':['paper-reported variance, CV, correlation time and independently described salt shock; no new estimate'],
        'C5':'REFUSE_29_TEMPORAL_SUPPORT',
        'C6':'REFUSE_29_TEMPORAL_SUPPORT',
        'C7':'NOT_QUALIFIED_NO_RAW_SIGNALS',
        'C8':'NOT_QUALIFIED_RAW_SUPPORT_AUTH_AND_IDENTIFICATION',
        'reference4':'NOT_TESTABLE',
        'scope':'source qualification and source-reported aggregates only; no new biological statistical test'
    }

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    result=json.dumps(audit(),sort_keys=True,indent=2,ensure_ascii=False)+'\n'
    if args.output: args.output.write_text(result,encoding='utf-8')
    else: print(result,end='')
