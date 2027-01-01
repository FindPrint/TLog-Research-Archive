"""Produce aggregate, reproducible metadata qualification. No physiological data read."""
import collections,hashlib,json,math
from pathlib import Path
from xml.etree import ElementTree as E
from zipfile import ZipFile
from openpyxl import load_workbook
from decode_cves import parse_header
from fetch_metadata import META,FILES,get_sample

def hashfile(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def paragraphs(p):
    ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    with ZipFile(p) as z:
        root=E.fromstring(z.read('word/document.xml'))
    out=[]
    for p in root.findall('.//w:p',ns):
        runs=[]
        for run in p.findall('.//w:r',ns):
            t=''.join(x.text or '' for x in run.findall('.//w:t',ns))
            align=run.find('./w:rPr/w:vertAlign',ns)
            if align is not None and align.attrib.get('{'+ns['w']+'}val')=='superscript' and t=='0':
                t='°'
            runs.append(t)
        out.append(''.join(runs))
    return out

def run():
    entries,sample=get_sample()
    records=[];refuse=collections.Counter()
    for p in sample:
        f=META/(Path(p).name+'.hea')
        if not f.exists():
            refuse['NOT_AVAILABLE']+=1
        else:
            try: records.append(parse_header(f))
            except (ValueError,OverflowError) as exc: refuse[str(exc)]+=1
    full=paragraphs(META/'full-study-protocol.docx')
    daily=paragraphs(META/'day1-day2-protocol.docx')
    nb=json.loads((META/'convert-final.ipynb').read_text())
    cells=[''.join(c['source']) for c in nb['cells']]
    st=next(i for i,c in enumerate(cells) if c.startswith('# Dataset 6 - Head up tilt'))
    en=next(i for i,c in enumerate(cells) if c.startswith('# Dataset 7 -'))
    code='\n'.join(cells[st:en])
    wb=load_workbook(META/'files-and-variables.xlsx',read_only=True,data_only=True)
    sheet=wb['Files and channels']
    val=lambda cell:sheet[cell].value
    phase=[val(f'{c}95') for c in 'NOPQRS']
    conv=wb['Data Conversion']['A12'].value
    findings={
        'marker_channel_named_in_spreadsheet':val('H95')=='marker',
        'marker_phase_labels':phase,
        'marker_phase_numeric_codes_present_in_label_cells':any(isinstance(x,(int,float)) for x in phase),
        'notebook_preserves_marker_as_uninterpreted_signal':"sig_name=['marker', 'ecg', 'abp', 'mcar', 'mcal'" in code and "units=['NU','mV', 'mmHg','cm/s', 'cm/s'" in code,
        'notebook_exports_500_Hz':'fs=500' in code,
        'notebook_applies_BP100_O2_9_09_CO2_7_74':all(x in code for x in ('sig[:, 2] = sig[:, 2] * 100','sig[:, 8] = sig[:, 8] * 9.09','sig[:, 9] = sig[:, 9] * 7.74')),
        'spreadsheet_prescribes_BFV_times_41':'41 for all BFV' in conv,
        'notebook_has_no_BFV_times_41_in_head_up_tilt_section':'* 41' not in code,
        'spreadsheet_ABP_instrument_rate':val('M97'),
        'spreadsheet_TCD_instrument_rate':val('M99'),
        'spreadsheet_nominal_supine_rest_before_tilt':val('B96'),
        'full_protocol_10min_rest_and_tilt80':any('Head-up tilt:' in p and 'supine for 10 minutes' in p and '80°' in p for p in full),
        'daily_protocol_tilt80':any('Head-up tilt:' in p and '80°' in p for p in daily),
        'full_protocol_active_stand_feet_onset':any('moment when both feet touch the ground' in p for p in full),
        'spreadsheet_Windaq_manual_annotation_described':all(w in str(wb['Data Conversion']['A17'].value).lower() for w in ('markers','visualization')),
        'spreadsheet_stable_segment_manual_timing_described':'start time' in str(wb['Data Conversion']['A43'].value)
    }
    wb.close()
    # Model-gating findings are conservative conclusions from document inspection, not keyword-only proofs.
    return {
        'campaign':'S105-A-R0','status':'NOT_QUALIFIED_STOP_BEFORE_WAVEFORMS',
        'source':'CVES 1.0.0 DOI 10.13026/C2DW96',
        'protocol_sha256':hashfile(Path(__file__).parent/'protocol.json'),
        'source_document_sha256':{rel:hashfile(META/Path(rel).name) for rel in FILES},
        'head_up_tilt_index_entries':len(entries),
        'head_up_tilt_distinct_records':len(set(entries)),
        'head_up_tilt_duplicate_entry_excess':len(entries)-len(set(entries)),
        'multiplicity_histogram':dict(collections.Counter(collections.Counter(entries).values())),
        'metadata_sample_n':len(sample),
        'header_parse_accepted':len(records),
        'header_parse_refused':dict(refuse),
        'header_aggregate_sample_sha256':hashlib.sha256(b''.join((META/(Path(p).name+'.hea')).read_bytes() for p in sample if (META/(Path(p).name+'.hea')).exists())).hexdigest(),
        'headers_500hz_10channels':sum(r.fs==500 and len(r.signals)==10 for r in records),
        'headers_declared_angle_channel':sum(any('angle' in s.name.lower() for s in r.signals) for r in records),
        'headers_marker_NU':sum(any(s.name=='marker' and s.unit=='NU' for s in r.signals) for r in records),
        'headers_ECG_mV_ABP_mmHg_bilateral_Doppler_cm_per_s':sum({('ecg','mV'),('abp','mmHg'),('mcar','cm/s'),('mcal','cm/s')} <= {(s.name,s.unit) for s in r.signals} for r in records),
        'headers_nominal_duration_at_least_1200_seconds':sum(r.n>=1200*r.fs for r in records),
        'header_format16_and_gain_contract':'PASS' if len(records)==len(sample) else 'PARTIAL',
        'document_checks':findings,
        'gates':{
            '1_independent_event_mapping':'FAIL_NO_DOCUMENTED_NUMERIC_POLARITY_OR_ORIGIN',
            '2_task_and_calibration_comparability':'UNRESOLVED_SEPARATE_STUDY_BUT_PROTOCOL_INCONSISTENCY_AND_EXPORT_OVERLAP_CAUTION',
            '3_declared_header_signal_layout':'PASS_METADATA_ONLY' if len(records)==len(sample) else 'PARTIAL',
            '4_at_least_10_qualifying_subjects_with_anchored_events':'NOT_TESTED_STOP_GATE_1'
        },
        'eligible_n':'UNKNOWN_NOT_ZERO',
        'waveforms_downloaded':0,'human_event_labels_evaluated':0,
        'target_outcomes_consumed':0,'external_model_fits':0,'external_29_batteries':0,
        'private_or_public_individual_rows_exported':0,
        'reason':'Event marker value/origin/timing and physical support not independently demonstrated; metadata reveals further ambiguity, not physiological model failure.'
    }
if __name__=='__main__':
    print(json.dumps(run(),ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False))
