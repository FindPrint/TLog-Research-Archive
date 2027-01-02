import json,hashlib,urllib.request,pathlib,sys
HERE=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
for a in json.loads((HERE/'SOURCE_INVENTORY.json').read_text()):
 p=out/a['path']
 def check(b): return len(b)==a['size'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==a['git_blob_sha1']
 if not p.exists() or not check(p.read_bytes()):
  url='https://raw.githubusercontent.com/EMetBrown-Lab/Brownian-motion-near-soft-interfaces/ede81a40caa03d8af578c29dbbc6048f0641d382/'+a['path']
  with urllib.request.urlopen(url,timeout=90) as r: b=r.read()
  assert check(b);p.write_bytes(b)
 assert check(p.read_bytes()); print(p.name, len(p.read_bytes()), flush=True)
