import pathlib,sys,json,urllib.request,hashlib,gzip
p=pathlib.Path(__file__).resolve().parent;dst=pathlib.Path(sys.argv[1]);dst.mkdir(parents=True,exist_ok=True)
out=[]
for a in json.loads((p/'protocol.json').read_text())['files']:
 name=a['name'];path=dst/name;url='https://faculty.college.emory.edu/sites/weeks/data/'+name
 try:
  if not path.exists():
   with urllib.request.urlopen(url,timeout=90) as r:
    assert r.status==200
    b=r.read()
    assert b[:2]==b'\x1f\x8b'
    path.write_bytes(b)
  b=path.read_bytes(); assert b[:2]==b'\x1f\x8b'
  with gzip.open(path,'rb') as f:
   while f.read(1<<20):pass
  row=dict(name=name,url=url,size=len(b),sha256=hashlib.sha256(b).hexdigest(),status='gzip CRC validated')
 except Exception as e:row=dict(name=name,url=url,status='FAILED',error=type(e).__name__,detail=str(e))
 out.append(row);print(row,flush=True)
pathlib.Path(sys.argv[2]).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
