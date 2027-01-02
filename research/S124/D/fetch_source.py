"""Fetch only original CC BY BROAD MAT files pinned by source_metadata.json."""
import argparse,hashlib,json,urllib.request
from pathlib import Path
def valid(b,x):
    return len(b)==x['size'] and hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==x['sha']
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('destination');a=p.parse_args()
    m=json.loads(Path(__file__).with_name('source_metadata.json').read_text())
    dest=Path(a.destination);dest.mkdir(parents=True,exist_ok=True)
    for x in m['files']:
        out=dest/Path(x['path']).name
        if out.exists() and valid(out.read_bytes(),x): continue
        url=f"https://raw.githubusercontent.com/dlaidig/broad/{m['commit']}/{x['path']}"
        with urllib.request.urlopen(url,timeout=90) as f: b=f.read()
        if not valid(b,x): raise ValueError('source size/hash mismatch: '+x['path'])
        tmp=out.with_suffix('.tmp');tmp.write_bytes(b);tmp.replace(out)
    print('39 original source objects verified')
