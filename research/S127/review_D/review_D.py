#!/usr/bin/env python3
"""Aggregate-only counter-audit. No source or individual recording rows are read."""
import json,hashlib,math,zipfile,collections
from pathlib import Path
D=Path(__file__).resolve().parents[2]/'D'
P=D/'public'
C=collections.Counter()
def ck(k,x):
 if not bool(x):raise AssertionError(k)
 C[k]+=1
def sha(b):return hashlib.sha256(b).hexdigest()
def load(n):return json.loads((P/n).read_text())
allowed={'README_S127_D_FR.md','SHA256SUMS.txt','audit.json','audit.py','fetch_source.py','protocol.json','protocol.sha256','replay_verification.json','results.json','source_metadata.json','study.py'}
pub=D/'S127_D_Real_Pressure_CSD_Public.zip';priv=D/'S127_D_Real_Pressure_CSD_Backup.zip'
with zipfile.ZipFile(pub) as zp,zipfile.ZipFile(priv) as zb:
 # Check names before extracting or reading payload. Strict whitelist excludes raw/data and individual results.
 ck('public_scope',set(zp.namelist())==allowed and len(zp.namelist())==len(allowed))
 backup={'SHA256SUMS.txt','aggregates/results_replay.json','aggregates/audit_replay.json'}|{'public/'+s for s in allowed}
 ck('backup_scope',set(zb.namelist())==backup and len(zb.namelist())==len(backup))
 ck('public_crc',zp.testzip() is None);ck('backup_crc',zb.testzip() is None)
 for z,m in ((zp,'SHA256SUMS.txt'),(zb,'SHA256SUMS.txt')):
  for line in z.read(m).decode().splitlines():
   h,n=line.split(maxsplit=1);n=n.lstrip('*')
   ck('archive_manifest_hash',sha(z.read(n))==h)
 for n in allowed:
  ck('public_subset',zp.read(n)==zb.read('public/'+n)==(P/n).read_bytes())
 ck('aggregate_results_replay',zp.read('results.json')==zb.read('aggregates/results_replay.json'))
 ck('aggregate_audit_replay',zp.read('audit.json')==zb.read('aggregates/audit_replay.json'))
p=load('protocol.json');s=load('source_metadata.json');r=load('results.json');a=load('audit.json');v=load('replay_verification.json')
ck('protocol_seal',sha((P/'protocol.json').read_bytes())==(P/'protocol.sha256').read_text().split()[0])
ck('source_metadata_seal',sha((P/'source_metadata.json').read_bytes())==p['source_metadata_sha256'])
ck('frozen_core_reference',p['core_sha256']=='cdad29e3536431c08cfa080cf4b96793baf575ba41c575f4fe096720e7acc5d4')
ck('replay_metadata_scope',v['recording_rows_excluded_from_both_archives'] and v['source_raw_excluded'])
for n in ('results','audit'):
 ck('verified_aggregate_hash',v[n]['byte_identical'] and sha((P/(n+'.json')).read_bytes())==v[n]['sha256']==v[n]['replay_sha256'])
# The detailed hash is a declaration only, do not access that recording-level file.
ck('detail_hash_declaration_only',v['detailed']['byte_identical'] and v['detailed']['sha256']==v['detailed']['replay_sha256'])
for f in s['files']:
 n=Path(f['path']).name
 ck('source_manifest_size_recorded',r['source'][n]['bytes']==f['size'])
 ck('source_hash_recorded',len(r['source'][n]['sha256'])==64 and len(f['sha'])==40)
for label,ss in p['splits'].items():
 ids=[i for sp in ('TRAIN','CAL','HELD') for i in ss[sp]]
 ck('disjoint_recording_ids',len(ids)==len(set(ids)) and set(ids)==set(range(1,20 if label=='forced' else 11)))
 for sp,ii in ss.items():ck('split_counts',len(ii)==r['groups_by_split'][sp+'/'+label])
ck('total_groups',sum(r['groups_by_split'].values())==r['groups_qualified']==29 and not r['refusal_reasons'])
ck('batteries',r['batteries']==29*6 and r['field_slots']==r['batteries']*29)
ck('status_sum',sum(r['field_status_counts'].values())==r['field_slots'])
for mode,r0 in r['model_scores'].items():
 for typ,x in r0.items():
  weighted=(6*x['per_class_brier']['forced']+3*x['per_class_brier']['fixed'])/9
  ck('weighted_Brier',math.isclose(weighted,x['brier'],rel_tol=1e-13,abs_tol=1e-13))
  ck('accuracy_lattice',math.isclose(9*x['accuracy'],round(9*x['accuracy'])))
for mode,c in r['catalogue'].items():
 ck('coordinate_unique',len(c['coordinates'])==len(set(c['coordinates'])))
 for lab,v0 in c['calibration'].items():
  n=len(p['splits'][lab]['CAL']);rank=math.ceil((n+1)*.8)
  ck('CAL_rank',v0['CAL_groups']==v0['finite_scores']==n and rank==v0['rank']==n and v0['finite'] and math.isfinite(v0['q']))
 prev=None
 for row in c['statistics']:
  ck('counts_partition',row['n']==9==sum(row[k] for k in ('singleton_correct','singleton_wrong','empty','ambiguous')))
  ck('possible_robust_bound',0<=row['true_robust']<=row['true_possible']<=9)
  ck('zero_uncertainty_equivalence',row['radius']!=0 or row['true_robust']==row['true_possible'])
  ck('known_support_count',row['unknown_support']==0)
  if prev:
   ck('possible_monotone',row['true_possible']>=prev['true_possible'] and row['empty']<=prev['empty'])
   ck('robust_antitone',row['true_robust']<=prev['true_robust'])
  prev=row
gate=all(r['model_scores']['UNION'][m]['brier']<=.9*r['model_scores']['BASE'][m]['brier'] for m in ('LR','ET')) and r['catalogue']['UNION']['statistics'][0]['true_possible']>=.8*9 and r['catalogue']['UNION']['statistics'][0]['singleton_correct']>=r['catalogue']['BASE']['statistics'][0]['singleton_correct']
ck('primary_gate',gate==r['joint_gate']==False)
ck('reported_inner_audit_sum',sum(a['checks'].values())==a['assertions']==822)
out={'all_passed':True,'assertions':sum(C.values()),'checks':dict(C),'scope':'aggregate-only; no source pressure CSV, individual rows, or detailed output opened; no refit; source proof checked as recorded only','public_sha256':sha(pub.read_bytes()),'backup_sha256':sha(priv.read_bytes()),'Brier_relative_increase':{m:r['model_scores']['UNION'][m]['brier']/r['model_scores']['BASE'][m]['brier']-1 for m in ('LR','ET')},'primary_gate':gate}
Path(__file__).with_name('review_D.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,indent=2,sort_keys=True))
