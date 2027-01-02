"""Third-party qualification from source ZIP; output aggregates only, no raw rows."""
import io,csv,json,hashlib,sys,zipfile,math,re
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
P=Path(__file__).resolve().parents[2]/'D';pub=P/'public';src=P/'source_local'/'led.zip'
a=json.loads((pub/'source.json').read_text());b=src.read_bytes();N=0
def ck(v):
 global N
 assert v
 N+=1
def near(a,b,t=1e-10):ck(abs(a-b)<t)
ck(len(b)==a['bytes']);ck(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==a['git_blob_sha1'])
counts=Counter();ids=set();raws=Counter();prefix=Counter();cold=defaultdict(list);devdiag=defaultdict(list)
with zipfile.ZipFile(src) as z:
 ck(z.testzip() is None)
 for name in sorted(z.namelist()):
  if not name.endswith('.csv'):continue
  groups=re.fullmatch(r'(850|940)nm_(10|15)mm_(\d+)mA_run([1-5])\.csv',Path(name).name)
  ck(groups is not None);w,d,i,r=map(int,groups.groups());key=(w,d,i,r);ck(key not in ids);ids.add(key)
  raw=z.read(name);raws[hashlib.sha256(raw).hexdigest()]+=1
  with io.StringIO(raw.decode('utf-8-sig')) as f:
   rd=csv.DictReader(f);required=('Time_s','Iled_mA','Uled_V','T_amb','T_target_raw');ck(set(required)<=set(rd.fieldnames))
   rows=[tuple(float(row[a]) for a in required) for row in rd]
  counts['rows']+=len(rows);counts['records']+=1
  if Path(name).name=='850nm_10mm_30mA_run1.csv':counts['pilot']+=1;continue
  split='DEV' if r<=3 else 'CAL' if r==4 else 'HELD';counts[split+'_requested']+=1
  if len(rows)<159:counts[split+'_short']+=1;continue
  t=[r[0] for r in rows]
  if t[0]!=0 or any(not math.isfinite(x) for x in t) or any(abs(j-i-1)>1e-8 for i,j in zip(t,t[1:])):counts[split+'_time_refused']+=1;continue
  if any(not math.isfinite(v) for row in rows[:129] for v in row[1:4]) or any(not math.isfinite(rows[i][4]) for i in (128,138,158)):counts[split+'_nonfinite']+=1;continue
  counts[split+'_qualified']+=1;counts['qualified_rows']+=len(rows);counts['ambient_equal_target_rows']+=sum(x[3]==x[4] for x in rows)
  x=np.asarray([row[1:4] for row in rows[:129]],dtype=np.float64);prefix[hashlib.sha256(x.tobytes()).hexdigest()]+=1
  cold[split].append((d,rows[128][3],[rows[t][4] for t in (128,138,158)]))
  if split=='DEV':
   p=x[1:,0]*x[1:,1];area=160.21 if d==10 else 358.13
   devdiag[w,d].append([float(p.mean()/area),float(p.std()/abs(p.mean())),float(x[1:,2].std()),float(x[1:,0].std()),float(x[1:,1].std()),rows[128][4]-rows[128][3],rows[158][4]-rows[128][3]])
