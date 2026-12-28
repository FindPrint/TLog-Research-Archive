"""Check exact pre-held local frozen material (not remote publication timestamp)."""
import hashlib,argparse,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--campaign-root',required=True,type=Path);a=p.parse_args()
rows={}
for name in ('A','B','C','D'):
 d=a.campaign_root/name; key='FIT_FROZEN.sha256' if name=='D' else 'FROZEN.sha256'
 v=[]
 for l in (d/key).read_text().splitlines():
  h,f=l.split(maxsplit=1);f=f.removeprefix('*');assert hashlib.sha256((d/f).read_bytes()).hexdigest()==h
  v.append(dict(path=f,sha256=h))
 rows[name]=v
print(json.dumps(rows,indent=2))
