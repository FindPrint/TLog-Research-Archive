import sys,pathlib,urllib.request,hashlib,zipfile,json
p=pathlib.Path(__file__).resolve().parent;a=json.loads((p/'source.json').read_text());dst=pathlib.Path(sys.argv[1])
if not dst.exists():
 with urllib.request.urlopen(a['url'],timeout=60) as r:b=r.read()
 dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b)
b=dst.read_bytes();assert len(b)==a['bytes'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==a['git_blob_sha1']
with zipfile.ZipFile(dst) as z:assert z.testzip() is None
print(hashlib.sha256(b).hexdigest())
