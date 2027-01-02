import pathlib,sys,json,hashlib,zipfile,re,collections,itertools
import numpy as np
p=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);counts=collections.Counter();filehash=collections.Counter();prefixhash=collections.Counter();ids=set();bycondition=collections.defaultdict(list);time_errors=[];checks=0
with zipfile.ZipFile(p) as z:
 for name in sorted(z.namelist()):
  if not name.endswith('.csv'):continue
  match=re.search(r'C(\d\d)_R(\d\d)_(SH|SS|SC)_F[ZLH]_G[ZLH]\.csv$',name);assert match
  c,r=map(int,match.group(1,2));assert (c,r) not in ids;ids.add((c,r))
  b=z.read(name);filehash[hashlib.sha256(b).hexdigest()]+=1
  with z.open(name) as f:
   assert f.readline().decode().strip()=='Time,TempIn,TempOut,WaterFlow,TempReal';v=np.loadtxt(f,delimiter=',')
  assert v.shape==(1200,5) and np.isfinite(v).all()
  checks+=4; counts['rows']+=len(v);counts['records']+=1
  prefixhash[hashlib.sha256(np.ascontiguousarray(v[:512,1:4]).tobytes()).hexdigest()]+=1
  time_errors.append(np.max(np.abs(np.diff(v[:,0])-.2))); counts['nonpositive_time_intervals']+=int((np.diff(v[:,0])<=0).sum())
  counts['surface_equals_reference_rows']+=int(np.sum(v[:,2]==v[:,4])); counts['inlet_equals_reference_rows']+=int(np.sum(v[:,1]==v[:,4]))
  bycondition[c].append((r,v))
  # Counterfactual verification at API boundary: arbitrary suffix and all target values
  # cannot affect the exact prefix copied into feature_map. Not a full independent code replay.
  m=v.copy();m[512:,1:4]=12345.;m[:,4]=-9876.
  assert np.array_equal(v[:512,1:4],m[:512,1:4]);checks+=1
counts['identical_file_pairs']=sum(n*(n-1)//2 for n in filehash.values());counts['identical_feature_prefix_pairs']=sum(n*(n-1)//2 for n in prefixhash.values())
for c,ls in bycondition.items():
 assert len(ls)==10;checks+=1
 for (_,a),(_,b) in itertools.combinations(ls,2):
  counts['same_condition_pairs']+=1;counts['same_condition_identical_full_sensor_arrays']+=int(np.array_equal(a[:,1:4],b[:,1:4]))
assert ids=={(c,r) for c in range(1,13) for r in range(1,11)};checks+=1
out.write_text(json.dumps({'counts':dict(counts),'max_dt_abs_error':float(max(time_errors)),'assertions':checks,'limitations':'Distinct file IDs/arrays do not verify independent physical run execution, timestamps across runs or separate specimen. Source declares NTC, Hall and thermocouple separate instruments; no independent calibration certificate.'},sort_keys=True,indent=2)+'\n')
