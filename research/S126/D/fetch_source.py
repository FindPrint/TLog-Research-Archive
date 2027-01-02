"""Fetch the public pinned annotation/header objects; no redistribution."""
import argparse,hashlib,json,urllib.request
from pathlib import Path
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('destination');o=p.parse_args()
    s=json.loads(Path(__file__).with_name('source_metadata.json').read_text());d=Path(o.destination);d.mkdir(parents=True,exist_ok=True)
    for x in s['files']:
        out=d/Path(x['path']).name
        if out.exists() and hashlib.sha256(out.read_bytes()).hexdigest()==x['sha256']:continue
        with urllib.request.urlopen(s['download_root']+x['path'],timeout=60) as f:b=f.read()
        if hashlib.sha256(b).hexdigest()!=x['sha256']:raise ValueError('source object mismatch')
        t=out.with_suffix('.tmp');t.write_bytes(b);t.replace(out)
    print('39 source annotation/header objects verified')
