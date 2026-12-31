"""Aggregate ONLY; local per-record provenance never leaves private/."""
import json, hashlib, collections, platform, sys
import numpy, scipy, sklearn
from pathlib import Path
from fetch import P,H,tree,split,sha
o={}; all_digests=[]
for phase,gs in split(tree()).items():
 rows=[];failures=collections.Counter()
 for g in gs:
  f=P/(g+'.private.json')
  if f.exists():
   d=json.loads(f.read_text()); assert sha((P/(g+'.npz')).read_bytes())==d['local_npz_sha256'];rows.append(d)
  else:
   f=P/(g+'.failure.txt')
   failures[f.read_text().split(':')[0] if f.exists() else 'not_available']+=1
 ds=[d['range_sha256'] for d in rows];all_digests+=ds
 o[phase]=dict(planned=len(gs),qualified=len(rows),range_bytes=sum(d['bytes'] for d in rows),header_sha256_checked=len(rows),eeg_total_size_checked=len(rows),eeg_complete_sha256_checked=0,source_range_version_ids_recorded_local=len(rows),refusals=dict(failures))
o['aggregate_range_digest']=sha(''.join(sorted(all_digests)).encode())
o['source_tree']='436ddfecaac6def951412f8155c84511e5b143c1';o['source_version']='1.0.1'
o['software']={'python':platform.python_version(),'numpy':numpy.__version__,'scipy':scipy.__version__,'sklearn':sklearn.__version__,'platform':platform.platform()}
(H/'PROVENANCE_AGGREGATE.json').write_text(json.dumps(o,sort_keys=True,indent=2)+'\n')
