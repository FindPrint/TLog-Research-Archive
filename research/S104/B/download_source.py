"""Download official public PRCP sources; no redistribution. Explicit local destination."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib,urllib.request,argparse
BASE='https://physionet-open.s3.amazonaws.com/prcp/1.0.0/'
def get(path,name):
    dst=path/name
    if not dst.exists():
        with urllib.request.urlopen(BASE+name,timeout=60) as r: data=r.read()
        with dst.open('xb') as f:f.write(data)
    return dst
def main():
    p=argparse.ArgumentParser();p.add_argument('--directory',default='prcp');args=p.parse_args(); path=Path(args.directory);path.mkdir(parents=True,exist_ok=True)
    index=get(path,'SHA256SUMS.txt')
    index_hash=hashlib.sha256(index.read_bytes()).hexdigest()
    records=get(path,'RECORDS').read_text().split()
    assert len(records)==10
    expected={name:sha for sha,name in [x.split() for x in index.read_text().splitlines()]}
    selected=[rec+'.'+s for rec in records for s in ('dat','hea','anI')]
    def worker(name):
        f=get(path,name);assert hashlib.sha256(f.read_bytes()).hexdigest()==expected[name],name
    with ThreadPoolExecutor(max_workers=8) as pool:list(pool.map(worker,selected))
    print('Verified official source files:',len(selected),'index SHA256:',index_hash)
if __name__=='__main__':main()
