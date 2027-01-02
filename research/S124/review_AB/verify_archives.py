"""Verify final B archive and root frozen file manifest, without extraction or mutation."""
import argparse,hashlib,json,zipfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
b=a.root.parent/'B'
def sha(d):return hashlib.sha256(d).hexdigest()
out={}
for p in sorted(b.glob('S124_B_*.zip')):
    with zipfile.ZipFile(p) as z:
        assert z.testzip() is None
        lines=z.read('ARCHIVE_SHA256SUMS').decode().splitlines()
        named=set()
        for l in lines:
            h,n=l.split('  ',1);assert sha(z.read(n))==h;named.add(n)
        assert named|{'ARCHIVE_SHA256SUMS'}==set(z.namelist())
        inner=z.read('public/SHA256SUMS').decode().splitlines()
        for l in inner:
            h,n=l.split('  ',1);assert sha(z.read('public/'+n))==h
        out[p.name]={'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size,'archive_manifest':len(lines),'public_manifest':len(inner),'crc_pass':True}
root_manifest=(a.root/'SHA256SUMS_ROOT.txt').read_text().splitlines()
for line in root_manifest:
    h,n=line.split(None,1);q=a.root/n.strip()
    if not q.is_file():q=a.root.parent.parent/n.strip()
    assert sha(q.read_bytes())==h,(q,h)
out['root_manifest']=len(root_manifest)
a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(out)
