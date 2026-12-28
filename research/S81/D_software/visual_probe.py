"""Existing opt-in HTML route: escaped text only, no plotting or new detector."""
import json,os,subprocess,sys,tempfile
from pathlib import Path
import numpy as np

def run(engine):
  with tempfile.TemporaryDirectory() as td:
    d=Path(td); p=d/engine.name; p.write_bytes(engine.read_bytes())
    key='<script>alert(1)</script>'
    values=np.random.default_rng(81103).normal(size=96)
    csv=d/'data.csv';csv.write_text(key+'\n'+'\n'.join(map(str,values))+'\n'); prev=csv.read_bytes()
    args=['--f3','data.csv','--targets',key,'--n-null','3','--fast','--json']
    def call(extra):return subprocess.run([sys.executable,str(p),*args,*extra],cwd=d,capture_output=True,text=True,env={**os.environ,'OPENBLAS_NUM_THREADS':'1'},timeout=90)
    a=call([]); no_files=not (d/'report.html').exists()
    b=call(['--report','report.html']); report=(d/'report.html').read_text() if (d/'report.html').exists() else ''
    c=call(['--report','data.csv'])
    ajson=json.loads(a.stdout);bjson=json.loads(b.stdout)
    return {'no_opt_in_file':no_files,'json_unchanged':a.returncode==b.returncode==0 and ajson==bjson,'escaped_user_text':'&lt;script&gt;' in report and '<script>' not in report,'alias_refused':c.returncode==2 and csv.read_bytes()==prev,'html_bytes':len(report.encode()),'title':report.split('<title>')[1].split('</title>')[0] if '<title>' in report else None,'status':ajson.get('status'),'limitation':'Static escaped JSON, no interactive figure; not image-based prediction.'}
if __name__=='__main__':print(json.dumps(run(Path(sys.argv[1]).resolve()),indent=2))
