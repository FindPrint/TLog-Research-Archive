"""Independent tests of local-only CSV against synthetic WFDB fmt16 fixtures."""
from pathlib import Path
from tempfile import TemporaryDirectory
import csv,hashlib,json,subprocess,sys,struct,math
from decode_diabetes import parse_header,read,write_csv,EXPECTED
HERE=Path(__file__).parent.resolve()

def test():
    tests={}
    def check(name,condition):
        assert condition,name
        tests[name]=True
    def refuses(name,fn,reason):
        try:fn()
        except ValueError as exc:check(name,str(exc)==reason)
        else:raise AssertionError(name+' did not refuse')
    with TemporaryDirectory() as td:
        d=Path(td);hea=d/'synthetic.hea';dat=d/'synthetic.dat';out=d/'synthetic.csv'
        # Independent struct serialization, includes one missing marker and a missing ECG ADC.
        rows=[[0,100,-200,300,400,500,600,700,800,900,11,12,13,14,15],
              [-32768,-32768,1,2,3,4,5,6,7,8,-32768,0,100,1000,32767],
              [32767,-32767,200,-300,4,5,6,7,8,-9,-17,18,-19,20,-21]]
        names=list(EXPECTED)
        ga=[1.0,100.0,10.0,4.,2.,3.,20.,10.,10.,5.,11.,12.,13.,0.002,0.001]
        base=[0,-10,100,-3,5,10,-40,0,0,0,1000,-1000,0,10,-10]
        header=['synthetic 15 1000 3']
        for j,name in enumerate(names):
            s=sum(r[j] for r in rows)&65535
            header.append(f'synthetic.dat 16 {ga[j]}({base[j]})/{EXPECTED[name]} 16 0 {rows[0][j]} {s} 0 {name}')
        orig=('\n'.join(header)+'\n').encode()
        raw=struct.pack('<45h',*(v for r in rows for v in r))
        dat.write_bytes(raw);hea.write_bytes(orig)
        rec=parse_header(hea);check('header_parses',rec.n==3 and rec.fs==1000 and len(rec.signals)==15)
        a=read(rec);check('adc_parity',a.tolist()==rows)
        write_csv(hea,out)
        with out.open(newline='') as f: content=list(csv.DictReader(f))
        check('rows_retained',[int(r['sample_index']) for r in content]==[0,1,2])
        check('clock_exact',[r['declared_elapsed_seconds'] for r in content]==['0.000','0.001','0.002'])
        check('raw_marker_preserved',[r['marker_adc'] for r in content]==['0','-32768','32767'])
        check('marker_not_reinterpreted','marker_NU_UNINTERPRETED' in content[0] and 'event' not in content[0])
        check('missing_ADC_kept_blank',content[1]['marker_NU_UNINTERPRETED']=='' and content[1]['ecg_declared_mV']=='' and content[1]['fx_declared_mm']=='')
        for i,row in enumerate(rows):
            for j,name in enumerate(names):
                if row[j]==-32768: continue
                key='marker_NU_UNINTERPRETED' if j==0 else name+'_declared_'+EXPECTED[name].replace('/','_per_')
                check(f'decoded_{i}_{j}',math.isclose(float(content[i][key]),(row[j]-base[j])/ga[j],rel_tol=1e-15,abs_tol=0.))
        check('unit_typography_not_repaired','Radi_declared_xm_per_s' in content[0] and 'fx_declared_mm' in content[0] and 'flow_rate_declared_NU' in content[0])
        check('data_sources_intact',dat.read_bytes()==raw and hea.read_bytes()==orig)
        refuses('output_existing_refusal',lambda:write_csv(hea,out),'OUTPUT_MUST_BE_NEW')
        refuses('same_header_refusal',lambda:write_csv(hea,hea),'OUTPUT_MUST_BE_NEW')
        refuses('same_data_refusal',lambda:write_csv(hea,dat),'OUTPUT_MUST_BE_NEW')
        symlink=d/'alias.csv';symlink.symlink_to(dat)
        refuses('symlink_refusal',lambda:write_csv(hea,symlink),'OUTPUT_MUST_BE_NEW')
        out2=d/'cli.csv'
        subprocess.run([sys.executable,str(HERE/'convert_local_csv.py'),'--header',str(hea),'--output',str(out2)],check=True)
        check('cli_replay_exact',out.read_bytes()==out2.read_bytes())
        for title,raw2,reason in [
            ('length',raw[:-2],'DATA_LENGTH_INCONSISTENT'),
            ('corrupt_checksum',raw[:-2]+struct.pack('<h',123),'CHECKSUM_INCONSISTENT'),
        ]:
            dat.write_bytes(raw2);refuses(title,lambda:read(rec),reason)
        dat.write_bytes(raw)
        for name,bad,reason in [
            ('wrong_gain',orig.replace(b'100.0(-10)/mV',b'0(-10)/mV'),'GAIN_NONFINITE_OR_NONPOSITIVE'),
            ('wrong_unit',orig.replace(b'/mV ',b'/V '),'UNIT_OR_CALIBRATION_DECLARATION_UNSUPPORTED'),
            ('unapproved_unit_repair',orig.replace(b'/xm/s ',b'/cm/s '),'UNIT_OR_CALIBRATION_DECLARATION_UNSUPPORTED'),
            ('wrong_clock',orig.replace(b'15 1000 3',b'15 500 3'),'CLOCK_OR_HEADER_LAYOUT_UNSUPPORTED'),
            ('format_offset',orig.replace(b'.dat 16 ',b'.dat 16+2 '),'SIGNAL_LAYOUT_UNSUPPORTED'),
            ('wrong_init',orig.replace(b'16 0 100 ',b'16 0 101 '),'INITIAL_ADC_INCONSISTENT'),
        ]:
            hea.write_bytes(bad)
            if name=='wrong_init':refuses(name,lambda:read(parse_header(hea)),reason)
            else:refuses(name,lambda:parse_header(hea),reason)
        hea.write_bytes(orig)
        # Preserve synthetic-only example (no actual subject data).
        synthetic_bytes=out.read_bytes()
        return {'tests':tests,'passed':len(tests),'fixture_csv_sha256':hashlib.sha256(synthetic_bytes).hexdigest()},synthetic_bytes
if __name__=='__main__':
    result,example=test()
    (HERE/'SYNTHETIC_example.csv').write_bytes(example)
    print(json.dumps(result,sort_keys=True,indent=2))
