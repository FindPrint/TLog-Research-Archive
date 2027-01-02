import pathlib,sys,json,hashlib,urllib.request,urllib.parse,concurrent.futures
p=pathlib.Path(__file__).resolve().parent; dst=pathlib.Path(sys.argv[1]);dst.mkdir(parents=True,exist_ok=True)
items=json.loads((p/'source_inventory.json').read_text())
def run(a):
 path=dst/pathlib.Path(a['path']).name; url='https://raw.githubusercontent.com/dynamicslab/MultiArm-Pendulum/e99a7e13fe2adc8fc647321a156b6cb59a48a698/'+urllib.parse.quote(a['path'])
 def check(b):return len(b)==a['size'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==a['git_sha1']
 if not path.exists():
  with urllib.request.urlopen(url,timeout=100) as r:b=r.read()
  assert check(b);path.write_bytes(b)
 assert check(path.read_bytes());print(path.name,a['size'],flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:list(ex.map(run,items))
