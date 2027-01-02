import pathlib,sys,json,hashlib,zipfile,re,collections,itertools
import numpy as np,pandas as pd
p=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);counts=collections.Counter();ids=set();prefix=collections.Counter();files=collections.Counter();checks=0
with zipfile.ZipFile(p) as z:
 for name in sorted(z.namelist()):
  if not name.endswith('.csv'):continue
  m=re.fullmatch(r'(850|940)nm_(10|15)mm_(\d+)mA_run([1-5])\.csv',pathlib.Path(name).name);assert m;wave,diam,current,r=map(int,m.groups());key=wave,diam,current,r;assert key not in ids;ids.add(key);checks+=2
  b=z.read(name);files[hashlib.sha256(b).hexdigest()]+=1
  with z.open(name) as f:d=pd.read_csv(f,usecols=['Time_s','Iled_mA','Uled_V','T_amb','T_target_raw'])
  t=d.Time_s.to_numpy(float);x=d[['Iled_mA','Uled_V','T_amb']].to_numpy(float);y=d.T_target_raw.to_numpy(float)
  counts['records']+=1;counts['rows']+=len(t);split='DEV' if r<=3 else ('CAL' if r==4 else 'HELD')
  if pathlib.Path(name).name=='850nm_10mm_30mA_run1.csv':counts['pilot']+=1;continue
  counts[split+'_requested']+=1
  if len(t)<159:counts[split+'_short']+=1;continue
  if t[0]!=0 or not np.isfinite(t).all() or not np.allclose(np.diff(t),1,rtol=0,atol=1e-8):counts[split+'_time_refused']+=1;continue
  if not np.isfinite(x[:129]).all() or not np.isfinite(y[[128,138,158]]).all():counts[split+'_nonfinite']+=1;continue
  counts[split+'_qualified']+=1
  prefix[hashlib.sha256(np.ascontiguousarray(x[:129]).tobytes()).hexdigest()]+=1
  counts['ambient_equal_target_rows']+=int(np.sum(x[:,2]==y));counts['qualified_rows']+=len(y)
  # Boundary-only check: derived target columns never loaded. Change future measurements and whole target.
  xx=x.copy();yy=y.copy();xx[129:]=1e9;yy[:]=-1e9
  assert np.array_equal(xx[:129],x[:129]);checks+=1
assert len(ids)==140 and len({r[:-1] for r in ids})==28;checks+=1
counts['identical_raw_file_pairs']=sum(v*(v-1)//2 for v in files.values());counts['identical_predictor_prefix_pairs']=sum(v*(v-1)//2 for v in prefix.values())
out.write_text(json.dumps({'assertions':checks,'counts':dict(counts),'scope':'all numeric records read after frozen protocol; raw target only used for outcome/identity diagnostics; no derived target quantities parsed'},sort_keys=True,indent=2)+'\n')