counts['identical_raw_file_pairs']=sum(v*(v-1)//2 for v in raws.values());counts['identical_predictor_prefix_pairs']=sum(v*(v-1)//2 for v in prefix.values())
# pandas parser can differ from Python float by one ULP; no duplicate evidence either way.
q=json.loads((pub/'source_audit.json').read_text());ck(counts==q['counts']);ck(len(ids)==140 and len({x[:-1] for x in ids})==28)
R=json.loads((pub/'results.json').read_text());c=R['counts']
for k in ('DEV_qualified','CAL_qualified','HELD_qualified'):ck(c[k]==counts[k])
ck(c['source_rows_qualified']==counts['qualified_rows']);ck(c['batteries']==(sum(len(v) for v in cold.values())*9)==1251);ck(c['slots']==c['batteries']*29==c['cat']+c['num']+c['unavailable'])
ck(R['protocol_sha256']==hashlib.sha256((pub/'protocol.json').read_bytes()).hexdigest())
metrics=R['metrics']
for j,h in enumerate((0,10,30)):
 cal=[abs(ambient-y[j]) for d,ambient,y in cold['CAL']];held=[abs(ambient-y[j]) for d,ambient,y in cold['HELD']];q=sorted(cal)[math.ceil((len(cal)+1)*.9)-1]
 v=metrics[f'{h}|RAW_AMBIENT|none'];near(v['MAE'],math.fsum(held)/len(held));near(v['RMSE'],math.sqrt(math.fsum(x*x for x in held)/len(held)));near(v['radius'],q);near(v['coverage'],sum(e<=q for e in held)/len(held));near(v['interval_width'],2*q)
 for d in (10,15):
  h0=[e for e,(d0,_,__) in zip(held,cold['HELD']) if d==d0];q=v['by_state'][str(d)];ck(len(h0)==q['records']);near(q['MAE'],math.fsum(h0)/len(h0));near(q['RMSE'],math.sqrt(math.fsum(x*x for x in h0)/len(h0)))
diag=json.loads((pub/'diagnostic_D1.json').read_text())['aggregates']
for (w,d),r in devdiag.items():
 X=np.asarray(r);z=diag[f'{w}nm_{d}mm'];ck(z['runs']==len(r))
 for j,k in [(1,'electrical_power_relative_std_median'),(2,'ambient_std_C_median'),(3,'current_std_mA_median'),(4,'voltage_std_V_median')]:near(z[k],float(np.median(X[:,j])))
 for j,k in [(5,'pearson_power_density_target_rise_t128'),(6,'pearson_power_density_target_rise_t158')]:near(z[k],float(np.corrcoef(X[:,0],X[:,j])[0,1]))
co=json.loads((pub/'comparison.json').read_text())
for fam,v in co['contrasts'].items():
 wins=both=0
 for p in v['comparisons']:
  h,model=p['horizon_s'],p['model'];base=metrics[f'{h}|PHYS_BASE|{model}'];plus=metrics[f'{h}|BASE+{fam}|{model}'];near(p['base_MAE'],base['MAE']);near(p['new_MAE'],plus['MAE']);near(p['base_RMSE'],base['RMSE']);near(p['new_RMSE'],plus['RMSE']);near(p['relative_MAE_gain'],1-plus['MAE']/base['MAE']);wins+=int(plus['MAE']<base['MAE']);both+=int(plus['MAE']<base['MAE'] and plus['RMSE']<base['RMSE'])
 ck(wins==v['MAE_improved']);ck(both==v['MAE_and_RMSE_improved'])
for h,d in co['descriptive_held_minima_not_model_selection'].items():
 rr={k:v['MAE'] for k,v in metrics.items() if k.startswith(h+'|')};ck(min(rr,key=rr.get)==d['descriptive_min_MAE']);near(min(rr.values()),d['best_MAE']);near(min(v for k,v in rr.items() if '|BASE+' not in k),d['base_min_MAE'])
for lig in (pub/'SHA256SUMS').read_text().splitlines():
 h,n=lig.split(maxsplit=1);ck(hashlib.sha256((pub/n).read_bytes()).hexdigest()==h)
out={'checks':N,'counts':counts,'source_sha256':hashlib.sha256(b).hexdigest(),'contrasts_all_fail':all(z['MAE_and_RMSE_improved']==0 for z in co['contrasts'].values()),'scope':'Independent CSV parser/qualification, direct raw ambient comparator, DEV diagnostics and all contrasts from aggregate model metrics. No independent estimator fitting; no exported source or individual data.'}
Path(sys.argv[1]).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(out)
