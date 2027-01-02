import argparse,json,hashlib,urllib.request,concurrent.futures
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('dest');p.add_argument('--only',type=int,nargs='*');a=p.parse_args();D=Path(a.dest);D.mkdir(parents=True,exist_ok=True)
S=json.loads(Path(__file__).with_name('selection.json').read_text())
def read(x):
 i=x['index'];path=D/f'{i:02}.nwb'
 if not path.exists():
  u='https://api.dandiarchive.org/api/assets/'+x['asset_id']+'/download/'
  temp=path.with_suffix('.part')
  with urllib.request.urlopen(u,timeout=90) as r,temp.open('wb') as f:
   while z:=r.read(2**20):f.write(z)
  assert temp.stat().st_size==x['size'];temp.rename(path)
 assert path.stat().st_size==x['size']
 print(i,path.stat().st_size,hashlib.sha256(path.read_bytes()).hexdigest(),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
 list(ex.map(read,[x for x in S['files'] if a.only is None or x['index'] in a.only]))
