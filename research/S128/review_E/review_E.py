#!/usr/bin/env python3
"""Aggregate-only independent checks on S128-E; no raw point, individual visit or detail reads."""
import json,hashlib,math,collections,zipfile
from pathlib import Path
E=Path(__file__).resolve().parents[2]/'E';P=E/'public';C=collections.Counter()
def ck(k,ok):
 if not bool(ok):raise AssertionError(k)
 C[k]+=1
def sha(b):return hashlib.sha256(b).hexdigest()
def load(n):return json.loads((P/n).read_text())
r=load('results.json');meta=load('source_metadata.json')
for l in (P/'GEL.sha256').read_text().splitlines():
 h,n=l.split();ck('gel_hash',sha((P/Path(n).name).read_bytes())==h)
ck('core_reference',r['core_sha256']==(P/'CORE.sha256').read_text().split()[0]=='d78ab009da529acaa4314c6780284ee75a9424d6ebd9e9b67fb5fefc3f39a83d')
for f in meta['files']:
 n=Path(f['path']).name;a=r['source_files'][n]
 ck('recorded_source_size',a['bytes']==f['size']);ck('recorded_source_hash',len(a['sha256'])==64 and len(f['sha'])==40)
ti=r['inventory_time'];si=r['inventory_spatial'];events=r['events_author_metadata'];st=r['case_study']
ck('source_time_inventory_sum',sum(x['n'] for x in ti.values())==r['n_time_rows']==1957)
ck('source_spatial_inventory_sum',sum(x['source_points'] for x in si.values())==r['n_spatial_rows']==176291)
for k,x in ti.items():
 ck('time_support',0<=x['longest_finite_BGA_run_days']<=x['BGA_finite']<=x['n'] and 0<=x['Manual_Chl_finite']<=x['n'] and x['unique_days']==x['n'] and x['daily_clock'])
for k,x in si.items():
 ck('spatial_support',0<=x['common']<=min(x['temporal32'],x['spatial32'])<=x['visits'] and x['temporal64']<=x['temporal32']<=x['visits'])
ck('cal_visits',si['L|2018']['common']+si['R|2018']['common']==4)
ck('held_common_visits',si['L|2019']['common']+si['R|2019']['common']==73)
ck('cal_no_declared_events','L|2018' not in events and 'R|2018' not in events and ti['L|2018']['first_manual_chl_above_threshold_DOY'] is None and ti['R|2018']['first_manual_chl_above_threshold_DOY'] is None)
ck('fertilized_event',events['R|2019']['fertStartDOY']==161 and events['R|2019']['bloomStartDOY']==201 and ti['R|2019']['first_manual_chl_above_threshold_DOY']==201 and ti['R|2019']['author_event_matches_chl_threshold'])
ck('not_negative_2019',events['L|2019']['fertStartDOY'] is None and events['L|2019']['bloomStartDOY']==180 and ti['L|2019']['first_manual_chl_above_threshold_DOY'] is None and not ti['L|2019']['author_event_matches_chl_threshold'])
ck('manual_threshold_context',ti['L|2019']['independent_chl_threshold_context_Wilkinson2018']==11.2 and ti['R|2019']['independent_chl_threshold_context_Wilkinson2018']==14.)
ck('no_external_FPR',st['external_negative_held_groups']==0 and st['external_false_alert_rate'] is None and st['status']=='DESCRIPTIVE_CASE_ONLY')
for name,v in st['methods'].items():
 ck('cal_threshold_metadata',v['cal_n']==4 and v['cal_alerts']==0 and math.isfinite(v['threshold']))
 if name in ('T_SD','S_SD','T_ABS_SLOPE'):ck('nonnegative_threshold',v['threshold']>=0)
 if name=='T_LAG1':ck('lag1_threshold_bounds',-1<=v['threshold']<=1)
 if name=='MIX_SD_MAX_RANK':ck('rank_threshold_grid',v['threshold']==.875 and 0<=v['threshold']<=1 and v['threshold']*8==round(v['threshold']*8))
 for l,o in v['cases'].items():
  ev=events[l+'|2019']['bloomStartDOY']
  ck('case_support',o['n']==(16 if l=='R' else 8) and o['n']<=si[l+'|2019']['common'] and 0<=o['alerts']<=o['n'])
  ck('scope_label',o['scope']==('fertilized_case' if l=='R' else 'secondary_nonfertilized_bloom_declared_not_negative'))
  ck('alert_time',o['first_alert_day']<ev and o['lead_days']==ev-o['first_alert_day'] if o['alerts'] else o['first_alert_day'] is None and o['lead_days'] is None)
  if l=='R' and o['alerts']:ck('after_fertilization',o['first_alert_day']>=events['R|2019']['fertStartDOY'])
