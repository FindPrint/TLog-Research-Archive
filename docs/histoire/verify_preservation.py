"""Reverify all baseline SHA256 references against S98 codeload. Source pinned GitHub commits; no repo writes."""
import hashlib,json,zipfile,argparse,pathlib,collections
p=argparse.ArgumentParser(description=__doc__);p.add_argument('codeload',type=pathlib.Path);p.add_argument('--output',type=pathlib.Path,default=None);a=p.parse_args()
with zipfile.ZipFile(a.codeload) as z:
 root=z.namelist()[0];read=lambda n:z.read(root+n)
 manifest={l.split('  ',1)[1]:l.split('  ',1)[0] for l in read('MANIFEST_PUBLICATION.sha256').decode().splitlines()}
 manifest['MANIFEST_PUBLICATION.sha256']=hashlib.sha256(read('MANIFEST_PUBLICATION.sha256')).hexdigest()
 assert all(hashlib.sha256(read(path)).hexdigest()==h for path,h in manifest.items())
 inv=collections.defaultdict(list)
 for path,h in manifest.items():inv[h].append(path)
 out={}
 for i,p in [(66,'docs/s67/BASELINE_S66.sha256'),(67,'docs/s68/BASELINE_S67.sha256'),(68,'docs/s69/BASELINE_S68.sha256'),(69,'docs/s70/BASELINE_S69.sha256')]:
  m={l.split('  ',1)[1]:l.split('  ',1)[0] for l in read(p).decode().splitlines()}
  absent={path:h for path,h in m.items() if h not in inv}
  same=sum(manifest.get(path)==h for path,h in m.items())
  out[i]={'baseline_count':len(m),'same_path_sha256':same,'any_path_same_sha256':len(m)-len(absent),'different_path_same_sha256':len(m)-len(absent)-same,'historical_only_count':len(absent),'historical_only_paths':list(absent)}
  if i==66:assert len(absent)==215 and all(path.endswith('.zip') for path in absent)
  else:assert not absent
 if a.output:a.output.write_text(json.dumps(out,indent=2))
 else:print(json.dumps(out,indent=2))
