"""Fetch only official UCI split files; local data stay outside bundle."""
import pathlib,urllib.request,hashlib,sys,json
ROOT=pathlib.Path(__file__).resolve().parent
base='https://archive.ics.uci.edu/ml/machine-learning-databases/optdigits/'
def fetch(part,out):
 out=pathlib.Path(out);out.mkdir(parents=True,exist_ok=True)
 ext={'train':'tra','test':'tes','names':'names'}[part]; url=base+'optdigits.'+ext
 dest=out/('optdigits.'+ext)
 if not dest.exists():
  with urllib.request.urlopen(url,timeout=30) as r: data=r.read(10_000_000)
  if len(data)==10_000_000:raise ValueError('unexpected oversized')
  with dest.open('xb') as f:f.write(data)
 data=dest.read_bytes()
 print(json.dumps({'file':dest.name,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'url':url}))
if __name__=='__main__':fetch(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else ROOT/'local_data')
