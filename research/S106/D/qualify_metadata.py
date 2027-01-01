"""Aggregate only the gelled S106-D metadata qualification, no waveform reads."""
from pathlib import Path
from collections import Counter
import argparse,csv,hashlib,json,re,subprocess
from fetch_metadata import links,select,PREFIX
from decode_diabetes import parse_header,EXPECTED
HERE=Path(__file__).resolve().parent

def sha(data): return hashlib.sha256(data).hexdigest()

def qualify(dest):
    rows=list(csv.reader((dest/'GE-71_File_and_channels.csv').read_text(encoding='latin-1').splitlines()))
    # CSV row numbers below are verified in v1.0.0. Fail explicitly if document structure changes.
    r=lambda n:rows[n-1]
    pdf=subprocess.check_output(['pdftotext','-layout',str(dest/'GE-71_Protocol.pdf'),'-']).decode()
    pdf=' '.join(pdf.split())
    doclinks=sorted(set(x for x in links(dest/'listing_Data_Description_.html') if x.startswith('Data_Description/')))
    records=[x.strip() for x in (dest/'RECORDS').read_text().splitlines() if x.strip()]
    active=[x for x in records if x.startswith(PREFIX)]
    active_ids={Path(p).name[:5] for p in active}
    active_shape=all(re.fullmatch(r'S\d{4}DC(?:\.ch1-10)?',Path(p).name,re.I) for p in active)
    dpaths=[x for x in links(dest/'listing_sit.html') if x.startswith(PREFIX) and x.endswith('.hea')]
    selected=select(dest)
    accepted=[];refused=Counter();selected_hashes=[]
    for p in selected:
        f=dest/'samples'/Path(p).name; selected_hashes.append(sha(f.read_bytes()))
        try: rec=parse_header(f)
        except ValueError as exc: refused[str(exc)]+=1
        else: accepted.append(rec)
    # No patient-level values (length extrema, gains, names etc.) returned.
    def nwhen(predicate):return sum(predicate(rec) for rec in accepted)
    document={
        'PDF_all_analog_500_Hz':'All analog signals were acquired at 500 Hz' in pdf,
        'PDF_force_plate_standing_3min':'stood for 3 minutes with eyes open on the force plate' in pdf,
        'PDF_visit2_legs_elevated_sit_5min':'sitting for 5 minutes with legs elevated' in pdf,
        'table_active_15channels_1000_Hz':r(75)[6]=='15' and r(75)[7].strip()=='1000 Hz',
        'table_active_has_10channel_variant':'ch1-10' in r(93)[4] and r(93)[6]=='10',
        'table_marker_phase_words': [x.strip() for x in r(77)[9:] if x.strip()],
        'table_marker_phase_labels_numeric_mapping_present':any(re.search(r'\d+\s*[:=]',x) for x in r(77)[9:]),
        'table_marker_unit_or_calibration_present':any(x.strip() for x in r(77)[10:12]),
        'table_active_nominal_5min_standing_in_protocol_description': '5 min standing' in r(72)[3] or any('5 min standing' in x for x in r(72)),
        'table_active_3min_standing_in_marker_description':any('standing eyes open 3min' in x for x in r(77)),
        'table_force_plate_manufacturer_named':any('Kistler Force plate' in x for x in r(87)),
        'table_platform_labels':[r(n)[8].strip() for n in range(87,92)],
        'table_platform_units':[r(n)[10].strip() for n in range(87,92)],
        'table_platform_calibrations_nonempty':sum(bool(r(n)[11].strip()) for n in range(87,92)),
        'table_py_and_px_both_x_component':all('center of pressure x component' in r(n)[9] for n in (90,91)),
        'table_active_ABP_factor':r(79)[11].strip(),
        'table_active_ECG_unit_empty':not r(78)[10].strip(),
        'table_active_flow_rate_unit':r(84)[10].strip(),
        'marker_metadata_files':sum('Marker' in x for x in doclinks),
        'active_marker_metadata_files':sum('Marker' in x and 'sit' in x.lower() for x in doclinks),
        'tilt_only_marker_tables_listed':all('Head-up-tilt' in x for x in doclinks if 'Marker' in x),
    }
    assert document['PDF_all_analog_500_Hz'] and document['PDF_force_plate_standing_3min']
    assert document['table_active_15channels_1000_Hz'] and document['table_active_has_10channel_variant']
    assert document['table_platform_labels']==['fx','fy','fz','px','py']
    return {
        'campaign':'S106-D-R0',
        'source':'Cerebral Vasoregulation in Diabetes v1.0.0 DOI 10.13026/m40k-4758',
        'protocol_sha256':sha((HERE/'protocol.json').read_bytes()),
        'source_document_sha256':{name:sha((dest/name).read_bytes()) for name in ('RECORDS','GE-71_Protocol.pdf','GE-71_File_and_channels.csv')},
        'index':{'all_records':len(records),'all_unique_records':len(set(records)),'active_paths':len(active),'active_unique_paths':len(set(active)),'active_header_links':len(dpaths),'active_unique_header_links':len(set(dpaths)),'active_record_directory_agree':set(x+'.hea' for x in active)==set(dpaths),'unique_active_identifier_prefixes':len(active_ids),'active_identifier_pattern_expected':active_shape},
        'sample':{'selected_n':len(selected),'selected_paths_sha256':sha(('\n'.join(selected)+'\n').encode()),'header_aggregate_sha256':sha(('\n'.join(selected_hashes)+'\n').encode()),'accepted_headers':len(accepted),'refused_headers':dict(refused),'15channels_1000Hz_fmt16':nwhen(lambda rec: rec.fs==1000 and len(rec.signals)==15),'declared_duration_ge_16min':nwhen(lambda rec: rec.n/rec.fs>=960),'ecg_mV_abp_mmHg':nwhen(lambda rec: {s.name:s.unit for s in rec.signals}|{'ecg':'mV','abp':'mmHg'}=={s.name:s.unit for s in rec.signals}),'five_platform_mm':nwhen(lambda rec: all({s.name:s.unit for s in rec.signals}.get(x)=='mm' for x in ('fx','fy','fz','px','py'))),'flow_rate_NU_instead_of_table_ml_per_s':nwhen(lambda rec: any(s.name=='flow_rate' and s.unit=='NU' for s in rec.signals)),'radial_xm_per_s_typography_as_declared':nwhen(lambda rec: any(s.name=='Radi' and s.unit=='xm/s' for s in rec.signals))},
        'document_checks':document,
        'gates':{
            'independent_anchor':'CANDIDATE_PLATFORM_PRESENT_BUT_EVENT_TIMING_OR_CONTACT_RULE_NOT_QUALIFIED',
            'physical_calibration':'UNRESOLVED_HEADER_UNITS_NOT_TRACEABLE_PLATFORM_CALIBRATIONS_EMPTY',
            'time_support':'UNRESOLVED_500HZ_PROTOCOL_VS_1000HZ_EXPORT_NO_INDEPENDENT_CLOCK_MAP',
            'minimum_independence':'NOT_TESTED_AFTER_STOP_NO_QUALIFIED_SUBJECT_COUNT',
        },
        'status':'NOT_QUALIFIED_STOP_BEFORE_WAVEFORMS',
        'eligible_subject_count':'UNKNOWN_NOT_ZERO',
        'waveforms_downloaded':0,'models_fitted':0,'human_events_evaluated':0,'29_batteries':0,'individual_rows_exported':0
    }
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--dest',type=Path,default=HERE/'local_meta')
    print(json.dumps(qualify(p.parse_args().dest),sort_keys=True,indent=2))
