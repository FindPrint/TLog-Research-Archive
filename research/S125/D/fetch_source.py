"""Fetch the authors' unmodified public dataset, verify their MD5; no redistribution."""
import argparse,hashlib,json,urllib.request
from pathlib import Path
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('destination');a=p.parse_args()
    m=json.loads(Path(__file__).with_name('source_metadata.json').read_text());out=Path(a.destination)
    def valid(x):return hashlib.md5(x).hexdigest()==m['md5']
    if out.exists() and valid(out.read_bytes()):print('Original source checksum passed')
    else:
        with urllib.request.urlopen(m['url'],timeout=90) as f:b=f.read()
        if not valid(b):raise ValueError('source MD5 mismatch')
        out.parent.mkdir(parents=True,exist_ok=True);tmp=out.with_suffix('.tmp');tmp.write_bytes(b);tmp.replace(out);print('Original source checksum passed')
