"""Official immutable-asset digest, verify at acquisition; omit all unrelated personal/contact metadata."""
import argparse,json,urllib.request,concurrent.futures
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args()
s=json.loads(Path(__file__).with_name('selection.json').read_text())
def get(x):
 u='https://api.dandiarchive.org/api/assets/'+x['asset_id']+'/'
 with urllib.request.urlopen(u,timeout=40) as r:z=json.load(r)
 assert z['path']==x['path'] and z['contentSize']==x['size']
 return {'index':x['index'],'asset_id':x['asset_id'],'size':x['size'],'digest':z['digest']}
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
 rows=list(ex.map(get,s['files']))
Path(a.output).write_text(json.dumps(rows,indent=2,sort_keys=True)+'\n')
