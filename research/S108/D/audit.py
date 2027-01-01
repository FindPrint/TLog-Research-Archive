#!/usr/bin/env python3
"""S108-D: deterministic public parent index, no scientific replay."""
import csv, hashlib, io, json, posixpath, re, sys, zipfile
from pathlib import Path
from collections import Counter
PARENT='9c68df4bcf91a3ebc27106ca244b496d1751af15'
BASE=f'https://github.com/FindPrint/TLog-Research-Archive/blob/{PARENT}/'
zpath=Path(sys.argv[1]) if len(sys.argv)>1 else Path('../../s107/root/s107_merged.zip')
out=Path(sys.argv[2]) if len(sys.argv)>2 else Path('.')
out.mkdir(exist_ok=True,parents=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
z=zipfile.ZipFile(zpath); root=f'TLog-Research-Archive-{PARENT}/'
files={x[len(root):]:x for x in z.namelist() if x.startswith(root) and not x.endswith('/')}
def get(p):return z.read(files[p])
def txt(p):return get(p).decode('utf-8-sig')
manifest={p:h for h,p in (line.split('  ',1) for line in txt('MANIFEST_PUBLICATION.sha256').splitlines() if line)}
hashes={p:sha(get(p)) for p in files}
err={p:(v,hashes.get(p)) for p,v in manifest.items() if hashes.get(p)!=v}
assert not err and set(files)-set(manifest)=={'MANIFEST_PUBLICATION.sha256'}
hist=json.loads(txt('docs/histoire/INDEX_HISTORIQUE_S01_S69.json'))
hmap={row['campaign']:row for row in hist['campaigns']}
exp=list(csv.DictReader(io.StringIO(txt('experiments/INDEX.csv'))))
release=list(csv.DictReader(io.StringIO(txt('docs/RELEASE_HISTORY.csv'))))
nav=txt('experiments/README.md')
def ref(p,role):
 return dict(path=p,sha256=hashes[p],bytes=len(get(p)),url=BASE+p,role=role)
def description(t):
 return next((l.strip('# ').strip() for l in t.splitlines() if l.startswith('# ')), '')
def historical_links(p,t):
 ret=[]
 for ln,line in enumerate(t.splitlines(),1):
  m=re.match(r'\|\[([^\]]+)\]\(([^)]+)\)\|([^|]+)\|([0-9a-f]{64})\|',line)
  if not m:continue
  title,target,status,expected=m.groups()
  # These rows are primary report references (archive rows have integer byte field).
  if status.strip().isdigit():continue
  record=dict(title=title,target=target,expected_sha256=expected,prior_status=status.strip(),source_line=ln)
  if target.startswith('http'):
   record.update(status_s108='ARCHIVE_MEMBER_OR_EXTERNAL_NOT_READ')
  else:
   path=posixpath.normpath(posixpath.join(posixpath.dirname(p),target))
   if path in files:
    record.update(status_s108='EXACT_CURRENT_COPY' if hashes[path]==expected else 'MISMATCH',source=ref(path,'historic_report_or_note'))
    s=txt(path)
    record['heading']=description(s)
   else: record.update(status_s108='LOCAL_REFERENCE_ABSENT',path=path)
  ret.append(record)
 return ret
rows=[]
for i in range(1,108):
 cid=f'S{i:02d}'; prefix=f'research/{cid}/'
 direct=[p for p in files if p.startswith(prefix) and p.count('/')==2 and re.match(r'README.*\.md$',p.rsplit('/',1)[-1])]
 landing=next((p for p in direct if p.endswith('/README.md')),None)
 links=[]
 primary=[]
 if landing:
  s=txt(landing)
  if 'Rapports et archives scientifiques historiques' in s:
   links=historical_links(landing,s)
  else: primary.append(landing)
 for p in direct:
  if p!=landing: primary.append(p)
 # Primary direct reports vs reports with explicit current paths. Cumulative summaries separate.
 local_primary=[r['source']['path'] for r in links if r['status_s108']=='EXACT_CURRENT_COPY' and not re.search('Cumulativ|Notes_Cumul',r['title'],re.I)]
 primary+=local_primary
 primary=list(dict.fromkeys(primary))
 rrefs=[]
 for p in primary:
  t=txt(p)
  r=ref(p,'primary_or_direct_report')
  r['heading']=description(t)
  r['line_count']=len(t.splitlines())
  # Text has been read; extract only source verdict markers, no fabricated uniform scientific outcome.
  r['verdict_markers']=[dict(line=j,text=l.strip()[:800]) for j,l in enumerate(t.splitlines(),1) if re.match(r'^\s*(?:\*\*)?(?:Conclusion|Statut|Décision|Verdict|Portée)\b',l,re.I)][:5]
  rrefs.append(r)
 records=[x for x in exp if re.match(rf'^{cid}(?:[-_]|$)',x['campaign'])]
 history=hmap.get(cid)
 releases=[x for x in release if re.search(rf'\b{cid}(?![0-9])',x['description'])]
 row=dict(campaign=cid,coverage='NUMBERED_DIRECTORY_PRESENT',landing=ref(landing,'historical_landing' if links else 'campaign_report') if landing else None,
          primary_reports=rrefs,historical_report_links=links,assets=ref(prefix+'ASSETS.md','asset_catalogue') if prefix+'ASSETS.md' in files else None,
          previously_reported_archive_audit=history,experiment_index_records=records,release_history_records=releases,
          s108_verification='BYTE_IDENTITY_PARENT_MANIFEST_ONLY; NO SCIENTIFIC_REPLAY',
          evidence_availability=('DIRECT_REPORT_AND_HISTORIC_SELECTION' if links and primary else 'HISTORIC_INDEX_ONLY' if links else 'DIRECT_CURRENT_REPORT' if primary else 'NO_DIRECT_REPORT'),
          scientific_status='NO_NEW_EMPIRICAL_VERDICT; consult scoped primary reports')
 rows.append(row)
# Distinct named revisions; list actual revision-bearing subcampaign IDs in experiment CSV.
suffixes=[]
for sid in ['S51-R1','S55-R1']:
 base=sid[:3]
 rr=next(r for r in rows if r['campaign']==base)
 matches=[dict(line=j,text=l[:1100]) for j,l in enumerate(nav.splitlines(),1) if sid in l]
 suffixes.append(dict(campaign=sid,parent=base,source=ref('experiments/README.md','revision_navigation'),source_lines=matches,
                      parent_report_sources=[x['path'] for x in rr['primary_reports']],release_history=[x for x in release if sid in x['description']],
                      status='DOCUMENTED_REVISION_NOT_ADDITIONAL_INDEPENDENT_REPLICATION'))
subrevs=[r for r in exp if re.search(r'[-_]R\d+(?:\b|_)',r['campaign'])]
audit=dict(schema='s108-d-index-v1',source_commit=PARENT,input_zip_sha256=sha(zpath.read_bytes()),input_zip_crc_bad=z.testzip(),file_count=len(files),manifest_entries=len(manifest),manifest_mismatch_count=len(err),
           source_indexes=[ref(p,'index') for p in ['HISTORIQUE.md','docs/histoire/INDEX_HISTORIQUE_S01_S69.json','experiments/INDEX.csv','experiments/README.md','docs/RELEASE_HISTORY.csv','research/INDEX.md']],
           archive_scope='current pinned public tree; historical ZIPs and release downloads not fetched by S108-D',
           campaign_rows=rows,named_revisions=suffixes,subcampaign_revision_rows=subrevs,
           summary=dict(numbered_campaigns=len(rows),availability=dict(Counter(r['evidence_availability'] for r in rows)),primary_report_paths=len(set(x['path'] for r in rows for x in r['primary_reports'])),
                        historical_reference_status=dict(Counter(x['status_s108'] for r in rows for x in r['historical_report_links'])),
                        csv_last_number=max(int(re.match(r'S(\d+)',x['campaign'])[1]) for x in exp if re.match(r'S\d+',x['campaign'])),named_revision_count=len(suffixes),subcampaign_revision_count=len(subrevs)))
(out/'INDEX_S01_S107.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
with (out/'INDEX_S01_S107.csv').open('w',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=['campaign','availability','primary_report_count','primary_report_sources','primary_report_sha256','landing_path','landing_sha256','assets_path','historical_replay_status','historic_link_count','indexed_outcome'])
 writer.writeheader()
 for r in rows:
  hist=r['previously_reported_archive_audit'] or {}
  writer.writerow(dict(campaign=r['campaign'],availability=r['evidence_availability'],primary_report_count=len(r['primary_reports']),primary_report_sources=';'.join(x['path'] for x in r['primary_reports']),primary_report_sha256=';'.join(x['sha256'] for x in r['primary_reports']),
  landing_path=(r['landing'] or {}).get('path',''),landing_sha256=(r['landing'] or {}).get('sha256',''),assets_path=(r['assets'] or {}).get('path',''),historical_replay_status=hist.get('prior_replay_status',''),historic_link_count=len(r['historical_report_links']),indexed_outcome=' | '.join(x['outcome'] for x in r['experiment_index_records'])))
print(json.dumps({k:audit[k] for k in ['input_zip_sha256','input_zip_crc_bad','file_count','manifest_entries','manifest_mismatch_count','summary']},ensure_ascii=False,indent=2))
