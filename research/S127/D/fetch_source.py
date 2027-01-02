"""Download pinned public noncommercial research objects from the authors' repo."""
import argparse,hashlib,json,urllib.request
from pathlib import Path
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('data');a=p.parse_args();s=json.loads(Path(__file__).with_name('source_metadata.json').read_text());d=Path(a.data);d.mkdir(parents=True,exist_ok=True)
 for x in s['files']:
  out=d/Path(x['path']).name
  def valid(b):return len(b)==x['size'] and hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==x['sha']
  if out.exists() and valid(out.read_bytes()):continue
  url=f"https://raw.githubusercontent.com/ThomasMBury/deep-early-warnings-pnas/{s['commit']}/{x['path']}"
  with urllib.request.urlopen(url,timeout=90) as f:b=f.read()
  if not valid(b):raise ValueError('source object mismatch')
  t=out.with_suffix('.tmp');t.write_bytes(b);t.replace(out)
 print('3 original source data objects verified')
