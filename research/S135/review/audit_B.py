"""Independent aggregate audit of synthetic 29 ledger, latent D and gates."""
import sys,json,math,hashlib
from pathlib import Path
from collections import Counter
import numpy as np
m=Path(sys.argv[1]);p=Path(sys.argv[2]);raw=np.load(sys.argv[3],allow_pickle=False);out=Path(sys.argv[4]);rows=json.loads(m.read_text());r=json.loads((p/'results.json').read_text());c=Counter()
def ck(k,v):assert v,k;c[k]+=1
def num(v):return type(v) in (float,int) and math.isfinite(v)
def avail(x):return x['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY')
def val(x,f,backend):
 q=x[f];return q['dimension_95'] if f=='PCA95' and backend.startswith('F3') else q.get('value')
def sign(a,b):
 if not (avail(a) and avail(b)):return 'UNAVAILABLE'
 x,y=a['value'],b['value']
 if num(x) and num(y):
  t=32*max(math.ulp(x),math.ulp(y));return 'UP' if y-x>t else 'DOWN' if y-x< -t else 'UNRESOLVED'
 if type(x)==str and type(y)==str:return 'SAME_CATEGORY' if x==y else 'CATEGORY_CHANGED'
 return 'INCOMPARABLE'
ck('40_groups',len(rows)==40 and Counter(x['split'] for x in rows)=={'DEV':10,'CAL':10,'HELD':10,'TRANSFER':10})
ck('D_grid',all({x['D'] for x in rows if x['split']==s}==set(range(1,11)) for s in ('DEV','CAL','HELD','TRANSFER')))
status=Counter();signed=Counter();align=Counter();rank=Counter();fieldstatus=Counter()
for j,row in enumerate(rows):
 D=row['D'];sp=row['split'];ck('group_identity',row['group']==j==int(raw['group'][j]) and D==int(raw['D'][j]))
 for n,v in row['clouds'].items():
  n1=int(n)
  for kind,cloud in v.items():
   points=raw[kind][j,:n1];ss=np.linalg.svd(points-points.mean(0),compute_uv=False);g=cloud['geometry']
   ck('singular_values',np.allclose(ss,g['singular_values'],rtol=1e-12,atol=1e-12))
   ck('rank_numeric',np.sum(ss>g['numeric_guard'])==g['rank_numeric'])
   # implementation uses numeric guard and declared perturbation together.
   ck('rank_lower',np.sum(ss>g['numeric_guard']+g['declared_perturbation_bound'])==g['rank_lower'])
   for key,x in [('rank_numeric_matches',g['rank_numeric']==D),('rank_lower_matches',g['rank_lower']==D),('rank_lower_false_excludes',g['rank_lower']>D)]:
    rank['|'.join((sp,n,kind,key))]+=int(x)
   if kind=='noise':
    h=cloud['hidden_geometry'];rank['|'.join((sp,n,kind,'hidden_rank_false_excludes'))]+=int(h['rank_lower']>D)
    ck('resolution_active_count',len(cloud['resolution_active'])==D)
 for n,views in row['series'].items():
  for view,z in views.items():
   for backend in ('native','f3'):
    fs=z[backend]['fields'];ck('all29',len(fs)==29)
    for f,rec in fs.items():fieldstatus[f'{backend}|{rec["status"]}']+=1
   for f,a in z['native']['fields'].items():
    b=z['f3']['fields'][f];x,y=avail(a),avail(b);k='|'.join((sp,n,view,a['h8_class'],f))
    status[k+'|'+('BOTH_AVAILABLE' if x and y else 'NATIVE_ONLY' if x else 'F3_ONLY' if y else 'NEITHER')]+=1
    if x and y:
     if num(a['value']) and num(b['value']):status[k+'|'+('NUMERIC_EQUAL_32ULP' if sign(a,b)=='UNRESOLVED' else 'NUMERIC_DIFFERENT')]+=1
     elif type(a['value'])==str and type(b['value'])==str:status[k+'|'+('CATEGORY_EQUAL' if a['value']==b['value'] else 'CATEGORY_DIFFERENT')]+=1
   for f,a in z['native']['alignment'].items():
    b=z['f3']['alignment'][f];get=lambda q:[q[k] for k in ('constructed_m','tau_effective','theiler_effective_original_slots')]
    x,y=get(a),get(b);k='|'.join((sp,n,view,f));known=all(type(i)is int for i in x+y)
    align[k+'|'+('MATCH_ALL_KNOWN' if known and x==y else 'DIFFERENT' if known else 'INCOMPLETE_OR_DIFFERENT_ESTIMAND')]+=1
    if all(type(i)is int for i in x[:2]+y[:2]) and x[:2]==y[:2]:align[k+'|M_TAU_MATCH']+=1
    for be,q in [('native',a),('f3',b)]:
     if (q.get('embedding_dimension_check') or {}).get('numerical_bound_conflict') is True:align[k+'|'+be+'_OVERSHOOT']+=1
  for view in ('QUANT','PERM'):
   for f,a in views['RAW']['native']['fields'].items():
    x=sign(a,views[view]['native']['fields'][f]);y=sign(views['RAW']['f3']['fields'][f],views[view]['f3']['fields'][f])
    signed['|'.join((sp,n,view,a['h8_class'],f,x,y))]+=1
for k,a in (('field_comparison',status),('signed',signed),('alignment',align),('rank_qualification',rank)):ck('full_counter_'+k,dict(a)==r[k])
o=json.loads((p/'oracle.json').read_text());ck('oracle_status',dict(fieldstatus)==o['field_status'])
for name,g in r['gates'].items():
 kind,f=name.split('_');q=[x for x in rows if x['split']=='HELD' and (kind!='noise' or x['D']<10)]
 before,after=('native_raw','native_inverse') if kind=='gain' else ('F3_raw','F3_filtered')
 a=[val(x['clouds']['192'][kind][before],f,before) for x in q];b=[val(x['clouds']['192'][kind][after],f,after) for x in q]
 d=np.array([abs(u-x['D'])-abs(v-x['D']) for x,u,v in zip(q,a,b) if num(u) and num(v)])
 rr=np.random.default_rng(1350208);res=d[rr.integers(len(d),size=(4000,len(d)))].mean(1);ci=np.quantile(res,[.05/8,1-.05/8])
 ck('gate_gain',abs(d.mean()-g['gain'])<1e-14)
 ck('gate_ci',max(abs(ci-np.array(g['bounds'])))<1e-14)
 ck('gate_coverage',len(d)==g['paired_groups'] and sum(map(num,a))==g['available_before'] and sum(map(num,b))==g['available_after'])
 ck('gate_pass',bool(ci[0]>0 and sum(map(num,b))>=sum(map(num,a)))==g['passes'])
# Check the reported oracle deviations are all native quantized TwoNN; not claimed resolved.
ck('oracle_mismatch_scope',len(o['mismatches'])==11 and all(z['field']=='TwoNN' and 'quant' in z['context'] and z['context'][-1] in ('native_raw','native_inverse') for z in o['mismatches']))
out.write_text(json.dumps({'assertions':sum(c.values()),'counts':dict(c),'gate_status':{k:v['passes'] for k,v in r['gates'].items()},'29_fields_total':sum(fieldstatus.values()),'oracle_mismatches_native_quantized':len(o['mismatches']),'source_results_sha256':hashlib.sha256((p/'results.json').read_bytes()).hexdigest(),'scope':'raw synthetic SVD rank, full exported counters, bootstrap gates; no independent 29 rerun or proof of tie mechanism'},sort_keys=True,indent=2)+'\n')
print(sum(c.values()))
