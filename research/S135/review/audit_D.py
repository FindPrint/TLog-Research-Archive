"""Read-only third-party source check; only aggregate counts/metrics emitted."""
import sys,json,zipfile,csv,io,re,hashlib,math,statistics
from pathlib import Path
from collections import Counter
source=Path(sys.argv[1]);p=Path(sys.argv[2]);out=Path(sys.argv[3]);c=Counter();rec=[]
def ck(k,v):assert v,k;c[k]+=1
meta=json.loads((p/'source.json').read_text());b=source.read_bytes()
ck('source_bytes',len(b)==meta['bytes']);ck('source_md5',hashlib.md5(b).hexdigest()==meta['md5_author'])
ck('git_blob',hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==meta['git_blob_sha1'])
counts=Counter();seen=set();parts={};arrhash=Counter();prefix=Counter();tot=Counter()
with zipfile.ZipFile(source) as z:
 ck('source_crc',z.testzip() is None)
 for fn in z.namelist():
  if not fn.endswith('.csv'):continue
  m=re.search(r'C(\d\d)_R(\d\d)_(SH|SS|SC)_F[ZLH]_G[ZLH]\.csv$',fn);ck('name_schema',m is not None)
  a,r=int(m[1]),int(m[2]);state=m[3];ck('unique_run_id',(a,r) not in seen);seen.add((a,r))
  split='DEV' if r<=6 else 'CAL' if r<=8 else 'HELD'
  raw=z.read(fn);reader=csv.reader(io.StringIO(raw.decode()))
  ck('header',next(reader)==['Time','TempIn','TempOut','WaterFlow','TempReal'])
  v=[[float(x) for x in row] for row in reader]
  ck('finite_schema',len(v)==1200 and all(len(row)==5 and all(math.isfinite(x) for x in row) for row in v))
  dt=[q[0]-u[0] for u,q in zip(v,v[1:])]
  tot['records']+=1;tot['rows']+=len(v);tot['nonpositive_time_intervals']+=sum(x<=0 for x in dt)
  tot['surface_equals_reference_rows']+=sum(row[2]==row[4] for row in v);tot['inlet_equals_reference_rows']+=sum(row[1]==row[4] for row in v)
  arrhash[hashlib.sha256(raw).hexdigest()]+=1
  prefix[hashlib.sha256(repr([row[1:4] for row in v[:512]]).encode()).hexdigest()]+=1
  valid=all(abs(t-.2)<=1e-6 for t in dt);counts[split+('_qualified' if valid else '_refused')]+=1
  if valid:
   ck('positive_time',all(x>0 for x in dt))
   rec.append({'split':split,'state':state,'error':[abs(v[511][2]-v[i][4]) for i in (511,536,611)]})
ck('factorial',seen=={(a,r) for a in range(1,13) for r in range(1,11)})
tot['identical_file_pairs']=sum(n*(n-1)//2 for n in arrhash.values());tot['identical_feature_prefix_pairs']=sum(n*(n-1)//2 for n in prefix.values())
audit=json.loads((p/'source_audit.json').read_text());r=json.loads((p/'results.json').read_text());comparison=json.loads((p/'comparison.json').read_text())
for k,val in tot.items():ck('source_audit_count',audit['counts'][k]==val)
for k,val in counts.items():ck('split_gate',r['counts'][k]==val)
ck('no_split_overlap',sum(counts.values())==120)
ck('battery_count',r['counts']['batteries']==len(rec)*9 and r['counts']['slots']==len(rec)*9*29)
ck('statuses',sum(r['counts'][k] for k in ('cat','num','unavailable'))==r['counts']['slots'])
ck('qualified_rows',r['counts']['source_rows_qualified']==1200*len(rec))
def mae(v):return sum(v)/len(v)
def rmse(v):return math.sqrt(sum(x*x for x in v)/len(v))
for i,h in enumerate((0,5,20)):
 u=[v['error'][i] for v in rec if v['split']=='HELD'];cal=sorted(v['error'][i] for v in rec if v['split']=='CAL')
 rank=min(len(cal),math.ceil((len(cal)+1)*.9));rad=cal[rank-1]
 row=r['metrics'][f'{h}|RAW_SURFACE|none']
 for k,v in {'MAE':mae(u),'RMSE':rmse(u),'coverage':sum(x<=rad for x in u)/len(u),'radius':rad,'interval_width':2*rad}.items():ck('direct_metric',abs(row[k]-v)<1e-10)
 for state,v in row['by_state'].items():
  z=[a['error'][i] for a in rec if a['split']=='HELD' and a['state']==state];ck('direct_state_count',len(z)==v['records']);ck('direct_state_scores',abs(mae(z)-v['MAE'])<1e-10 and abs(rmse(z)-v['RMSE'])<1e-10)
for label,con in comparison['contrasts'].items():
 if not isinstance(con,dict) or 'comparisons' not in con:continue
 improvements=both=0
 for row in con['comparisons']:
  h,model=row['horizon_s'],row['model'];a=r['metrics'][f'{h}|PHYS_BASE|{model}'];b=r['metrics'][f'{h}|BASE+{label}|{model}']
  ck('comparison_base',a['MAE']==row['base_MAE'] and a['RMSE']==row['base_RMSE'])
  ck('comparison_new',b['MAE']==row['new_MAE'] and b['RMSE']==row['new_RMSE'])
  ck('relative_gain',abs((a['MAE']-b['MAE'])/a['MAE']-row['relative_MAE_gain'])<1e-14)
  improvements+=b['MAE']<a['MAE'];both+=b['MAE']<a['MAE'] and b['RMSE']<a['RMSE']
 ck('comparison_counts',improvements==con['MAE_improved'] and both==con['MAE_and_RMSE_improved'])
out.write_text(json.dumps({'assertions':sum(c.values()),'counts':dict(c),'source_aggregate_counts':dict(tot),'split_counts':dict(counts),
 'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'source_commit':meta['commit'],'source_results_sha256':hashlib.sha256((p/'results.json').read_bytes()).hexdigest(),
 'scope':'independent csv parser, cadence, counts, direct-surface comparator and recomputed aggregate score contrasts; no model refit, no raw source bytes or individual measurements emitted; same instrument, no independently verified source calibration or exchangeability'},sort_keys=True,indent=2,allow_nan=False)+'\n')
print(sum(c.values()))
