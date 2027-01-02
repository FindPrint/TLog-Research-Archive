import hashlib,json,zipfile, pathlib
from pathlib import Path
P=Path(__file__).resolve().parents[2]/'D'
out=[]
for z in sorted(P.glob('*.zip')):
  with zipfile.ZipFile(z) as q:
    assert q.testzip() is None
    names=q.namelist();assert len(names)==len(set(names))
    assert all(not n.startswith('/') and '..' not in pathlib.PurePosixPath(n).parts and '__pycache__' not in n for n in names)
    manifests=[]
    for n in names:
      if not n.lower().endswith(('sha256','.txt')):continue
      lines=q.read(n).decode().splitlines();hashlines=[x for x in lines if len(x.split())==2 and len(x.split()[0])==64 and all(c in '0123456789abcdef' for c in x.split()[0])]
      if not hashlines:continue
      ok=0
      for x in hashlines:
        h,f=x.split();p=str(pathlib.PurePosixPath(n).parent/f)
        assert p in names,(n,p)
        assert hashlib.sha256(q.read(p)).hexdigest()==h,(n,p)
        ok+=1
      manifests.append({'manifest':n,'entries':ok})
    # Compare report, immutable protocol and evidence with independently reviewed on-disk versions.
    spots=[]
    for f in ('PROTOCOL_S129_D_FR.md','evidence.json','results.json','run.py','analyze.py'):
      n=next(n for n in names if n.endswith('/'+f) or n==f)
      assert q.read(n)==(P/'public'/f).read_bytes(),n
      spots.append(n)
    out.append({'file':z.name,'sha256':hashlib.sha256(z.read_bytes()).hexdigest(),'bytes':z.stat().st_size,'members':len(names),'manifests':manifests,'spot_match':spots})
assert len(out)>=2,out
Path(__file__).with_name('archives.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(out)