c=collections.Counter();f=collections.Counter();g=collections.Counter()
for k,n in r['f3_status_counts'].items():
 l,y,size,name,status=k.split('|');ck('slot_positive',n>0);c[(l,y,size)]+=n;f[status]+=n;g[(l,y,size,name)]+=n
ck('f3_slots_total',sum(c.values())==r['f3_slots']==29*r['f3_calls']==870)
for key,n in c.items():
 ck('f3_battery_integer',n%29==0 and len([k for k in g if k[:3]==key])==29 and all(v==n//29 for k,v in g.items() if k[:3]==key))
ck('f3_short_refusals',f['REFUSED_PREFLIGHT']==812==28*29 and sum(v for (l,y,n),v in c.items() if n=='32')==812)
ck('f3_64_support',sum(v for (l,y,n),v in c.items() if n=='64')==58 and set(k for k in c if k[-1]=='64')=={('R','2019','64')})
ck('f3_remaining',f['AVAILABLE_POINT']==50 and f['NON_ESTIMABLE']==6 and f['AVAILABLE_CATEGORY']==2)
if (P/'audit.json').exists():
 a=load('audit.json');ck('reported_audit_total',sum(a['checks'].values())==a['assertions'])
# Archive scope: whitelist before reading any payload. If packaging is not yet complete, do not claim it.
allowed={'CORE.sha256','GEL.sha256','PROTOCOL.md','README_S128_E_FR.md','README_S128_E.md','README.md','source_metadata.json','fetch_source.py','study.py','audit.py','results.json','audit.json','replay_verification.json','SHA256SUMS.txt','SHA256SUMS','LICENSE.md','REPRODUCE.md','requirements.txt','replay.sh','results_replay.json','audit_replay.json','ARCHIVE_SHA256SUMS.txt','ARCHIVE_SHA256SUMS'}
archives={}
for p in sorted(E.glob('*.zip')):
 with zipfile.ZipFile(p) as z:
  names=z.namelist()
  ck('archive_scope_before_read',all(Path(n).name in allowed and not n.endswith('/') and not any(k in n.lower() for k in ('rdata','detail','raw_data','point_rows','visit_rows')) for n in names))
  ck('unique_archive_members',len(names)==len(set(names)));ck('archive_crc',z.testzip() is None)
  mf=next((n for n in names if Path(n).name in ('ARCHIVE_SHA256SUMS','ARCHIVE_SHA256SUMS.txt')),None)
  if mf is None:mf=next(n for n in names if Path(n).name in ('SHA256SUMS','SHA256SUMS.txt'))
  for line in z.read(mf).decode().splitlines():
   h,n=line.split(maxsplit=1);n=n.lstrip('*');path=str(Path(mf).parent/n)
   if path not in names:path=n
   ck('archive_manifest_hash',sha(z.read(path))==h)
  for n in names:
   if Path(n).name in ('results.json','results_replay.json'):ck('aggregate_results_archive',z.read(n)==(P/'results.json').read_bytes())
   if Path(n).name in ('audit.json','audit_replay.json'):ck('aggregate_audit_archive',z.read(n)==(P/'audit.json').read_bytes())
  archives[p.name]={'sha256':sha(p.read_bytes()),'members':len(names)}
if len(archives)==2:
 with zipfile.ZipFile(next(E.glob('*Public.zip'))) as pub,zipfile.ZipFile(next(E.glob('*Backup.zip'))) as b:
  pubset={'CORE.sha256','GEL.sha256','PROTOCOL.md','README_S128_E_FR.md','SHA256SUMS.txt','audit.json','audit.py','fetch_source.py','replay_verification.json','results.json','source_metadata.json','study.py'}
  bset={'SHA256SUMS.txt','aggregates/audit_replay.json','aggregates/results_replay.json'}|{'public/'+n for n in pubset}
  ck('exact_public_whitelist',set(pub.namelist())==pubset);ck('exact_backup_whitelist',set(b.namelist())==bset)
  for n in pubset:ck('public_subset_backup',pub.read(n)==b.read('public/'+n)==(P/n).read_bytes())
  ck('aggregate_replay_result',pub.read('results.json')==b.read('aggregates/results_replay.json'))
  ck('aggregate_replay_audit',pub.read('audit.json')==b.read('aggregates/audit_replay.json'))
out={'all_passed':True,'assertions':sum(C.values()),'checks':dict(C),'scope':'aggregate/provenance/scripts only; no raw points or visit-level details accessed; thresholds not independently recalculated from source; recorded audit and aggregate invariants','archives':archives,'external_negative_held_groups':0,'external_false_alert_rate':None}
Path(__file__).with_name('review_E.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,indent=2,sort_keys=True))
