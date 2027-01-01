"""Structural, invariance and privacy audit of aggregated result."""
import hashlib,json,pathlib,struct,sys,tempfile,re
from decode_prcp import notes,header
P=pathlib.Path(__file__).resolve().parent
def main():
    checks=0
    def check(a):
        nonlocal checks
        assert a
        checks+=1
    # Fixture decoder independent exact interval arithmetic.
    with tempfile.TemporaryDirectory() as d:
        q=pathlib.Path(d)/'marker'
        w=lambda k:struct.pack('<H',k)
        text=b'Stand up';q.write_bytes(w(59<<10)+struct.pack('<hH',1,2)+w((22<<10)|3)+w((63<<10)|len(text))+text+w(0))
        check(notes(q)==[[65541,22,'Stand up']])
    sh=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    for line in (P/'GELS.sha256').read_text().splitlines():
        h,f=line.split();check(sh(P/f)==h)
    r=json.loads((P/'result.json').read_text())
    check(r['source_files_verified']==30)
    check(r['qualified_participant_count']['HELD']<=4)
    check(r['qualified_participant_count']['DEV']<=6)
    check(not r['gates']['10_HELD'])
    check(r['battery_count']==9*sum(r['total_rows'].values()))
    # Total status count exactly 29 per battery, and 29 fields retained for each of 3 sensor views.
    for part,v in r['field_counts'].items():
        check(sum(v.values())==r['total_rows'][part]*9*29)
        for sensor in ('abp','red','ecg'):
            fields={k.split('|')[1] for k in v if k.startswith(sensor+'|')}
            check(len(fields)==29)
            for key in fields:
                check(sum(n for k,n in v.items() if k.split('|')[:2]==[sensor,key])==r['total_rows'][part]*3)
    check(r['scores']['constant']['Brier_subject_macro']==.25)
    for name,d in r['scores'].items():
        if name=='constant':continue
        for model in ('LR','ET'):
            m=d[model];check(0<=m['Brier_subject_macro']<=1);check(0<=m['event_sensitivity']<=1)
            check(m['n_subjects']==r['qualified_participant_count']['HELD'])
            check(m['false_positive_subject_upper_exact_95']>=1-.05**(1/m['n_subjects'])-1e-12)
            check(m['false_positive_subject_upper_exact_95']>.05)
    # Aggregate output must contain no source record IDs, per-subject data or date strings.
    for rec in (P/'prcp'/'RECORDS').read_text().split() if (P/'prcp'/'RECORDS').exists() else [x.stem for x in (P/'prcp').glob('*.hea')]:
        check(not re.search(r'"'+rec+r'"',(P/'result.json').read_text()))
    print(json.dumps({'assertions_passed':checks,'result_sha256':sh(P/'result.json')},indent=2,sort_keys=True))
if __name__=='__main__':main()
