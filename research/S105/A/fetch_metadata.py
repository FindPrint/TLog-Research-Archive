"""Fetch only public documentation and frozen metadata sample; never physiological signals."""
from pathlib import Path
import concurrent.futures as cf
import hashlib,re,subprocess
BASE='https://physionet.org/files/cves/1.0.0/'
META=Path(__file__).resolve().parent/'local_meta'
FILES=('RECORDS','day1-day2-protocol.docx','full-study-protocol.docx',
       'conversion/convert-final.ipynb','files-and-variables.xlsx')
def fetch(rel):
    out=META/Path(rel).name
    subprocess.run(['curl','--fail','--silent','--show-error','--location','--retry','1',
                    '--max-time','120',BASE+rel,'-o',str(out)],check=True)
def get_sample():
    rel=[p for p in (META/'RECORDS').read_text().splitlines()
         if re.fullmatch(r'data/head-up-tilt/s[0-9]+-head-up-tilt',p)]
    return rel, sorted(set(rel),key=lambda p:hashlib.sha256(('S105-A-R0:'+p).encode()).hexdigest())[:8]
if __name__=='__main__':
    META.mkdir(exist_ok=True)
    with cf.ThreadPoolExecutor(max_workers=2) as ex:
        list(ex.map(fetch,FILES))
    entries,sample=get_sample()
    with cf.ThreadPoolExecutor(max_workers=4) as ex:
        list(ex.map(fetch,[p+'.hea' for p in sample]))
    print('Metadata only: entries', len(entries),'distinct',len(set(entries)),
          'qualification sample',len(sample))
