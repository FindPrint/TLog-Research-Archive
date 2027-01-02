"""Create additive candidate CI from the existing S125 verifier without changing existing jobs."""
import json,zipfile,hashlib,sys,os
from pathlib import Path
R=Path(__file__).resolve().parents[2]
OLD=R/'s126/root/publication/merged.zip'
MON=Path(os.environ.get('S127_CANDIDATE',str(R/'s127/E/public/TLog_V3_6_4_Universel_Candidate.py'))).resolve()
def main():
    output=Path(sys.argv[1]); report=Path(sys.argv[2]); output.mkdir(parents=True,exist_ok=True)
    checks=json.loads(report.read_text())
    h=hashlib.sha256(MON.read_bytes()).hexdigest()
    assert checks['distribution']=='3.6.4-candidate-s127-uncertainty-box' and checks['all_passed'] is True
    with zipfile.ZipFile(OLD) as z:
        prefix=z.namelist()[0]
        conf=json.loads(z.read(prefix+'reproduce/candidate_ci_s125.json'))
        old=conf.copy()
        actual={name:obj['result']['total'] for name,obj in checks['extensions'].items()}
        assert all(actual[n]==c for n,c in old['extensions'].items())
        assert set(actual)==set(old['extensions'])|{'S127_declared_uncertainty_boxes'}
        assert all(obj['all_passed'] and obj['result']['all_passed'] and obj['result']['passed']==obj['result']['total'] for obj in checks['extensions'].values())
        conf.update(distribution=checks['distribution'],extensions=actual,filename="TLog_V3_6_4_Universel_Candidate.py",sha256=h,size=MON.stat().st_size,release_tag='s127-joint-uncertainty-evidence')
        (output/'candidate_ci_s127.json').write_text(json.dumps(conf,indent=2,sort_keys=True)+'\n')
        v=z.read(prefix+'reproduce/verify_s125_candidate.py').decode().replace('S125','S127').replace('s125','s127')
        (output/'verify_s127_candidate.py').write_text(v)
        y=z.read(prefix+'.github/workflows/reproduce.yml').decode();b=y[y.index('  verify-s125-candidate:\n'):]
        assert b.count('\n  verify-')==0
        b=b.replace('S125','S127').replace('s125','s127').replace('class-combination multi-question MC contract','declared uncertainty box contract')
        (output/'reproduce.yml').write_text(y.rstrip()+'\n\n'+b)
        print(h, len(v), len(b), actual['S127_declared_uncertainty_boxes'])
if __name__=='__main__':main()
