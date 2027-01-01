"""Audit aggregate qualification and synthetic converter without re-fetching documents."""
import hashlib,json,subprocess,sys,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    q=json.loads((HERE/'qualification.json').read_text());checks={}
    def check(name,cond):
        assert cond,name;checks[name]=True
    check('frozen_protocol_sha',q['protocol_sha256']==digest(HERE/'protocol.json'))
    check('index_deduplication',q['head_up_tilt_index_entries']==136 and q['head_up_tilt_distinct_records']==68 and q['multiplicity_histogram']=={'2':68})
    check('metadata_sample_contract',q['metadata_sample_n']==8 and q['header_parse_accepted']==8 and q['header_parse_refused']=={})
    check('declared_layout',q['headers_500hz_10channels']==8 and q['headers_marker_NU']==8 and q['headers_ECG_mV_ABP_mmHg_bilateral_Doppler_cm_per_s']==8)
    check('no_angle_in_sample',q['headers_declared_angle_channel']==0)
    c=q['document_checks']
    check('no_numeric_marker_mapping_in_label_cells',not c['marker_phase_numeric_codes_present_in_label_cells'] and c['notebook_preserves_marker_as_uninterpreted_signal'])
    check('calibration_conflict_witness',c['spreadsheet_prescribes_BFV_times_41'] and c['notebook_has_no_BFV_times_41_in_head_up_tilt_section'])
    check('protocol_discrepancies_witness',c['full_protocol_10min_rest_and_tilt80'] and c['daily_protocol_tilt80'] and c['spreadsheet_nominal_supine_rest_before_tilt']=='5 min supine rest')
    check('refusal_before_waveforms',q['status']=='NOT_QUALIFIED_STOP_BEFORE_WAVEFORMS' and q['eligible_n']=='UNKNOWN_NOT_ZERO')
    for key in ('waveforms_downloaded','human_event_labels_evaluated','target_outcomes_consumed','external_model_fits','external_29_batteries','private_or_public_individual_rows_exported'):
        check('zero_'+key,q[key]==0)
    check('qualification_same_bytes',digest(HERE/'qualification.json')==digest(HERE/'qualification_replay.json'))
    csv=json.loads((HERE/'csv_test.json').read_text())
    check('csv_all_48',csv['passed']==48 and len(csv['tests'])==48 and all(csv['tests'].values()))
    check('synthetic_csv_exact',digest(HERE/'SYNTHETIC_example.csv')==csv['fixture_csv_sha256'])
    if (HERE/'local_meta').exists():
        check('metadata_download_no_data_files',not any(p.suffix=='.dat' for p in (HERE/'local_meta').rglob('*')))
        for key,h in q['source_document_sha256'].items():
            check('document_integrity_'+Path(key).name,digest(HERE/'local_meta'/Path(key).name)==h)
        result=subprocess.check_output([sys.executable,str(HERE/'qualify_metadata.py')])
        check('metadata_live_replay_exact',result==(HERE/'qualification.json').read_bytes())
    print(json.dumps({'total':len(checks),'checks':checks},sort_keys=True,indent=2))
if __name__=='__main__':main()
