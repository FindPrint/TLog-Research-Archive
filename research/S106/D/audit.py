"""Independent aggregate audit: source hash, record enumeration, header arithmetic, replay.
No measurements read. Does not automatically prove absence of documentation elsewhere.
"""
from pathlib import Path
import argparse,csv,hashlib,json,math,re,subprocess
HERE=Path(__file__).resolve().parent
def audit(dest):
    q=json.loads((HERE/'qualification.json').read_text());checks={}
    def ck(name,ok):assert ok,name;checks[name]=True
    h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    ck('protocol_gel', h(HERE/'protocol.json')==(HERE/'GEL.sha256').read_text().split()[0]==q['protocol_sha256'])
    for name,digest in q['source_document_sha256'].items():ck('source_'+name,h(dest/name)==digest)
    r=(dest/'RECORDS').read_text().strip().splitlines()
    ck('index_all_unique',len(r)==len(set(r))==171)
    rr=[p.strip()+'.hea' for p in r if '/Sit-to-stand/' in p]
    ck('active_count',len(rr)==len(set(rr))==31)
    prefix=[p.split('/')[-1][:5] for p in rr];ck('distinct_path_prefixes',len(set(prefix))==31)
    # Independent regex enumeration, not the HTML parser of the primary script.
    html=(dest/'listing_sit.html').read_text()
    paths=re.findall(r'/files/cerebral-vasoreg-diabetes/1\.0\.0/(Data/Labview/Converted/Sit-to-stand/[A-Za-z0-9_.-]+\.hea)\?download',html)
    ck('directory_index_agreement',set(paths)==set(rr) and len(paths)==31)
    selected=sorted(rr,key=lambda p:hashlib.sha256(b'S106-D-R0:'+p.encode()).hexdigest())[:8]
    ck('sample_path_hash',hashlib.sha256(('\n'.join(selected)+'\n').encode()).hexdigest()==q['sample']['selected_paths_sha256'])
    pp=[dest/'samples'/p.split('/')[-1] for p in selected]
    ck('sample_header_hash',hashlib.sha256(('\n'.join(h(p) for p in pp)+'\n').encode()).hexdigest()==q['sample']['header_aggregate_sha256'])
    for i,p in enumerate(pp):
        header=p.read_text().splitlines()
        f=header[0].split();ck(f'header_{i}_layout',f[0]==p.stem and f[1:3]==['15','1000'] and int(f[3])>=960000 and len(header)==16)
        channels={}
        for row in header[1:]:
            fields=row.split();gain,unit=fields[2].split('/',1);g,base=gain[:-1].split('(')
            assert len(fields)==9 and fields[0]==p.stem+'.dat' and fields[1]=='16' and fields[3]=='16' and float(g)>0 and math.isfinite(float(g))
            channels[fields[-1]]=unit
        ck(f'header_{i}_platform_units', all(channels[x]=='mm' for x in ['fx','fy','fz','px','py']))
        ck(f'header_{i}_declared_units',channels['marker']=='NU' and channels['ecg']=='mV' and channels['abp']=='mmHg' and channels['Radi']=='xm/s' and channels['flow_rate']=='NU')
    c=list(csv.reader((dest/'GE-71_File_and_channels.csv').read_text(encoding='latin-1').splitlines()))
    ck('clock_documented_1000Hz','1000 Hz' in c[74])
    txt=subprocess.check_output(['pdftotext','-layout',str(dest/'GE-71_Protocol.pdf'),'-']).decode()
    ck('protocol_500Hz','All analog signals were acquired at 500 Hz' in txt)
    ck('platform_doc_identifies_kistler', any('Kistler Force plate' in v for v in c[86]))
    ck('platform_calibrations_absent',all(c[n][11]=='' for n in range(86,91)))
    ck('platform_xy_description_ambiguity', c[89][9]==c[90][9])
    ck('marker_mapping_not_declared_in_active_row',not any(re.search(r'\d+\s*[:=]',x) for x in c[76][9:]))
    d=(dest/'listing_Data_Description_.html').read_text()
    marker_tables=set(re.findall(r'(GE-71_[^"<>/]+Markers_per_subject\.csv)\?download',d))
    ck('only_tilt_marker_tables',len(marker_tables)==2 and all('Head-up-tilt' in x for x in marker_tables))
    ck('duration_nominals_conflict',any('5 min standing' in x for x in c[71]) and any('standing eyes open 3min' in x for x in c[76]))
    ck('no_waveform_locally',not any(dest.rglob('*.dat')))
    ck('stop_no_results',q['status']=='NOT_QUALIFIED_STOP_BEFORE_WAVEFORMS' and not any(q[k] for k in ('waveforms_downloaded','models_fitted','human_events_evaluated','29_batteries','individual_rows_exported')))
    ck('eligible_unknown_not_zero',q['eligible_subject_count']=='UNKNOWN_NOT_ZERO')
    ck('qualification_replay_exact',(HERE/'qualification.json').read_bytes()==(HERE/'qualification_replay.json').read_bytes())
    ck('csv_replay_exact',(HERE/'csv_test.json').read_bytes()==(HERE/'csv_test_replay.json').read_bytes())
    t=json.loads((HERE/'csv_test.json').read_text())
    ck('synthetic_fixture_tests',t['passed']==len(t['tests'])==64 and all(t['tests'].values()))
    ck('synthetic_fixture_hash',h(HERE/'SYNTHETIC_example.csv')==t['fixture_csv_sha256'])
    return {'assertions':len(checks),'checks':checks,'scope':'aggregate metadata and synthetic converter only'}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--dest',type=Path,default=HERE/'local_meta')
    print(json.dumps(audit(p.parse_args().dest),sort_keys=True,indent=2))
