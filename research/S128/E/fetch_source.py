"""Retrieve pinned author-distributed source; do not redistribute raw."""
import json,hashlib,urllib.request,argparse
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('data');a=p.parse_args()
d=Path(a.data);d.mkdir(parents=True,exist_ok=True)
s=json.loads(Path(__file__).with_name('source_metadata.json').read_text())
for f in s['files']:
 path=d/Path(f['path']).name
 if not path.exists():
  url='https://raw.githubusercontent.com/cbuelo/tvsews/'+s['commit']+'/'+f['path']
  path.write_bytes(urllib.request.urlopen(url,timeout=60).read())
 b=path.read_bytes()
 assert len(b)==f['size'] and hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==f['sha']
 print(path.name,len(b),hashlib.sha256(b).hexdigest(),flush=True)
