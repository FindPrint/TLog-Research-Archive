import pathlib,sys,json,hashlib,urllib.request,zipfile
p=pathlib.Path(__file__).resolve().parent;a=json.loads((p/'source.json').read_text());dst=pathlib.Path(sys.argv[1])
if not dst.exists():
 with urllib.request.urlopen(a['url'],timeout=90) as r:b=r.read()
 dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b)
b=dst.read_bytes();assert len(b)==a['bytes'];assert hashlib.md5(b).hexdigest()==a['md5_author'];assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==a['git_blob_sha1']
with zipfile.ZipFile(dst) as z: assert z.testzip() is None
print('source validated:',hashlib.sha256(b).hexdigest())
