"""Read-only archive and secondary guard checks (calls exact entrypoint, no source edits)."""
import copy,hashlib,json,sys,zipfile
from pathlib import Path
base=Path(__file__).resolve().parents[2];A=base/'A/public';out={}
for p in sorted((base/'A').glob('*.zip')):
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None
  names=z.namelist();assert len(names)==len(set(names))
  lines=z.read('ARCHIVE_SHA256SUMS.txt').decode().splitlines()
  seen=set()
  for line in lines:
   h,n=line.split(maxsplit=1);n=n.strip()
   assert hashlib.sha256(z.read(n)).hexdigest()==h
   seen.add(n)
   disk=base/'A'/n
   if disk.exists():assert z.read(n)==disk.read_bytes()
  assert seen==set(names)-{'ARCHIVE_SHA256SUMS.txt'}
  out[p.name]={'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'members':len(names),'manifest_payloads':len(seen),'CRC_OK':True}
sys.path.insert(0,str(A))
from qualification import guard
g=next(x for x in json.loads((A/'evidence.json').read_text())['groups'] if x['split']=='HELD')
cases=[('nominal',lambda x:None),('malformed_Q_list',lambda x:x.update(Q=[])),('G_delta_mismatch',lambda x:x['G'].update(delta=.4)),('Q_scales_below_tail_support',lambda x:x['Q']['1'].update(x=[a-10 for a in x['Q']['1']['x']])),('axis_changed_K',lambda x:x['K'].update(x=[a+99 for a in x['K']['x']]))]
res={}
for name,fn in cases:
 h=copy.deepcopy(g);fn(h)
 try:r=guard(h,'1');res[name]={'status':r['status'],'prediction':r.get('prediction')}
 except Exception as e:res[name]={'exception':type(e).__name__,'message':str(e)}
out['guard_cases']=res
Path(sys.argv[1]).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
