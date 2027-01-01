"""Download official UCI archive into an explicit local path, optionally verify frozen hash."""
import argparse,hashlib,urllib.request
from pathlib import Path
URL='https://archive.ics.uci.edu/static/public/447/condition%2Bmonitoring%2Bof%2Bhydraulic%2Bsystems.zip'
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output');p.add_argument('--sha256');a=p.parse_args();target=Path(a.output)
    if target.exists():raise FileExistsError(target)
    with urllib.request.urlopen(URL,timeout=150) as r,target.open('xb') as f:
        while b:=r.read(1024**2):f.write(b)
    with target.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
    print(h)
    if a.sha256 is not None and h!=a.sha256:raise RuntimeError('source hash mismatch; do not use')
