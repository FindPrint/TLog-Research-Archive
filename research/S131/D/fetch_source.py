import argparse,hashlib,json,urllib.request,concurrent.futures
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--dest',required=True);p.add_argument('--digests',required=True);p.add_argument('--workers',type=int,default=4);a=p.parse_args()
D=Path(a.dest);D.mkdir(parents=True,exist_ok=True);S=json.loads(Path(__file__).with_name('selection.json').read_text())
def fetch(x):
 i=x['index'];u='https://api.dandiarchive.org/api/assets/'+x['asset_id']+'/'
 try:
  with urllib.request.urlopen(u,timeout=60) as r:q=json.load(r)
  assert q['path']==x['path'] and q['contentSize']==x['size'];h=q['digest']['dandi:sha2-256']
  file=D/f'{i:02}.nwb'
  if not file.exists():
   urls=[u for u in q.get('contentUrl',[]) if u.startswith('https://dandiarchive.s3.amazonaws.com/')]
   url=urls[0] if urls else u+'download/'
   # contentUrl is a public source pointer published by DANDI, not an access bypass.
   tmp=file.with_suffix('.part')
   with urllib.request.urlopen(url,timeout=90) as r,tmp.open('wb') as f:
    while b:=r.read(2**20):f.write(b)
   assert tmp.stat().st_size==x['size'];tmp.rename(file)
  assert file.stat().st_size==x['size'] and hashlib.sha256(file.read_bytes()).hexdigest()==h
  print(i,'OK',flush=True);return {'index':i,'size':x['size'],'asset_id':x['asset_id'],'sha256':h,'status':'OK'}
 except Exception as e:
  print(i,'FAIL',str(e)[:100],flush=True);return {'index':i,'status':'FAIL','reason':type(e).__name__}
with concurrent.futures.ThreadPoolExecutor(max_workers=min(6,a.workers)) as ex:rows=list(ex.map(fetch,S['files']))
Path(a.digests).write_text(json.dumps(rows,indent=2,sort_keys=True)+'\n')
